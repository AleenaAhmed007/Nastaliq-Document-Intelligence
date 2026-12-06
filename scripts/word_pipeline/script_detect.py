"""Script detection: Urdu vs English/digits for word routing."""
from __future__ import annotations

import re

import cv2
import numpy as np

URDU_LETTER = re.compile(r"[ؠ-يٮ-ۓەۺ-ۿ]")
LATIN = re.compile(r"[A-Za-z]")
DIGIT = re.compile(r"[0-9۰-۹٠-٩]")


def ink_features(crop_bgr: np.ndarray) -> dict:
    """Cheap visual cues before OCR (aspect, stroke density)."""
    if crop_bgr is None or crop_bgr.size == 0:
        return {"aspect": 1.0, "density": 0.0, "components": 0}
    gray = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2GRAY) if crop_bgr.ndim == 3 else crop_bgr
    h, w = gray.shape[:2]
    thr = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    density = float((thr > 0).mean())
    n, _, _, _ = cv2.connectedComponentsWithStats(thr, connectivity=8)
    return {"aspect": w / max(h, 1), "density": density, "components": max(0, n - 1)}


def guess_script(crop_bgr: np.ndarray | None = None, text_hint: str = "") -> str:
    """
    Return 'urdu' or 'latin'.

    Prefer a text hint (e.g. prior OCR). Otherwise use geometry: short wide dense
    crops with few components tend to be digit/English tokens; long connected
    strokes are typical of Nastaliq words.
    """
    if text_hint:
        if URDU_LETTER.search(text_hint):
            return "urdu"
        if LATIN.search(text_hint) or DIGIT.search(text_hint):
            return "latin"
    if crop_bgr is None:
        return "urdu"
    f = ink_features(crop_bgr)
    # Digits / English list markers are usually short and relatively sparse
    if f["aspect"] < 1.8 and f["components"] <= 4 and f["density"] < 0.28:
        return "latin"
    if f["aspect"] < 1.2 and f["components"] <= 3:
        return "latin"
    return "urdu"


def refine_script(pred: str, prior: str) -> str:
    """Reclassify after recognition using the predicted characters."""
    if URDU_LETTER.search(pred or ""):
        return "urdu"
    if LATIN.search(pred or "") or DIGIT.search(pred or ""):
        return "latin"
    return prior
