#!/usr/bin/env python3
"""
utrnet_ft.py: fine-tune the pretrained UTRNet-Large (HRNet + DBiLSTM + CTC) on our Urdu lines, with guards against
overfitting, and score it the same way the project scored the baseline.

Why a custom loop instead of third_party/UTRNet/train.py
  * train.py silently DROPS every label longer than --batch_max_length (default 100). 19% of our verified lines are longer.
  * it fine-tunes with Adadelta at lr 1 and has no early stopping, no held-out check and no mixing of sources.
Everything model-side is UTRNet's own code (model.py, UrduGlyphs.txt, the same preprocessing: grayscale, horizontal
flip, resize to height 32 keeping aspect ratio, right pad, [-1, 1]). Labels are reading-order text, the same convention
as UTRNet's own training data and our verified text.

Data sources (sampled by ratio, every step draws a fresh mixture)
  own     verified real lines from 80% of the VAL PAGES (pack/real/real.tsv), mild augmentation
  synth   clean synthetic crops, degraded on the fly (synth_render.degrade)
  public  optional public Urdu datasets (LMDB or image + gt file), mild augmentation
Held out and NEVER trained on
  monitor     the other 20% of val pages (picks the checkpoint, early stopping)
  test / test_unseen / test_unseen_web   (only predict_tsv() at the very end, once, with a frozen config)
Public and synthetic lines whose text equals any monitor / test / test_unseen line are removed (exact match after
normalisation), and the count is printed.

Overfitting signals printed every epoch
  probe CER  = CER on 250 own TRAIN lines, no augmentation
  monitor CER = CER on the held-out pages
  a large gap (probe << monitor) or a monitor WER that rises while probe falls means memorising.

    finetune(cfg) -> trains, writes <out>/best.pt, last.pt, history.json, config.json
    predict_tsv(model, ...) -> project-format prediction TSV for eval_ocr.py
UTRNet code and weights: CC BY-NC-SA 4.0, non-commercial research use only. Check the licence of any public dataset.
"""
import csv
import glob
import json
import math
import os
import random
import re
import sys
import time
import zlib
from collections import defaultdict

import cv2
import numpy as np
import torch
import torch.nn as nn
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_ocr as EV                                                   # noqa: E402
import ocr_utrnet as U                                                  # noqa: E402
import synth_render as SR                                               # noqa: E402
from ocr_ctc import edit_distance, read_gray, real_page_split           # noqa: E402
from ocr_trocr import aug_real                                          # noqa: E402
from postprocess_ocr import fix_ltr_line                                # noqa: E402

UTRNET_DIR = os.path.join("third_party", "UTRNet")



# ------------------------------------------------------------------ HRNet fix for training on current PyTorch
def patch_hrnet(utrnet_dir=UTRNET_DIR):
    """UTRNet's HRBlock.forward does `x = parallel_res_list[i]; x += up_x` which modifies, in place, a tensor that
    later iterations still use as input. On current PyTorch that makes backward() fail, and it also means the later
    streams see the modified values. This replacement computes exactly the same values (the modified tensor is stored
    back into the list, as the in-place version did implicitly) without the in-place operation, so inference results
    are unchanged and training works. Verified equal to the original on real inputs (see docs/09)."""
    sys.path.insert(0, os.path.abspath(utrnet_dir))
    import modules.cnn.hrnet as H

    def forward(self, x_list):
        par = []
        for i in range(self.index):
            par.append(self.parallel_conv_lists[i](x_list[i]))
        final = []
        for i in range(self.index if self.last_stage else self.index + 1):
            if i == self.index:
                x = 0
                for t, m in zip(par, self.down_conv_lists[-1]):
                    x = x + m(t)
            else:
                x = par[i]
                if i != self.index - 1:
                    up_x = 0
                    for t, m in zip(par[i + 1:], self.up_conv_lists[i]):
                        up_x = up_x + m(t)
                    x = x + up_x
                if i != 0:
                    down_x = 0
                    for t, m in zip(par[:i], self.down_conv_lists[i - 1]):
                        down_x = down_x + m(t)
                    x = x + down_x
                par[i] = x                                   # later streams read the modified tensor, as before
            final.append(self.relu(x))
        return final

    H.HRBlock.forward = forward


