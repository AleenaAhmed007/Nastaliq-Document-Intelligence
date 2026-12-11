#!/usr/bin/env python3
"""
ocr_ctc.py: from-scratch CRNN + CTC line recogniser, used here as the ALIGNER that turns verified line text into
word boxes. No pretrained weights anywhere.

Target text: the CTC model reads the image left to right, so it is trained on the VISUAL (left-to-right) form of
the line, made by bidi_visual.to_visual() from the reading-order text. Reading-order text stays the source of truth.

Pieces
  build_charset / Charset      character <-> id (0 = CTC blank)
  SynthDataset                 clean synthetic crops, degraded ON THE FLY (new noise every epoch)
  RealDataset                  verified real crops (pack/real/real.tsv)
  CRNN                         small CNN + 2-layer BiLSTM, ~4M parameters, width / 4 frames
  train()                      AdamW + OneCycle, AMP on GPU, evaluates CER on held-out real pages every epoch
  ctc_align / word_boxes       Viterbi forced alignment of the known text -> one box per word
  eval_alignment_synth         checks the aligner against the browser's true word boxes on synthetic lines
  export_word_boxes            writes word boxes for real verified lines (+ a confidence to sort the review queue)
"""
import csv
import json
import os
import random
import sys
import time

import cv2
import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bidi_visual import to_visual, visual_string          # noqa: E402
import synth_render as SR                                  # noqa: E402

H_IN = 48           # input height
W_MAX = 1536        # width cap (frames = width / 4)
ASCII = [chr(c) for c in range(32, 127)]
URDU_BASE = [chr(c) for c in list(range(0x0621, 0x0653)) + list(range(0x0670, 0x0673)) + list(range(0x06A9, 0x06AA)) +
             list(range(0x06BA, 0x06C4)) + list(range(0x06CC, 0x06CD)) + list(range(0x06D0, 0x06D6)) +
             list(range(0x06F0, 0x06FA)) + [0x060C, 0x061B, 0x061F, 0x06D4, 0x0640]]


# ------------------------------------------------------------------ charset
class Charset:
    def __init__(self, chars):
        self.chars = sorted(set(chars) - {"\t", "\n"})
        self.idx = {c: i + 1 for i, c in enumerate(self.chars)}          # 0 = blank

    def __len__(self):
        return len(self.chars) + 1

    def encode(self, s):
        return [self.idx[c] for c in s if c in self.idx]

    def decode_ids(self, ids):
        out, prev = [], 0
        for i in ids:
            if i != prev and i != 0:
                out.append(self.chars[i - 1])
            prev = i
        return "".join(out)

    def save(self, path):
        json.dump(self.chars, open(path, "w", encoding="utf-8"), ensure_ascii=False)

    @staticmethod
    def load(path):
        return Charset(json.load(open(path, encoding="utf-8")))


def build_charset(texts):
    chars = set(ASCII) | set(URDU_BASE)
    for t in texts:
        chars |= set(visual_string(t))
    return Charset(chars)


# ------------------------------------------------------------------ data
def prep(img, h=H_IN, wmax=W_MAX):
    """gray uint8 -> float32 (h, w), ink positive, background 0."""
    hh, ww = img.shape
    w = max(8, min(wmax, int(round(ww * h / hh))))
    img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA if hh > h else cv2.INTER_LINEAR)
    return (255 - img).astype(np.float32) / 255.0


def read_gray(path):
    return cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_GRAYSCALE)


class SynthDataset(torch.utils.data.Dataset):
    def __init__(self, folders, charset, augment=True, seed=0):
        self.items, self.cs, self.augment, self.seed = [], charset, augment, seed
        for fo in folders:
            for r in csv.DictReader(open(os.path.join(fo, "labels.tsv"), encoding="utf-8"), delimiter="\t"):
                self.items.append((os.path.join(fo, "images", r["image"]), r["text"], json.loads(r["word_boxes"])))

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        path, text, boxes = self.items[i]
        img = read_gray(path)
        rng = random.Random(hash((self.seed, i, time.time_ns())) if self.augment else i)
        if self.augment:
            img, _ = SR.degrade(img, boxes, rng)
        return torch.from_numpy(prep(img)), torch.tensor(self.cs.encode(visual_string(text)), dtype=torch.long)


