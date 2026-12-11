#!/usr/bin/env python3
"""
ocr_trocr.py: fine-tune a pretrained TrOCR (small) to read Urdu Nastaliq lines.

What is kept from the pretrained model and what is replaced
  kept      the image encoder (DeiT-small ViT) and the 6-layer text decoder body, as initial weights
  replaced  * the English BPE vocabulary (64k tokens) -> a CHARACTER vocabulary built from our Urdu / digit / Latin text
            * the decoder's token embeddings and output layer (new, randomly initialised, size = our vocabulary)
            * the encoder's input size: 384x384 square -> a wide strip (default 64 x 1024); the position embeddings
              are resized (bicubic) to the new patch grid
Targets are the line text in READING ORDER (what the verified labels contain). The attention decoder can jump to the
left end of a date or English run inside a right-to-left line, so no left-to-right reordering is used here.

Images: gray -> height H, width capped at W, content RIGHT-aligned (the first word of an Urdu line is on the right),
white padding on the left, scaled to [-1, 1], copied to 3 channels.

Data: synthetic lines (clean crops + degradation applied on the fly) and verified real lines (pack/real/real.tsv).
Leakage rule (same as the CTC notebook): real lines for training come from 80% of the val PAGES; the other 20% of val
pages are the monitor set; test and test_unseen are never loaded for training.

    train(synth_dirs, real_root, out_dir, ...)       -> trains, saves out_dir/best (HF format) + out_dir/chars.json
    load(out_dir)                                    -> (model, tokenizer)
    predict(model, tok, [gray images])               -> [text]
"""
import csv
import json
import math
import os
import random
import re
import sys
import time

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth_render as SR                                              # noqa: E402
from ocr_ctc import ASCII, URDU_BASE, edit_distance, read_gray, real_page_split   # noqa: E402

H_IN, W_IN = 64, 1024
BASE = "microsoft/trocr-small-printed"
SPECIAL = ["<pad>", "<s>", "</s>", "<unk>"]
PAD, BOS, EOS, UNK = 0, 1, 2, 3


# ------------------------------------------------------------------ tokenizer
class Tok:
    def __init__(self, chars):
        self.chars = sorted(set(chars) - {"\t", "\n", "\r"})
        self.itos = SPECIAL + self.chars
        self.stoi = {c: i for i, c in enumerate(self.itos)}

    def __len__(self):
        return len(self.itos)

    def encode(self, s):
        return [self.stoi.get(c, UNK) for c in s]

    def decode(self, ids):
        out = []
        for i in ids:
            if i == EOS:
                break
            if i > UNK:
                out.append(self.itos[i])
        return "".join(out)

    def save(self, path):
        json.dump(self.chars, open(path, "w", encoding="utf-8"), ensure_ascii=False)

    @staticmethod
    def load(path):
        return Tok(json.load(open(path, encoding="utf-8")))


def build_tok(texts):
    chars = set(ASCII) | set(URDU_BASE)
    for t in texts:
        chars |= set(t)
    return Tok(chars)


# ------------------------------------------------------------------ images and data
def prep(gray, h=H_IN, w=W_IN):
    hh, ww = gray.shape
    nw = max(16, min(w, int(round(ww * h / hh))))
    im = cv2.resize(gray, (nw, h), interpolation=cv2.INTER_AREA if hh > h else cv2.INTER_LINEAR)
    out = np.full((h, w), 255, np.uint8)
    out[:, w - nw:] = im                                                 # right-aligned: Urdu starts on the right
    x = (out.astype(np.float32) / 255.0 - 0.5) / 0.5
    return torch.from_numpy(x)[None].repeat(3, 1, 1)