# ------------------------------------------------------------------ charset and labels
class Charset:
    def __init__(self, utrnet_dir):
        self.chars = U.load_charset(utrnet_dir)                         # index 0 = CTC blank
        self.idx = {c: i for i, c in enumerate(self.chars) if i > 0}
        self.allowed = set(self.idx)

    def clean(self, label):
        label = re.sub(r"\s+", " ", label.replace("\t", " ").replace("\n", " ").replace("\r", " ")).strip()
        return "".join(c for c in label if c in self.allowed)           # same as UTRNet: unknown characters are removed

    def encode(self, s):
        return [self.idx[c] for c in s]


def prep_gray(gray, imgH, imgW):
    """uint8 gray array -> float32 (imgH, imgW), identical to ocr_utrnet.preprocess."""
    img = Image.fromarray(gray).convert("L").transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    w, h = img.size
    rw = min(imgW, math.ceil(imgH * w / float(h)))
    img = img.resize((max(1, rw), imgH), Image.Resampling.BICUBIC)
    a = (np.asarray(img, dtype=np.float32) / 255.0 - 0.5) / 0.5
    out = np.empty((imgH, imgW), dtype=np.float32)
    out[:, :rw] = a
    out[:, rw:] = a[:, rw - 1:rw]
    return out


# ------------------------------------------------------------------ sources
class ListSource:
    """Images on disk. items = [(path, text)]. aug(gray, rng) -> gray."""
    def __init__(self, name, items, aug=None):
        self.name, self.items, self.aug = name, items, aug

    def __len__(self):
        return len(self.items)

    def get(self, rng):
        path, text = self.items[rng.randrange(len(self.items))]
        g = read_gray(path)
        return (self.aug(g, rng) if self.aug else g), text


class SynthSource:
    """Clean synthetic crops + exact word boxes; degraded on the fly."""
    def __init__(self, name, folders, ban, cs, max_len):
        self.name, self.items, dropped = name, [], 0
        for fo in folders:
            for r in csv.DictReader(open(os.path.join(fo, "labels.tsv"), encoding="utf-8"), delimiter="\t"):
                lab = cs.clean(r["text"])
                if not lab or len(lab) > max_len:
                    continue
                if EV.normalise(r["text"]) in ban:
                    dropped += 1
                    continue
                self.items.append((os.path.join(fo, "images", r["image"]), r["text"], json.loads(r["word_boxes"])))
        self.dropped = dropped

    def __len__(self):
        return len(self.items)

    def get(self, rng):
        path, text, boxes = self.items[rng.randrange(len(self.items))]
        img, _ = SR.degrade(read_gray(path), boxes, rng)
        return img, text


class LmdbSource:
    """UTRNet-format LMDB (keys image-%09d, label-%09d, num-samples). Labels are indexed once; images read lazily."""
    def __init__(self, name, path, ban, cs, max_len, max_items=None, seed=0, aug=aug_real):
        import lmdb
        self.name, self.path, self.aug, self.env = name, path, aug, None
        env = lmdb.open(path, readonly=True, lock=False, readahead=False, meminit=False)
        keep, self.dropped = [], 0
        with env.begin(write=False) as txn:
            n = int(txn.get(b"num-samples"))
            for i in range(1, n + 1):
                lab = txn.get(b"label-%09d" % i)
                if lab is None:
                    continue
                lab = lab.decode("utf-8")
                c = cs.clean(lab)
                if not c or len(c) > max_len:
                    continue
                if EV.normalise(lab) in ban:
                    self.dropped += 1
                    continue
                keep.append(i)
        env.close()
        if max_items and len(keep) > max_items:
            keep = random.Random(seed).sample(keep, max_items)
        self.idx = keep

    def __len__(self):
        return len(self.idx)

    def get(self, rng):
        import lmdb
        if self.env is None:                                            # opened per worker process
            self.env = lmdb.open(self.path, readonly=True, lock=False, readahead=False, meminit=False)
        i = self.idx[rng.randrange(len(self.idx))]
        with self.env.begin(write=False) as txn:
            buf, lab = txn.get(b"image-%09d" % i), txn.get(b"label-%09d" % i).decode("utf-8")
        g = cv2.imdecode(np.frombuffer(buf, np.uint8), cv2.IMREAD_GRAYSCALE)
        if g is None:
            g = np.full((32, 64), 255, np.uint8)
        return (self.aug(g, rng) if self.aug else g), lab