class RealDataset(torch.utils.data.Dataset):
    def __init__(self, root, charset, splits=("val",), pages=None, exclude_pages=None):
        self.root, self.cs, self.items = root, charset, []
        for r in csv.DictReader(open(os.path.join(root, "real.tsv"), encoding="utf-8"), delimiter="\t"):
            if r["split"] not in splits:
                continue
            if pages is not None and r["page_id"] not in pages:
                continue
            if exclude_pages is not None and r["page_id"] in exclude_pages:
                continue
            self.items.append(r)

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        r = self.items[i]
        img = read_gray(os.path.join(self.root, "img", r["crop"]))
        return torch.from_numpy(prep(img)), torch.tensor(self.cs.encode(visual_string(r["text"])), dtype=torch.long)


def collate(batch):
    xs, ys = zip(*batch)
    W = max(x.shape[1] for x in xs)
    X = torch.zeros(len(xs), 1, H_IN, W)
    for i, x in enumerate(xs):
        X[i, 0, :, :x.shape[1]] = x
    return (X, torch.cat(ys), torch.tensor([len(y) for y in ys]), torch.tensor([x.shape[1] for x in xs]))


def real_page_split(root, monitor_frac=0.2, seed=3):
    """Split the val pages into training pages and held-out monitor pages (by page, never by line)."""
    pages = sorted({r["page_id"] for r in csv.DictReader(open(os.path.join(root, "real.tsv"), encoding="utf-8"), delimiter="\t")
                    if r["split"] == "val"})
    random.Random(seed).shuffle(pages)
    k = max(1, int(len(pages) * monitor_frac))
    return set(pages[k:]), set(pages[:k])


# ------------------------------------------------------------------ model
def block(i, o, pool=None):
    L = [nn.Conv2d(i, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True)]
    if pool:
        L.append(nn.MaxPool2d(pool))
    return L