def aug_real(g, rng):
    """Mild augmentation for real crops (they are already photographed, so no synthetic ink model)."""
    h, w = g.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rng.uniform(-0.8, 0.8), 1.0)
    M[0, :] *= rng.uniform(0.93, 1.07)
    g = cv2.warpAffine(g, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = np.clip(g.astype(np.float32) * rng.uniform(0.85, 1.1) + rng.uniform(-15, 15), 0, 255).astype(np.uint8)
    if rng.random() < 0.4:
        g = cv2.GaussianBlur(g, (0, 0), rng.uniform(0.3, 1.0))
    return g


class SynthT(torch.utils.data.Dataset):
    def __init__(self, folders, tok):
        self.tok, self.items = tok, []
        for fo in folders:
            for r in csv.DictReader(open(os.path.join(fo, "labels.tsv"), encoding="utf-8"), delimiter="\t"):
                self.items.append((os.path.join(fo, "images", r["image"]), r["text"], json.loads(r["word_boxes"])))

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        path, text, boxes = self.items[i]
        img, _ = SR.degrade(read_gray(path), boxes, random.Random(time.time_ns() ^ i))
        return prep(img), torch.tensor(self.tok.encode(text) + [EOS])


class RealT(torch.utils.data.Dataset):
    def __init__(self, root, tok, pages, augment):
        self.root, self.tok, self.augment, self.items = root, tok, augment, []
        for r in csv.DictReader(open(os.path.join(root, "real.tsv"), encoding="utf-8"), delimiter="\t"):
            if r["split"] == "val" and r["page_id"] in pages and r["text"].strip():
                self.items.append(r)

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        r = self.items[i]
        g = read_gray(os.path.join(self.root, "img", r["crop"]))
        if self.augment:
            g = aug_real(g, random.Random(time.time_ns() ^ i))
        return prep(g), torch.tensor(self.tok.encode(r["text"]) + [EOS])


def collate(batch):
    xs, ys = zip(*batch)
    L = max(len(y) for y in ys)
    Y = torch.full((len(ys), L), -100, dtype=torch.long)
    for i, y in enumerate(ys):
        Y[i, :len(y)] = y
    return torch.stack(xs), Y


# ------------------------------------------------------------------ model
def build_model(tok, base=BASE, h=H_IN, w=W_IN):
    from transformers import VisionEncoderDecoderModel
    m = VisionEncoderDecoderModel.from_pretrained(base)
    # 1) encoder: resize position embeddings from the 24x24 grid to the wide strip
    emb = m.encoder.embeddings
    pe = emb.position_embeddings.data
    p = m.encoder.config.patch_size
    g0 = m.encoder.config.image_size // p
    extra = pe.shape[1] - g0 * g0
    gh, gw = h // p, w // p
    grid = pe[:, extra:].reshape(1, g0, g0, -1).permute(0, 3, 1, 2)
    grid = F.interpolate(grid, size=(gh, gw), mode="bicubic", align_corners=False)
    new = torch.cat([pe[:, :extra], grid.permute(0, 2, 3, 1).reshape(1, gh * gw, -1)], 1)
    emb.position_embeddings = nn.Parameter(new)
    emb.image_size = (h, w)                                           # the embedding layer checks input size against this
    emb.patch_embeddings.image_size = (h, w)
    emb.patch_embeddings.num_patches = gh * gw
    # 2) decoder: character vocabulary instead of the English BPE one
    V = len(tok)
    m.decoder.resize_token_embeddings(V)
    nn.init.normal_(m.decoder.get_input_embeddings().weight, std=0.02)
    if hasattr(m.decoder, "output_projection") and m.decoder.output_projection.weight.data_ptr() != \
            m.decoder.get_input_embeddings().weight.data_ptr():
        nn.init.normal_(m.decoder.output_projection.weight, std=0.02)
    for cfg in (m.config, m.config.decoder):
        cfg.vocab_size, cfg.pad_token_id, cfg.eos_token_id = V, PAD, EOS
    m.config.decoder_start_token_id = BOS
    m.config.decoder.decoder_start_token_id = BOS
    gc = m.generation_config
    gc.pad_token_id, gc.eos_token_id, gc.decoder_start_token_id, gc.bos_token_id = PAD, EOS, BOS, BOS
    gc.num_beams, gc.early_stopping = 1, False
    return m


def load(out_dir, device="cpu", which="best", h=H_IN, w=W_IN, base=BASE):
    """Rebuild the architecture, then load the trained weights from out_dir/<which>.pt. (The Hugging Face save format
    records a square 384 input size and cannot be reloaded for this wide-strip encoder.)"""
    tok = Tok.load(os.path.join(out_dir, "chars.json"))
    m = build_model(tok, base, h, w)
    m.load_state_dict(torch.load(os.path.join(out_dir, which + ".pt"), map_location="cpu"))
    return m.to(device).eval(), tok


@torch.no_grad()
def predict(model, tok, grays, device="cpu", batch=32, beams=1, max_new=160):
    model.eval()
    out = []
    for i in range(0, len(grays), batch):
        x = torch.stack([prep(g) for g in grays[i:i + batch]]).to(device)
        ids = model.generate(pixel_values=x, max_new_tokens=max_new, num_beams=beams)
        out += [tok.decode(r.tolist()[1:]) for r in ids]               # drop the start token
    return out


# ------------------------------------------------------------------ metrics (monitor only)
def norm(s):
    s = re.sub(r"[ً-ْٰـ​-‏]", "", s)
    s = s.translate(str.maketrans("يكه٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "یکہ" + "01234567890123456789"))
    return re.sub(r"\s+", " ", s).strip()


def cer_wer(preds, refs):
    ce = cn = we = wn = ex = 0
    for p, r in zip(preds, refs):
        p, r = norm(p), norm(r)
        ce += edit_distance(p, r)
        cn += max(1, len(r))
        we += edit_distance(p.split(), r.split())
        wn += max(1, len(r.split()))
        ex += p == r
    return ce / cn, we / wn, ex / max(1, len(refs))


# ------------------------------------------------------------------ training
def train(synth_dirs, real_root, out_dir, epochs=12, synth_per_epoch=20000, batch=32, lr_enc=1e-4, lr_dec=5e-4,
          real_repeat=3, real_share_after=0.35, warm_frac=0.04, workers=2, device=None, steps_limit=None, log=print,
          h=H_IN, w=W_IN, base=BASE, fp16=True, mon_limit=None):
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    os.makedirs(out_dir, exist_ok=True)
    train_pages, mon_pages = real_page_split(real_root)
    texts = [r["text"] for r in csv.DictReader(open(os.path.join(real_root, "real.tsv"), encoding="utf-8"), delimiter="\t")
             if r["split"] == "val" and r["page_id"] in train_pages]
    for fo in synth_dirs:
        texts += [r["text"] for r in csv.DictReader(open(os.path.join(fo, "labels.tsv"), encoding="utf-8"), delimiter="\t")]
    tok = build_tok(texts)
    tok.save(os.path.join(out_dir, "chars.json"))
    synth = SynthT(synth_dirs, tok)
    real = RealT(real_root, tok, train_pages, augment=True)
    mon = RealT(real_root, tok, mon_pages, augment=False)
    log("vocab %d | synthetic pool %d | real train lines %d | monitor lines %d (held-out val pages) | device %s"
        % (len(tok), len(synth), len(real), len(mon), device))
    model = build_model(tok, base, h, w).to(device)
    log("parameters %.1fM (encoder %.1fM, decoder %.1fM)" % (
        sum(p.numel() for p in model.parameters()) / 1e6, sum(p.numel() for p in model.encoder.parameters()) / 1e6,
        sum(p.numel() for p in model.decoder.parameters()) / 1e6))
    enc = [p for p in model.encoder.parameters()]
    dec = [p for p in model.decoder.parameters()]
    opt = torch.optim.AdamW([{"params": enc, "lr": lr_enc}, {"params": dec, "lr": lr_dec}], weight_decay=0.01)
    steps_per_epoch = max(1, (synth_per_epoch + len(real) * real_repeat) // batch)
    total = steps_limit or epochs * steps_per_epoch
    warm = max(1, int(total * warm_frac))
    base_lrs = [lr_enc, lr_dec]

    def set_lr(step):
        f = (step + 1) / warm if step < warm else 0.5 * (1 + math.cos(math.pi * (step - warm) / max(1, total - warm)))
        for g, b in zip(opt.param_groups, base_lrs):
            g["lr"] = b * max(f, 0.02)

    use_amp = device == "cuda" and fp16
    scaler = torch.amp.GradScaler(enabled=use_amp)
    mon_items = mon.items[:mon_limit] if mon_limit else mon.items          # mon_limit: quick tests only
    mon_gray = [read_gray(os.path.join(real_root, "img", r["crop"])) for r in mon_items]
    mon_ref = [r["text"] for r in mon_items]
    best, step = 9.0, 0
    for ep in range(1, epochs + 1):
        # epoch 1 is synthetic only; later epochs mix in the real lines
        idx_s = random.sample(range(len(synth)), min(synth_per_epoch, len(synth)))
        parts = [torch.utils.data.Subset(synth, idx_s)]
        if ep > 1:
            parts += [real] * real_repeat
        dl = torch.utils.data.DataLoader(torch.utils.data.ConcatDataset(parts), batch_size=batch, shuffle=True,
                                         collate_fn=collate, num_workers=workers, drop_last=True)
        model.train()
        t0, run, nb = time.time(), 0.0, 0
        for x, y in dl:
            set_lr(step)
            with torch.autocast(device_type="cuda", enabled=use_amp):
                loss = model(pixel_values=x.to(device), labels=y.to(device)).loss
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt)
            scaler.update()
            run += loss.item(); nb += 1; step += 1
            if step % 100 == 0:
                log("  step %d/%d loss %.3f" % (step, total, run / nb)); run, nb = 0.0, 0
            if steps_limit and step >= steps_limit:
                break
        pred = predict(model, tok, mon_gray, device)
        cer, wer, ex = cer_wer(pred, mon_ref)
        log("epoch %d | %.0fs | monitor (held-out val pages) CER %.3f WER %.3f exact %.3f" % (ep, time.time() - t0, cer, wer, ex))
        torch.save(model.state_dict(), os.path.join(out_dir, "last.pt"))
        if cer < best:
            best = cer
            torch.save(model.state_dict(), os.path.join(out_dir, "best.pt"))
        if steps_limit and step >= steps_limit:
            break
    log("best monitor CER %.3f" % best)
    return model, tok
