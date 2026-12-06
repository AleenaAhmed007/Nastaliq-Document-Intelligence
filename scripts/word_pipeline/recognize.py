"""Word recognition: UTRNet for Urdu, Tesseract (PSM 8) for English/digits."""
from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys
from types import SimpleNamespace

import cv2
import numpy as np

from .script_detect import guess_script, refine_script

DEFAULT_TESS = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


class UTRNetWordEngine:
    """Lazy-loaded UTRNet-Large, reused across words on a page."""

    def __init__(self, utrnet_dir="third_party/UTRNet",
                 weights="third_party/UTRNet/saved_models/UTRNet-Large/best_norm_ED.pth",
                 imgH=32, imgW=200, device=None):
        self.utrnet_dir = utrnet_dir
        self.weights = weights
        self.imgH = imgH
        self.imgW = imgW
        self.device = device
        self._model = None
        self._charset = None
        self._torch = None

    def _ensure(self):
        if self._model is not None:
            return
        import torch
        self._torch = torch
        if self.device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        with open(os.path.join(self.utrnet_dir, "UrduGlyphs.txt"), encoding="utf-8") as f:
            chars = "".join(line.strip("\n") for line in f) + " "
        self._charset = ["[CTCblank]"] + list(chars)
        sys.path.insert(0, os.path.abspath(self.utrnet_dir))
        from model import Model  # noqa: E402
        opt = SimpleNamespace(FeatureExtraction="HRNet", SequenceModeling="DBiLSTM", Prediction="CTC",
                              input_channel=1, output_channel=32, hidden_size=256,
                              num_class=len(self._charset), imgH=self.imgH, imgW=self.imgW,
                              num_fiducial=20, batch_max_length=100, device=self.device)
        model = Model(opt).to(self.device)
        model.load_state_dict(torch.load(self.weights, map_location=self.device))
        model.eval()
        self._model = model

    def _preprocess(self, path: str) -> np.ndarray:
        from PIL import Image
        img = Image.open(path).convert("L").transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        w, h = img.size
        rw = min(self.imgW, math.ceil(self.imgH * w / float(h)))
        img = img.resize((max(1, rw), self.imgH), Image.Resampling.BICUBIC)
        a = (np.asarray(img, dtype=np.float32) / 255.0 - 0.5) / 0.5
        out = np.empty((self.imgH, self.imgW), dtype=np.float32)
        out[:, :rw] = a
        out[:, rw:] = a[:, rw - 1:rw]
        return out

    @staticmethod
    def _ctc_greedy(indices, charset):
        out, prev = [], 0
        for i in indices:
            if i != 0 and i != prev:
                out.append(charset[i])
            prev = i
        return "".join(out)

    def recognize(self, path: str) -> tuple[str, float]:
        self._ensure()
        torch = self._torch
        x = self._preprocess(path)
        with torch.no_grad():
            logits = self._model(torch.from_numpy(x).unsqueeze(0).unsqueeze(0).to(self.device))
            # logits: [1, T, C]
            probs = torch.softmax(logits, dim=2)
            conf, idx = probs.max(2)
            text = self._ctc_greedy(idx[0].cpu().tolist(), self._charset)
            # mean max-prob over non-blank frames that survive CTC collapse
            keep = []
            prev = 0
            for p, i in zip(conf[0].cpu().tolist(), idx[0].cpu().tolist()):
                if i != 0 and i != prev:
                    keep.append(p)
                prev = i
            score = float(sum(keep) / len(keep)) if keep else 0.0
        return text, score


class TesseractWordEngine:
    def __init__(self, exe=None, lang="eng", tessdata=None, psm=8):
        self.exe = self._find(exe)
        self.lang = lang
        # Prefer a project-local tessdata folder when present (urd.traineddata etc.)
        if tessdata is None and os.path.isdir(os.path.join("third_party", "tessdata")):
            tessdata = os.path.join("third_party", "tessdata")
        self.tessdata = tessdata
        self.psm = psm

    @staticmethod
    def _find(given):
        for c in (given, shutil.which("tesseract"), DEFAULT_TESS):
            if c and os.path.exists(c):
                return c
        return None

    def recognize(self, path: str) -> tuple[str, float]:
        if not self.exe:
            return "", -1.0
        cmd = [self.exe, path, "stdout", "-l", self.lang, "--psm", str(self.psm), "--oem", "1"]
        if self.tessdata:
            cmd += ["--tessdata-dir", self.tessdata]
        cmd += ["-c", "tessedit_create_tsv=1"]
        r = subprocess.run(cmd, capture_output=True, env=dict(os.environ, OMP_THREAD_LIMIT="1"))
        if r.returncode != 0:
            return "", -1.0
        words, confs = [], []
        for line in r.stdout.decode("utf-8", "replace").splitlines()[1:]:
            f = line.split("\t")
            if len(f) >= 12 and f[0] == "5" and f[11].strip():
                words.append(f[11])
                confs.append(float(f[10]))
        text = " ".join(" ".join(words).split())
        conf = (sum(confs) / len(confs) / 100.0) if confs else -1.0
        return text, conf


def recognize_words(words: list[dict], utrnet: UTRNetWordEngine | None,
                    tess: TesseractWordEngine | None,
                    force_script: str | None = None) -> list[dict]:
    """
    Route each word crop: Urdu → UTRNet, English/digits → Tesseract.
    Attaches text, confidence, script, engine.
    """
    out = []
    for w in words:
        crop_path = w["crop"]
        bgr = cv2.imdecode(np.fromfile(crop_path, dtype=np.uint8), cv2.IMREAD_COLOR)
        script = force_script or guess_script(bgr)
        text, conf, engine = "", 0.0, "none"

        if script == "latin" and tess is not None and tess.exe:
            text, conf = tess.recognize(crop_path)
            engine = "tesseract"
            # If Tesseract is empty / low and UTRNet exists, try Urdu once
            if (not text or conf < 0.35) and utrnet is not None:
                u_text, u_conf = utrnet.recognize(crop_path)
                if u_text and u_conf >= conf:
                    text, conf, engine, script = u_text, u_conf, "utrnet", "urdu"
        elif utrnet is not None:
            text, conf = utrnet.recognize(crop_path)
            engine = "utrnet"
            # Digits misrouted to UTRNet often look better on Tesseract
            if tess is not None and tess.exe:
                from .script_detect import URDU_LETTER
                if not URDU_LETTER.search(text or ""):
                    t_text, t_conf = tess.recognize(crop_path)
                    if t_text and t_conf >= 0.55:
                        text, conf, engine, script = t_text, t_conf, "tesseract", "latin"
        elif tess is not None and tess.exe:
            text, conf = tess.recognize(crop_path)
            engine = "tesseract"

        script = refine_script(text, script)
        item = dict(w)
        item.update({"text": text, "confidence": round(float(conf), 4),
                     "script": script, "engine": engine})
        out.append(item)
    return out