class CRNN(nn.Module):
    def __init__(self, n_class, hidden=256):
        super().__init__()
        self.cnn = nn.Sequential(*block(1, 32, 2), *block(32, 64, 2), *block(64, 128), *block(128, 128, (2, 1)),
                                 *block(128, 256), *block(256, 256, (2, 1)))        # H 48 -> 3, W / 4
        self.proj = nn.Linear(256 * (H_IN // 16), hidden)
        self.rnn = nn.LSTM(hidden, hidden, num_layers=2, bidirectional=True, batch_first=True, dropout=0.2)
        self.out = nn.Linear(2 * hidden, n_class)

    def forward(self, x):                                   # x: B,1,H,W
        f = self.cnn(x)                                     # B,C,h,w
        B, C, h, w = f.shape
        f = f.permute(0, 3, 1, 2).reshape(B, w, C * h)
        f, _ = self.rnn(torch.relu(self.proj(f)))
        return self.out(f)                                  # B,T,n_class (logits)


def greedy(logits, cs):
    return [cs.decode_ids(r) for r in logits.argmax(-1).cpu().tolist()]


def edit_distance(a, b):
    if not a:
        return len(b)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


@torch.no_grad()
def evaluate(model, loader, cs, device, max_batches=None):
    """CER on VISUAL strings (the model's own output space), micro-averaged, spaces counted."""
    model.eval()
    err = tot = 0
    for bi, (X, Y, L, _) in enumerate(loader):
        pred = greedy(model(X.to(device)), cs)
        off = 0
        for p, n in zip(pred, L.tolist()):
            ref = cs.decode_ids([0] + Y[off:off + n].tolist() + [0]) if False else "".join(cs.chars[i - 1] for i in Y[off:off + n].tolist())
            err += edit_distance(p, ref)
            tot += max(1, len(ref))
            off += n
        if max_batches and bi + 1 >= max_batches:
            break
    return err / max(1, tot)


def train(synth_dirs, real_root, out_dir, epochs=20, batch=48, lr=1.5e-3, real_repeat=4, workers=2, max_synth=None,
          device=None, steps_limit=None, log=print):
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    os.makedirs(out_dir, exist_ok=True)
    cs_path = os.path.join(out_dir, "charset.json")
    train_pages, mon_pages = real_page_split(real_root)
    real_train = RealDataset(real_root, Charset([]), pages=train_pages)           # texts only, to build the charset
    texts = [r["text"] for r in real_train.items]
    for fo in synth_dirs:
        texts += [r["text"] for r in csv.DictReader(open(os.path.join(fo, "labels.tsv"), encoding="utf-8"), delimiter="\t")]
    cs = build_charset(texts)
    cs.save(cs_path)
    synth = SynthDataset(synth_dirs, cs)
    if max_synth:
        synth.items = synth.items[:max_synth]
    real_train = RealDataset(real_root, cs, pages=train_pages)
    mon = RealDataset(real_root, cs, pages=mon_pages)
    data = torch.utils.data.ConcatDataset([synth] + [real_train] * real_repeat)
    log("charset %d | synthetic %d | real train lines %d (x%d) | monitor lines %d (held-out val pages) | device %s"
        % (len(cs), len(synth), len(real_train), real_repeat, len(mon), device))
    dl = torch.utils.data.DataLoader(data, batch_size=batch, shuffle=True, collate_fn=collate, num_workers=workers,
                                     drop_last=True, persistent_workers=workers > 0)
    mdl = torch.utils.data.DataLoader(mon, batch_size=32, collate_fn=collate, num_workers=0)
    model = CRNN(len(cs)).to(device)
    log("parameters: %.2fM" % (sum(p.numel() for p in model.parameters()) / 1e6))
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    total = steps_limit or epochs * len(dl)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=total, pct_start=0.1)
    ctc = nn.CTCLoss(blank=0, zero_infinity=True)
    scaler = torch.amp.GradScaler(enabled=device == "cuda")
    best, step = 9.0, 0
    for ep in range(1, epochs + 1):
        model.train()
        t0, run = time.time(), 0.0
        for X, Y, L, Wp in dl:
            X = X.to(device)
            with torch.autocast(device_type="cuda", enabled=device == "cuda"):
                logits = model(X)
            lp = logits.float().log_softmax(-1).permute(1, 0, 2)                  # T,B,C
            T = lp.shape[0]
            in_len = torch.clamp((Wp // 4), max=T)
            loss = ctc(lp, Y, in_len, L)
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            scaler.step(opt)
            scaler.update()
            sched.step()
            run += loss.item()
            step += 1
            if step % 100 == 0:
                log("  step %d/%d loss %.3f" % (step, total, run / 100)); run = 0.0
            if steps_limit and step >= steps_limit:
                break
        cer = evaluate(model, mdl, cs, device)
        log("epoch %d | %.0fs | monitor CER (visual order, held-out val pages) %.3f" % (ep, time.time() - t0, cer))
        torch.save(model.state_dict(), os.path.join(out_dir, "last.pt"))
        if cer < best:
            best = cer
            torch.save(model.state_dict(), os.path.join(out_dir, "best.pt"))
        if steps_limit and step >= steps_limit:
            break
    log("best monitor CER %.3f" % best)
    return model, cs


def load_model(out_dir, device="cpu", which="best.pt"):
    cs = Charset.load(os.path.join(out_dir, "charset.json"))
    m = CRNN(len(cs)).to(device)
    m.load_state_dict(torch.load(os.path.join(out_dir, which), map_location=device))
    return m.eval(), cs


# ------------------------------------------------------------------ forced alignment
def ctc_align(logp, target, blank=0):
    """Viterbi forced alignment. logp: (T, C) log-probs, target: list of ids.
    Returns (spans, score): spans[k] = (first_frame, last_frame+1) of target char k, score = mean log-prob per frame;
    (None, -inf) if the target cannot fit in T frames."""
    T = logp.shape[0]
    L = len(target)
    S = 2 * L + 1
    if L == 0 or T < L:
        return None, float("-inf")
    ext = np.full(S, blank, np.int64)
    ext[1::2] = target
    NEG = -1e30
    dp = np.full((T, S), NEG, np.float32)
    bp = np.zeros((T, S), np.int8)
    dp[0, 0] = logp[0, blank]
    dp[0, 1] = logp[0, ext[1]]
    allow2 = np.zeros(S, bool)
    allow2[2:] = (ext[2:] != blank) & (ext[2:] != ext[:-2])
    for t in range(1, T):
        prev = dp[t - 1]
        m1 = np.concatenate(([NEG], prev[:-1]))
        m2 = np.where(allow2, np.concatenate(([NEG, NEG], prev[:-2])), NEG)
        st = np.stack([prev, m1, m2])
        arg = st.argmax(0)
        dp[t] = st.max(0) + logp[t, ext]
        bp[t] = arg
    s = S - 1 if (S < 2 or dp[T - 1, S - 1] >= dp[T - 1, S - 2]) else S - 2
    if dp[T - 1, s] <= NEG / 2:
        return None, float("-inf")
    score = float(dp[T - 1, s]) / T
    state = np.zeros(T, np.int64)
    for t in range(T - 1, -1, -1):
        state[t] = s
        s -= int(bp[t, s])
    spans = []
    for k in range(L):
        fr = np.where(state == 2 * k + 1)[0]
        spans.append((int(fr[0]), int(fr[-1]) + 1) if len(fr) else (0, 0))
    return spans, score


def ink_mask(gray):
    g = cv2.GaussianBlur(gray, (3, 3), 0)
    _, bw = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    return bw > 0


def word_boxes(model, cs, gray, text, device="cpu"):
    """Align `text` (reading order) to the line image. Returns (boxes, confidence) with one [x, y, w, h] per logical
    word, in the coordinates of `gray`. Boxes come from tiling the line between the aligned words, then snapping each
    region to the ink it contains."""
    x = torch.from_numpy(prep(gray))[None, None].to(device)
    with torch.no_grad():
        logp = model(x).float().log_softmax(-1)[0].cpu().numpy()
    T = logp.shape[0]
    toks = to_visual(text)
    ids, tok_range = [], []
    for j, (_, v) in enumerate(toks):
        a = len(ids)
        ids += cs.encode(v)
        tok_range.append((a, len(ids)))
        if j < len(toks) - 1:
            ids += cs.encode(" ")
    spans, score = ctc_align(logp, ids)
    n_words = len(toks)
    if spans is None or any(b <= a for a, b in tok_range):
        return None, float("-inf")
    Hh, Ww = gray.shape
    fx = Ww / T
    ext = [(spans[a][0] * fx, spans[b - 1][1] * fx) for a, b in tok_range]                 # left to right
    bounds = [0.0] + [(ext[i][1] + ext[i + 1][0]) / 2 for i in range(n_words - 1)] + [float(Ww)]
    bw = ink_mask(gray)
    out = [None] * n_words
    for i, (logical_idx, _) in enumerate(toks):
        x0, x1 = int(bounds[i]), max(int(bounds[i]) + 1, int(np.ceil(bounds[i + 1])))
        sub = bw[:, x0:x1]
        ys, xs = np.where(sub)
        if len(xs) == 0:
            out[logical_idx] = [float(x0), 0.0, float(x1 - x0), float(Hh)]
        else:
            out[logical_idx] = [float(x0 + xs.min()), float(ys.min()), float(xs.max() - xs.min() + 1), float(ys.max() - ys.min() + 1)]
    return out, score


def x_iou(a, b):
    lo, hi = max(a[0], b[0]), min(a[0] + a[2], b[0] + b[2])
    inter = max(0.0, hi - lo)
    union = a[2] + b[2] - inter
    return inter / union if union > 0 else 0.0


def eval_alignment_synth(model, cs, folder, n=300, device="cpu", seed=5):
    """Degrade synthetic lines, align the known text, compare with the browser's true word boxes (horizontal IoU)."""
    ds = SynthDataset([folder], cs, augment=False)
    rng = random.Random(seed)
    ious, fails = [], 0
    for i in rng.sample(range(len(ds)), min(n, len(ds))):
        path, text, boxes = ds.items[i]
        img, bx = SR.degrade(read_gray(path), boxes, random.Random(i))
        pred, _ = word_boxes(model, cs, img, text, device)
        if pred is None or len(pred) != len(bx):
            fails += 1
            continue
        ious += [x_iou(p, t) for p, t in zip(pred, bx)]
    ious = np.array(ious)
    return {"words": int(len(ious)), "failed_lines": fails, "mean_x_iou": float(ious.mean()) if len(ious) else 0.0,
            "pct_iou_ge_0.5": float((ious >= 0.5).mean() * 100) if len(ious) else 0.0,
            "pct_iou_ge_0.7": float((ious >= 0.7).mean() * 100) if len(ious) else 0.0}


def export_word_boxes(model, cs, real_root, out_path, splits=("val", "test", "test_unseen"), device="cpu", limit=None, log=print):
    rows = [r for r in csv.DictReader(open(os.path.join(real_root, "real.tsv"), encoding="utf-8"), delimiter="\t")
            if r["split"] in splits]
    if limit:
        rows = rows[:limit]
    n_ok = 0
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write("crop\tpage_id\tsplit\ttext\tconfidence\tword_boxes\n")
        for k, r in enumerate(rows, 1):
            gray = read_gray(os.path.join(real_root, "img", r["crop"]))
            boxes, conf = word_boxes(model, cs, gray, r["text"], device)
            if boxes is None:
                f.write("\t".join([r["crop"], r["page_id"], r["split"], r["text"], "-inf", "[]"]) + "\n")
                continue
            n_ok += 1
            f.write("\t".join([r["crop"], r["page_id"], r["split"], r["text"], "%.4f" % conf,
                               json.dumps([[round(v, 1) for v in b] for b in boxes])]) + "\n")
            if k % 500 == 0:
                log("  aligned %d/%d" % (k, len(rows)))
    log("aligned %d of %d lines -> %s" % (n_ok, len(rows), out_path))