def own_real_items(real_root, pages, splits=("val",)):
    return [(os.path.join(real_root, "img", r["crop"]), r["text"], r) for r in
            csv.DictReader(open(os.path.join(real_root, "real.tsv"), encoding="utf-8"), delimiter="\t")
            if r["split"] in splits and (pages is None or r["page_id"] in pages) and r["text"].strip()]


def build_ban(real_root, mon_pages):
    """Normalised text of every monitor / test / test_unseen line: nothing public or synthetic may equal it."""
    ban = set()
    for r in csv.DictReader(open(os.path.join(real_root, "real.tsv"), encoding="utf-8"), delimiter="\t"):
        if r["split"] != "val" or r["page_id"] in mon_pages:
            ban.add(EV.normalise(r["text"]))
    ban.discard("")
    return ban


# ----- public datasets: find whatever layout they come in
def describe(root, depth=3, max_entries=25):
    """Print the top of a downloaded dataset folder so the layout is visible."""
    n = 0
    for base, dirs, files in os.walk(root):
        rel = os.path.relpath(base, root)
        if rel.count(os.sep) >= depth:
            dirs[:] = []
        print("%s%s  (%d files, %d dirs)%s" % ("  " * rel.count(os.sep), rel, len(files), len(dirs),
              "  <- LMDB" if "data.mdb" in files else ""))
        for f in sorted(files)[:3]:
            print("%s    %s" % ("  " * rel.count(os.sep), f))
        n += 1
        if n >= max_entries:
            print("  ...")
            break


def find_public_sources(root, tag, ban, cs, max_len, max_items, seed=0):
    """LMDB folders (data.mdb) and image+gt-file folders under root -> sources."""
    out = []
    for base, dirs, files in os.walk(root):
        if "data.mdb" in files:
            try:
                out.append(LmdbSource("%s/%s" % (tag, os.path.relpath(base, root)), base, ban, cs, max_len, max_items, seed))
            except Exception as e:
                print("cannot open LMDB", base, str(e)[:100])
        else:
            for gt in [f for f in files if f.lower().endswith((".txt", ".tsv", ".csv")) and f.lower().startswith(("gt", "label", "train", "test", "val"))]:
                items = []
                for line in open(os.path.join(base, gt), encoding="utf-8", errors="ignore"):
                    parts = line.rstrip("\n").split("\t")
                    if len(parts) < 2:
                        parts = line.rstrip("\n").split(" ", 1)
                    if len(parts) < 2:
                        continue
                    p = os.path.join(base, parts[0])
                    lab = parts[1]
                    c = cs.clean(lab)
                    if c and len(c) <= max_len and os.path.exists(p) and EV.normalise(lab) not in ban:
                        items.append((p, lab))
                if len(items) > 100:
                    if max_items and len(items) > max_items:
                        items = random.Random(seed).sample(items, max_items)
                    out.append(ListSource("%s/%s" % (tag, os.path.relpath(os.path.join(base, gt), root)), items, aug_real))
    return out


# ------------------------------------------------------------------ mixed stream
class MixStream(torch.utils.data.Dataset):
    def __init__(self, groups, length, cs, imgH, imgW, max_len, seed=0):
        """groups = [(sources_list, weight)]. Each sample: pick a group by weight, a source by size, a random item."""
        self.groups, self.length, self.cs, self.H, self.W, self.max_len, self.seed = groups, length, cs, imgH, imgW, max_len, seed
        self.w = [g[1] for g in groups]

    def __len__(self):
        return self.length

    def __getitem__(self, i):
        rng = random.Random((self.seed * 1000003) ^ (i * 7919) ^ time.time_ns())
        for _ in range(30):
            srcs = rng.choices(self.groups, weights=self.w)[0][0]
            src = rng.choices(srcs, weights=[len(s) for s in srcs])[0]
            g, lab = src.get(rng)
            lab = self.cs.clean(lab)
            if lab and len(lab) <= self.max_len and g is not None and g.size > 0:
                return torch.from_numpy(prep_gray(g, self.H, self.W))[None], lab
        raise RuntimeError("no valid sample found")


def collate(batch):
    return torch.stack([b[0] for b in batch]), [b[1] for b in batch]


# ------------------------------------------------------------------ evaluation
@torch.no_grad()
def predict_paths(model, cs, paths, names, device, imgH, imgW, seed=0):
    """Deterministic per-line predictions, as ocr_utrnet.py --per-line-seed (batch 1, RNG reseeded from the crop name)."""
    model.eval()
    out = []
    for p, name in zip(paths, names):
        np.random.seed((seed * 1000003 + zlib.crc32(name.encode("utf-8"))) % 2 ** 32)
        x = torch.from_numpy(U.preprocess(p, imgH, imgW))[None, None].to(device)
        idx = model(x).argmax(2)[0].cpu().tolist()
        out.append(U.ctc_greedy(idx, cs.chars))
    return out


