"""Frozen line-level hybrid OCR (UTRNet-Large w800 + Tesseract eng), then word align."""
from __future__ import annotations

import os
import re
import tempfile

import cv2
import numpy as np

from combine_ocr import choose
from postprocess_ocr import fix_ltr_line

from .align import align_line_prediction
from .recognize import TesseractWordEngine, UTRNetWordEngine
from .script_detect import URDU_LETTER

ALNUM = re.compile(r"[A-Za-z0-9]")


def crop_line_png(image_bgr: np.ndarray, bbox_xywh, path: str, pad: int = 2) -> str:
    H, W = image_bgr.shape[:2]
    x, y, w, h = bbox_xywh
    x0 = max(0, int(x) - pad)
    y0 = max(0, int(y) - pad)
    x1 = min(W, int(x + w) + pad)
    y1 = min(H, int(y + h) + pad)
    crop = image_bgr[y0:y1, x0:x1]
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    cv2.imencode(".png", crop)[1].tofile(path)
    return path


def recognize_line_hybrid(
    line_crop_path: str,
    utrnet: UTRNetWordEngine | None,
    tess: TesseractWordEngine | None,
    min_conf: float = 70.0,
) -> tuple[str, float, str, str]:
    """
    Frozen hybrid rule from combine_ocr.py / frozen_config.json.

    Returns (text, confidence_0_to_1, source, why).
    """
    primary, p_conf = "", 0.0
    fallback, f01, f_conf_pct = "", -1.0, -1.0

    if utrnet is not None:
        primary, p_conf = utrnet.recognize(line_crop_path)
        primary = fix_ltr_line(primary or "")
    if tess is not None and tess.exe:
        # eng + PSM 7 for frozen hybrid routing; engine returns confidence in 0-1
        old_lang, old_psm = tess.lang, tess.psm
        tess.lang, tess.psm = "eng", 7
        fallback, f01 = tess.recognize(line_crop_path)
        tess.lang, tess.psm = old_lang, old_psm
        f_conf_pct = (f01 * 100.0) if f01 >= 0 else -1.0

    if utrnet is None:
        text = fix_ltr_line(fallback or "")
        return text, max(float(f01), 0.0), "tesseract", "-"

    text, source, why = choose(primary, fallback, f_conf_pct, min_conf=min_conf)
    text = fix_ltr_line(text or "")
    if source == "fallback":
        return text, max(f_conf_pct / 100.0, 0.0), "hybrid_tesseract", why
    return text, float(p_conf or 0.0), "hybrid_utrnet", why


def recognize_lines_and_align_words(
    image_bgr: np.ndarray,
    lines: list[dict],
    words: list[dict],
    utrnet: UTRNetWordEngine | None,
    tess: TesseractWordEngine | None,
    work_dir: str,
    page_id: str,
    min_conf_hybrid: float = 70.0,
) -> tuple[list[dict], list[dict]]:
    """
    OCR each line with the frozen hybrid, align tokens onto that line's word boxes.

    Line text becomes the reconstruction source for CER/WER; word boxes keep evidence.
    """
    by_line: dict[str, list] = {}
    for w in words:
        by_line.setdefault(w.get("line_id") or "ungrouped", []).append(w)

    aligned_words: list[dict] = []
    enriched_lines: list[dict] = []

    for li, line in enumerate(lines):
        lid = line["line_id"]
        line_path = os.path.join(work_dir, "lines", "%s_%s.png" % (page_id, lid))
        crop_line_png(image_bgr, line["bbox"], line_path)
        text, conf, eng, why = recognize_line_hybrid(line_path, utrnet, tess, min_conf=min_conf_hybrid)

        boxes = by_line.get(lid) or [{
            "word_id": "%s_W01" % lid,
            "bbox": list(line["bbox"]),
            "line_id": lid,
            "crop": line_path.replace("\\", "/"),
            "score": 1.0,
            "source": "line_fallback",
        }]
        aligned = align_line_prediction(text, boxes, confidence=conf)
        for w in aligned:
            w["line_engine"] = eng
            w["hybrid_why"] = why
            w["line_index"] = li
        aligned_words.extend(aligned)

        direction = "rtl" if URDU_LETTER.search(text or "") else "ltr"
        enriched_lines.append({
            **line,
            "text": text,
            "direction": direction,
            "confidence": conf,
            "engine": eng,
            "hybrid_why": why,
            "line_crop": line_path.replace("\\", "/"),
            "words": [{
                "word_id": w["word_id"],
                "text": w.get("text") or "",
                "bbox": w["bbox"],
                "confidence": w.get("confidence"),
                "script": w.get("script"),
                "crop": w.get("crop"),
                "valid": True,
            } for w in aligned],
        })

    # orphan words (no line)
    for lid, ws in by_line.items():
        if any(L["line_id"] == lid for L in lines):
            continue
        aligned_words.extend(ws)

    return aligned_words, enriched_lines
