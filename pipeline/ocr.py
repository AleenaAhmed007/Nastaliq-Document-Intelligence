"""Line OCR using UTRNet, Tesseract routing, and the project's post-processing rules."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

from .runtime import UTRNET_DIR, ensure_imports, tesseract_exe, utrnet_weights

LATIN = re.compile(r"[A-Za-z]")
ALNUM = re.compile(r"[A-Za-z0-9]")
MIN_CONF = 70.0
MIN_LATIN = 3


class OCREngine:
    def __init__(self, img_h: int = 32, img_w: int = 800, seed: int = 0):
        ensure_imports()
        self.img_h = img_h
        self.img_w = img_w
        self.seed = seed
        self.weights = utrnet_weights()
        self.tess = tesseract_exe()
        self.fine_tuned = bool(self.weights and self.weights.name == "best.pt")
        self.model = None
        self.charset = None
        self.device = None
        if self.weights is not None:
            self._load_utrnet()

    def _load_utrnet(self) -> None:
        import torch
        from ocr_utrnet import build_model, load_charset

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.charset = load_charset(str(UTRNET_DIR))
        self.model = build_model(
            str(UTRNET_DIR), str(self.weights), len(self.charset),
            self.device, self.img_h, self.img_w,
        )

    def recognize_page(self, lines: list[dict], progress=None) -> list[dict]:
        results = []
        total = len(lines)
        for index, line in enumerate(lines, 1):
            crop = Path(line["crop_path"])
            text, meta = self.recognize_crop(crop)
            updated = dict(line)
            updated.update(meta)
            updated["raw_ocr"] = text
            updated["ocr_text"] = text
            results.append(updated)
            if progress:
                progress(index, total, text)
        return results

    def recognize_crop(self, crop: Path) -> tuple[str, dict]:
        utr = self._utrnet(crop) if self.model is not None else ""
        tess_text, tess_conf = ("", -1.0)
        if self.tess:
            lang = "eng" if self.model is not None else "urd+eng"
            tess_text, tess_conf = self._tesseract(crop, lang)
        text, source, why = self._route(utr, tess_text, tess_conf)
        text = self._postprocess(text)
        return text, {
            "ocr_source": source,
            "ocr_why": why,
            "utrnet_text": utr,
            "tesseract_text": tess_text,
            "tesseract_conf": tess_conf,
        }

    def _utrnet(self, crop: Path) -> str:
        import numpy as np
        import torch
        from ocr_utrnet import ctc_greedy, preprocess
        from postprocess_ocr import fix_ltr_line

        np.random.seed(self.seed)
        torch.manual_seed(self.seed)
        tensor = preprocess(str(crop), self.img_h, self.img_w)[None, None]
        with torch.no_grad():
            idx = self.model(torch.from_numpy(tensor).to(self.device)).argmax(2)[0].cpu().tolist()
        return fix_ltr_line(ctc_greedy(idx, self.charset))

    def _tesseract(self, crop: Path, lang: str) -> tuple[str, float]:
        cmd = [self.tess, str(crop), "stdout", "-l", lang, "--psm", "7", "--oem", "1",
               "-c", "tessedit_create_tsv=1"]
        result = subprocess.run(
            cmd, capture_output=True, env=dict(os.environ, OMP_THREAD_LIMIT="1"),
        )
        if result.returncode != 0:
            return "", -1.0
        words, confs = [], []
        for row in result.stdout.decode("utf-8", "replace").splitlines()[1:]:
            parts = row.split("\t")
            if len(parts) >= 12 and parts[0] == "5" and parts[11].strip():
                words.append(parts[11])
                confs.append(float(parts[10]))
        text = " ".join(" ".join(words).split())
        conf = sum(confs) / len(confs) if confs else -1.0
        return text, conf

    def _route(self, utr: str, tess: str, conf: float) -> tuple[str, str, str]:
        ensure_imports()
        from eval_ocr import URDU_LETTER

        if self.model is None:
            return tess, "tesseract", "tess-only"
        if not self.tess:
            return utr, "utrnet", "utr-only"
        if self.fine_tuned:
            use = (not URDU_LETTER.search(utr or "")) and len(LATIN.findall(tess or "")) >= MIN_LATIN
            return (tess, "tesseract", "A'") if use else (utr, "utrnet", "-")
        if not URDU_LETTER.search(utr or ""):
            return tess or utr, "tesseract", "A"
        if conf >= MIN_CONF and ALNUM.search(tess or ""):
            return tess, "tesseract", "B"
        return utr, "utrnet", "-"

    def _postprocess(self, text: str) -> str:
        ensure_imports()
        from serial_dash_rule import PAT as SERIAL_PAT
        return SERIAL_PAT.sub(lambda match: match.group(1) + "۔", text or "")


def tesseract_available() -> bool:
    return shutil.which("tesseract") is not None