def score(preds, refs):
    """Micro CER / WER with the project's normalisation, overall and by content type."""
    acc = defaultdict(lambda: [0, 0, 0, 0, 0])                         # char err, chars, word err, words, n
    for p, r in zip(preds, refs):
        p, r = EV.normalise(p), EV.normalise(r)
        if not r:
            continue
        for k in ("ALL", EV.content_type(r)):
            a = acc[k]
            a[0] += edit_distance(p, r); a[1] += len(r)
            a[2] += edit_distance(p.split(), r.split()); a[3] += max(1, len(r.split())); a[4] += 1
    return {k: {"n": a[4], "cer": a[0] / max(1, a[1]), "wer": a[2] / max(1, a[3])} for k, a in acc.items()}


def eval_set(model, cs, items, device, imgH, imgW):
    """items = [(path, ref, crop_name)] -> {'raw': score, 'pp': score (dates re-ordered)}, predictions."""
    preds = predict_paths(model, cs, [i[0] for i in items], ["lines/" + i[2] for i in items], device, imgH, imgW)
    refs = [i[1] for i in items]
    return {"raw": score(preds, refs), "pp": score([fix_ltr_line(p) for p in preds], refs)}, preds


def fmt(s):
    a = s["ALL"]
    return "CER %5.1f%%  WER %5.1f%%  (%d lines)" % (100 * a["cer"], 100 * a["wer"], a["n"])


def find_micro_batch(model, imgH, imgW, device, start=16, amp=True, log=print):
    """Largest piece of the batch whose forward + backward fits on the GPU. A fixed 1.5 GB is held back while probing, for the
    optimizer state and the CTC loss that are allocated later. (Memory use depends on the image size, not on the labels.)"""
    if device.type != "cuda":
        return start
    saved = {k: v.clone() for k, v in model.state_dict().items() if "running_" in k or "num_batches" in k}   # probing in train mode must not
    model.train()                                                                                      # change batch-norm statistics
    reserve = torch.empty(int(1.5e9), dtype=torch.uint8, device=device)
    try:
        for b in [x for x in (16, 12, 8, 6, 4, 3, 2) if x <= start] or [start]:
            try:
                x = torch.randn(b, 1, imgH, imgW, device=device)
                with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=amp):
                    out = model(x)
                out.float().mean().backward()
                log("largest piece that fits on this GPU: %d lines of width %d" % (b, imgW))
                return b
            except torch.cuda.OutOfMemoryError:
                log("  micro-batch %d does not fit" % b)
            finally:
                model.zero_grad(set_to_none=True)
                x = out = None
                torch.cuda.empty_cache()
    finally:
        del reserve
        model.load_state_dict(saved, strict=False)
        torch.cuda.empty_cache()
    raise RuntimeError("even 2 lines per step do not fit: lower IMG_W (for example 640) or use a bigger GPU")


