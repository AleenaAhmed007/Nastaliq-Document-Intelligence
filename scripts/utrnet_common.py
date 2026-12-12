#!/usr/bin/env python3
"""
Shared UTRNet helpers used by the fine-tuned pipeline (utrnet_ft.py, ocr_image.py).

Not a standalone OCR runner. Model load / preprocess / CTC decode follow UTRNet's read.py;
fix_ltr_line repairs digit-group order on lines with no letters; aug_real is mild crop
augmentation for fine-tuning.

UTRNet code and weights: CC BY-NC-SA 4.0, non-commercial research use only.
"""
import math
import os
import sys
from types import SimpleNamespace

import cv2
import numpy as np
import torch
from PIL import Image

from eval_ocr import LATIN, URDU_LETTER
import re

NUMBER_GROUP = re.compile(r"[0-9۰-۹٠-٩]+(?:[-/.:,۔][0-9۰-۹٠-٩]+)+")
PART = re.compile(r"[0-9۰-۹٠-٩]+|.")


def load_charset(utrnet_dir):
    with open(os.path.join(utrnet_dir, "UrduGlyphs.txt"), encoding="utf-8") as f:
        chars = "".join(line.strip("\n") for line in f) + " "
    return ["[CTCblank]"] + list(chars)


def build_model(utrnet_dir, weights, n_class, device, imgH, imgW):
    sys.path.insert(0, os.path.abspath(utrnet_dir))
    from model import Model                                         # noqa: E402  (UTRNet repo)
    opt = SimpleNamespace(FeatureExtraction="HRNet", SequenceModeling="DBiLSTM", Prediction="CTC",
                          input_channel=1, output_channel=32, hidden_size=256, num_class=n_class,
                          imgH=imgH, imgW=imgW, num_fiducial=20, batch_max_length=100, device=device)
    model = Model(opt).to(device)
    model.load_state_dict(torch.load(weights, map_location=device))
    model.eval()
    return model


def preprocess(path, imgH, imgW):
    img = Image.open(path).convert("L").transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    w, h = img.size
    rw = min(imgW, math.ceil(imgH * w / float(h)))
    img = img.resize((max(1, rw), imgH), Image.Resampling.BICUBIC)
    a = (np.asarray(img, dtype=np.float32) / 255.0 - 0.5) / 0.5
    out = np.empty((imgH, imgW), dtype=np.float32)
    out[:, :rw] = a
    out[:, rw:] = a[:, rw - 1:rw]
    return out


def ctc_greedy(indices, charset):
    out, prev = [], 0
    for i in indices:
        if i != 0 and i != prev:
            out.append(charset[i])
        prev = i
    return "".join(out)


def fix_ltr_line(pred):
    """Reverse digit groups joined by separators when the line has no Urdu/Latin letters."""
    if URDU_LETTER.search(pred) or LATIN.search(pred):
        return pred
    return NUMBER_GROUP.sub(lambda m: "".join(reversed(PART.findall(m.group().replace("۔", "-")))), pred)


def aug_real(g, rng):
    """Mild augmentation for real crops (already photographed; no synthetic ink model)."""
    h, w = g.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rng.uniform(-0.8, 0.8), 1.0)
    M[0, :] *= rng.uniform(0.93, 1.07)
    g = cv2.warpAffine(g, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = np.clip(g.astype(np.float32) * rng.uniform(0.85, 1.1) + rng.uniform(-15, 15), 0, 255).astype(np.uint8)
    if rng.random() < 0.4:
        g = cv2.GaussianBlur(g, (0, 0), rng.uniform(0.3, 1.0))
    return g
