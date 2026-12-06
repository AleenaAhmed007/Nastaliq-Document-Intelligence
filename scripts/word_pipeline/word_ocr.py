"""True word-by-word recognition: guided boxes + UTRNet/Tesseract per crop."""
from __future__ import annotations

import os
from collections import defaultdict

import cv2
import numpy as np

from postprocess_ocr import fix_ltr_line

from .align import tokenize
from .detect_words import crop_words, detect_words, lines_from_page_json
from .line_ocr import crop_line_png, recognize_line_hybrid
from .recognize import TesseractWordEngine, UTRNetWordEngine, recognize_words
from .script_detect import URDU_LETTER, guess_script


def _draft_token_counts(
    image_bgr: np.ndarray,
    lines: list[dict],
    utrnet: UTRNetWordEngine | None,
    tess: TesseractWordEngine | None,
    work_dir: str,
    page_id: str,
) -> dict[str, int]:
    """One line hybrid pass → token counts that guide word-box cuts."""
    counts = {}
    for line in lines:
        lid = line["line_id"]
        path = os.path.join(work_dir, "draft_lines", "%s_%s.png" % (page_id, lid))
        crop_line_png(image_bgr, line["bbox"], path)
        text, _, _, _ = recognize_line_hybrid(path, utrnet, tess)
        n = len(tokenize(text))
        # If draft failed, fall back to unconstrained projection later (n=1 → no guide)
        counts[lid] = max(1, n)
    return counts


def recognize_words_true(
    image_bgr: np.ndarray,
    binary: np.ndarray,
    page: dict | None,
    utrnet: UTRNetWordEngine | None,
    tess: TesseractWordEngine | None,
    work_dir: str,
    page_id: str,
    gap_frac: float = 0.04,
    yolo_weights: str | None = None,
) -> tuple[list[dict], list[dict], list[dict]]:
    """
    Full word-by-word path:

      1. draft line OCR → token count per line
      2. guided N-way word boxes
      3. UTRNet (Urdu) / Tesseract (latin-digits) on each crop
      4. rebuild line text from words (RTL)

    Returns (words, lines_meta, grouped_lines).
    """
    lines = lines_from_page_json(page) if page else []
    if not lines:
        from .detect_words import detect_lines_projection
        lines = detect_lines_projection(binary)

    counts = _draft_token_counts(image_bgr, lines, utrnet, tess, work_dir, page_id)
    lines2, raw_words = detect_words(
        binary, page=page, yolo_weights=yolo_weights, image_bgr=image_bgr,
        gap_frac=gap_frac, target_counts=counts,
    )
    if lines2:
        lines = lines2

    words_dir = os.path.join(work_dir, "words")
    words = crop_words(image_bgr, raw_words, words_dir, page_id)

    # Prefer UTRNet for almost everything; only send clear latin/digit crops to Tess
    recognized = []
    for w in words:
        crop_path = w["crop"]
        bgr = cv2.imdecode(np.fromfile(crop_path, dtype=np.uint8), cv2.IMREAD_COLOR)
        script = guess_script(bgr)
        text, conf, engine = "", 0.0, "none"

        if script == "latin" and tess is not None and tess.exe:
            old_psm = tess.psm
            tess.psm = 8
            text, conf = tess.recognize(crop_path)
            tess.psm = old_psm
            engine = "tesseract"
            if (not text or conf < 0.45) and utrnet is not None:
                u_text, u_conf = utrnet.recognize(crop_path)
                if u_text and u_conf >= conf:
                    text, conf, engine, script = u_text, u_conf, "utrnet", "urdu"
        elif utrnet is not None:
            text, conf = utrnet.recognize(crop_path)
            engine = "utrnet"
            if tess is not None and tess.exe and not URDU_LETTER.search(text or ""):
                old_psm, old_lang = tess.psm, tess.lang
                tess.psm, tess.lang = 8, "eng"
                t_text, t_conf = tess.recognize(crop_path)
                tess.psm, tess.lang = old_psm, old_lang
                if t_text and t_conf >= 0.60:
                    text, conf, engine, script = t_text, t_conf, "tesseract", "latin"
        elif tess is not None and tess.exe:
            old_psm = tess.psm
            tess.psm = 8
            text, conf = tess.recognize(crop_path)
            tess.psm = old_psm
            engine = "tesseract"

        text = fix_ltr_line(text or "")
        item = dict(w)
        item.update({
            "text": text,
            "confidence": round(float(conf), 4),
            "script": script if URDU_LETTER.search(text) or script == "latin" else (
                "urdu" if URDU_LETTER.search(text) else script),
            "engine": engine,
            "word_ocr": True,
        })
        if URDU_LETTER.search(text or ""):
            item["script"] = "urdu"
        recognized.append(item)

    # Rebuild lines from words (RTL for Urdu-majority)
    by_line = defaultdict(list)
    for w in recognized:
        by_line[w.get("line_id") or "ungrouped"].append(w)

    line_meta = {L["line_id"]: L for L in lines}
    grouped = []
    for lid in sorted(by_line.keys(), key=lambda i: (
        line_meta.get(i, {}).get("bbox", [0, 1e9])[1],
        -(line_meta.get(i, {}).get("bbox", [0, 0])[0]),
    )):
        ws = by_line[lid]
        urdu_n = sum(1 for w in ws if w.get("script") == "urdu" or URDU_LETTER.search(w.get("text") or ""))
        direction = "rtl" if urdu_n >= max(1, len(ws) - urdu_n) else "ltr"
        if direction == "rtl":
            ws = sorted(ws, key=lambda w: -(w["bbox"][0] + w["bbox"][2] / 2.0))
        else:
            ws = sorted(ws, key=lambda w: (w["bbox"][0] + w["bbox"][2] / 2.0))
        text = " ".join((w.get("text") or "").strip() for w in ws if (w.get("text") or "").strip())
        meta = line_meta.get(lid) or {}
        grouped.append({
            "line_id": lid,
            "bbox": meta.get("bbox"),
            "direction": direction,
            "text": text,
            "gold_text": meta.get("gold_text") or "",
            "engine": "word_by_word",
            "words": [{
                "word_id": w["word_id"],
                "text": w.get("text") or "",
                "bbox": w["bbox"],
                "confidence": w.get("confidence"),
                "script": w.get("script"),
                "crop": w.get("crop"),
                "engine": w.get("engine"),
                "valid": True,
            } for w in ws],
        })

    return recognized, lines, grouped