# ------------------------------------------------------------------ training
def finetune(real_root, out_dir, synth_dirs=(), public_sources=(), weights=None, utrnet_dir=UTRNET_DIR, imgH=32, imgW=800,
             max_len=200, epochs=12, steps_per_epoch=1500, batch=16, lr=1e-4, weight_decay=1e-2, warmup=150,
             ratios=None, patience=3, workers=2, amp=True, probe_n=250, device=None, log=print, seed=1111,
             steps_limit=None, mon_limit=None, micro_batch=None, time_budget_s=None):
    device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
    os.makedirs(out_dir, exist_ok=True)
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    cs = Charset(utrnet_dir)
    weights = weights or os.path.join(utrnet_dir, "saved_models", "UTRNet-Large", "best_norm_ED.pth")
    train_pages, mon_pages = real_page_split(real_root)
    ban = build_ban(real_root, mon_pages)

    own = [(p, t, r) for p, t, r in own_real_items(real_root, train_pages) if 0 < len(cs.clean(t)) <= max_len]
    mon = [(p, t, r["crop"]) for p, t, r in own_real_items(real_root, mon_pages)]
    if mon_limit:                                                             # quick tests only
        mon = mon[:mon_limit]
    probe = random.Random(5).sample(own, min(probe_n, len(own)))
    probe = [(p, t, r["crop"]) for p, t, r in probe]
    synth = SynthSource("synthetic", list(synth_dirs), ban, cs, max_len) if synth_dirs else None
    sources = {"own": [ListSource("own", [(p, t) for p, t, _ in own], aug_real)]}
    if synth and len(synth):
        sources["synthetic"] = [synth]
    if public_sources:
        sources["public"] = list(public_sources)
    ratios = dict(ratios or {})
    default = {"own": 0.25, "synthetic": 0.30, "public": 0.45}
    w = {k: ratios.get(k, default[k]) for k in sources}
    tot = sum(w.values())
    groups = [(sources[k], w[k] / tot) for k in sources]
    log("sources: " + " | ".join("%s: %d items, share %.0f%%" % (k, sum(len(s) for s in sources[k]), 100 * w[k] / tot) for k in sources))
    log("removed because text equals a monitor/test line: synthetic %d, public %d" % (
        getattr(synth, "dropped", 0), sum(getattr(s, "dropped", 0) for s in public_sources)))
    log("own train lines %d | monitor lines %d (held-out val pages) | probe lines %d | max label %d chars | imgW %d" % (
        len(own), len(mon), len(probe), max_len, imgW))

    patch_hrnet(utrnet_dir)
    model = U.build_model(utrnet_dir, weights, len(cs.chars), device, imgH, imgW)
    base, _ = eval_set(model, cs, mon, device, imgH, imgW)
    base_probe, _ = eval_set(model, cs, probe, device, imgH, imgW)
    log("BASELINE (pretrained, before any training)")
    log("  monitor raw : " + fmt(base["raw"]) + "\n  monitor pp  : " + fmt(base["pp"]) + "\n  probe  pp   : " + fmt(base_probe["pp"]))
    history = [{"epoch": 0, "monitor": base, "probe": base_probe["pp"]["ALL"]}]
    best_wer, best_ep, bad = base["pp"]["ALL"]["wer"], 0, 0
    torch.save(model.state_dict(), os.path.join(out_dir, "best.pt"))          # worst case: keep the pretrained model
    json.dump({"imgH": imgH, "imgW": imgW, "max_len": max_len, "lr": lr, "batch": batch, "ratios": w, "steps_per_epoch": steps_per_epoch,
               "epochs": epochs, "weights": weights}, open(os.path.join(out_dir, "config.json"), "w"), indent=1)

    micro = micro_batch or find_micro_batch(model, imgH, imgW, device, start=batch, amp=amp, log=log)
    micro = max(1, min(micro, batch))
    accum = math.ceil(batch / micro)
    log("micro-batch %d x %d accumulation steps = effective batch %d" % (micro, accum, micro * accum))
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    total = steps_limit or epochs * steps_per_epoch                         # optimizer steps
    ctc = nn.CTCLoss(blank=0, zero_infinity=True)
    scaler = torch.amp.GradScaler(enabled=amp and device.type == "cuda")
    step = 0
    run_t0 = time.time()
    for ep in range(1, epochs + 1):
        ds = MixStream(groups, steps_per_epoch * accum * micro, cs, imgH, imgW, max_len, seed=seed + ep)
        dl = torch.utils.data.DataLoader(ds, batch_size=micro, shuffle=False, collate_fn=collate, num_workers=workers, drop_last=True)
        model.train()
        opt.zero_grad(set_to_none=True)
        t0, run, nb, skipped, k, acc_loss = time.time(), 0.0, 0, 0, 0, 0.0
        for x, labels in dl:
            ids = [cs.encode(l) for l in labels]
            tgt = torch.tensor([i for s in ids for i in s], dtype=torch.long)
            tlen = torch.tensor([len(s) for s in ids], dtype=torch.long)
            with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=amp and device.type == "cuda"):
                logits = model(x.to(device))
            lp = logits.float().log_softmax(2).permute(1, 0, 2)
            loss = ctc(lp, tgt, torch.full((x.size(0),), lp.size(0), dtype=torch.long), tlen)
            if not torch.isfinite(loss):
                skipped += 1                                                # skip this piece, keep the rest of the accumulation
                continue
            scaler.scale(loss / accum).backward()
            acc_loss += loss.item(); k += 1
            if k < accum:
                continue
            f = (step + 1) / warmup if step < warmup else 0.5 * (1 + math.cos(math.pi * (step - warmup) / max(1, total - warmup)))
            for g in opt.param_groups:
                g["lr"] = lr * max(f, 0.03)
            scaler.unscale_(opt)
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            scaler.step(opt)
            scaler.update()
            opt.zero_grad(set_to_none=True)
            run += acc_loss / accum; nb += 1; step += 1; k = 0; acc_loss = 0.0
            if step % 100 == 0:
                log("  step %d/%d  loss %.3f  (%.2f steps/s)" % (step, total, run / max(1, nb), nb / max(1e-6, time.time() - t0)))
            if steps_limit and step >= steps_limit:
                break
        opt.zero_grad(set_to_none=True)
        m, _ = eval_set(model, cs, mon, device, imgH, imgW)
        p, _ = eval_set(model, cs, probe, device, imgH, imgW)
        mon_a, prb_a = m["pp"]["ALL"], p["pp"]["ALL"]
        history.append({"epoch": ep, "monitor": m, "probe": p["pp"]["ALL"], "loss": run / max(1, nb)})
        warn = ""
        if prb_a["cer"] < 0.5 * mon_a["cer"] and ep > 1:
            warn = "  <-- probe CER is less than half of monitor CER: signs of memorising"
        log("epoch %d | %.0fs | monitor WER %.1f%% CER %.1f%% | probe (train lines) CER %.1f%%%s%s" % (
            ep, time.time() - t0, 100 * mon_a["wer"], 100 * mon_a["cer"], 100 * prb_a["cer"], warn,
            "  [%d non-finite batches skipped]" % skipped if skipped else ""))
        torch.save(model.state_dict(), os.path.join(out_dir, "last.pt"))
        if mon_a["wer"] < best_wer - 1e-4:
            best_wer, best_ep, bad = mon_a["wer"], ep, 0
            torch.save(model.state_dict(), os.path.join(out_dir, "best.pt"))
            log("  new best (monitor WER %.1f%%)" % (100 * best_wer))
        else:
            bad += 1
            if bad >= patience:
                log("early stop: no monitor improvement for %d epochs" % patience)
                break
        json.dump(history, open(os.path.join(out_dir, "history.json"), "w"), indent=1)
        if steps_limit and step >= steps_limit:
            break
        if time_budget_s and (time.time() - run_t0) + (time.time() - t0) * 1.1 > time_budget_s:
            log("time budget reached (%.1f h used of %.1f h): stopping after epoch %d; best.pt is kept" % (
                (time.time() - run_t0) / 3600, time_budget_s / 3600, ep))
            break
    json.dump(history, open(os.path.join(out_dir, "history.json"), "w"), indent=1)
    log("best epoch %d, monitor WER %.1f%% (pretrained baseline %.1f%%)" % (best_ep, 100 * best_wer, 100 * base["pp"]["ALL"]["wer"]))
    return history


def load(out_dir, which="best", utrnet_dir=UTRNET_DIR, device="cpu"):
    cfg = json.load(open(os.path.join(out_dir, "config.json")))
    cs = Charset(utrnet_dir)
    patch_hrnet(utrnet_dir)
    model = U.build_model(utrnet_dir, os.path.join(out_dir, which + ".pt"), len(cs.chars), torch.device(device), cfg["imgH"], cfg["imgW"])
    return model, cs, cfg


def predict_tsv(model, cs, real_root, splits, out_path, device, imgH, imgW, seed=0, log=print, limit=None):
    """Project-format predictions (crop, page_id, split, type, pred) for eval_ocr.py. For the FINAL frozen run only."""
    rows = [r for r in csv.DictReader(open(os.path.join(real_root, "real.tsv"), encoding="utf-8"), delimiter="\t") if r["split"] in splits]
    rows = rows[:limit] if limit else rows
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write("crop\tpage_id\tsplit\ttype\tpred\n")
        for k in range(0, len(rows), 64):
            ch = rows[k:k + 64]
            preds = predict_paths(model, cs, [os.path.join(real_root, "img", r["crop"]) for r in ch],
                                  ["lines/" + r["crop"] for r in ch], device, imgH, imgW, seed)
            for r, p in zip(ch, preds):
                f.write("\t".join(["lines/" + r["crop"], r["page_id"], r["split"], "", p.replace("\t", " ")]) + "\n")
            log("  predicted %d/%d" % (min(k + 64, len(rows)), len(rows)))
    log("wrote", out_path)
