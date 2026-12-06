"""Field extraction: map OCR into department / date / subject / reference_no."""
from __future__ import annotations

import re
from typing import Any

FIELD_LABELS = {
    "header_department": "department",
    "reference_no": "reference_no",
    "date": "date",
    "subject": "subject",
}

DATE_RE = re.compile(
    r"(?<!\d)(\d{1,2}\s*[-/.]\s*\d{1,2}\s*[-/.]\s*\d{2,4}|\d{4}\s*[-/.]\s*\d{1,2}\s*[-/.]\s*\d{1,2})(?!\d)"
)
# Broken OCR dates after مورخہ: allow missing digits / doubled separators
DATE_LOOSE = re.compile(
    r"(\d{1,4}\s*[-/.]+\s*\d{0,2}\s*[-/.]*\s*\d{0,4})"
)
REF_RE = re.compile(
    r"(?<!\d)(\d{2,5}\s*[-–/]\s*\d{2,5}(?:\s*/\s*\d{2,4})?|\d{3,5}\s*/\s*\d{2,4})(?!\d)"
)
MORAKHA = re.compile(r"مورخہ|مورخه|dated|امورحہ|امورخہ", re.I)
DIGIT_MAP = {chr(0x06F0 + i): str(i) for i in range(10)}
DIGIT_MAP.update({chr(0x0660 + i): str(i) for i in range(10)})


def _iou_xywh(a, b) -> float:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    ax1, ay1, bx1, by1 = ax + aw, ay + ah, bx + bw, by + bh
    ix0, iy0 = max(ax, bx), max(ay, by)
    ix1, iy1 = min(ax1, bx1), min(ay1, by1)
    iw, ih = max(0.0, ix1 - ix0), max(0.0, iy1 - iy0)
    inter = iw * ih
    if inter <= 0:
        return 0.0
    union = aw * ah + bw * bh - inter
    return inter / union if union > 0 else 0.0


def _centre_inside(box, region) -> bool:
    x, y, w, h = box
    rx, ry, rw, rh = region
    return (rx <= x + w / 2.0 <= rx + rw) and (ry <= y + h / 2.0 <= ry + rh)


def _words_in_region(words: list[dict], region_bbox, min_iou: float = 0.05) -> list[dict]:
    hits = []
    for w in words:
        if _centre_inside(w["bbox"], region_bbox) or _iou_xywh(w["bbox"], region_bbox) >= min_iou:
            hits.append(w)
    hits.sort(key=lambda w: (-(w["bbox"][0] + w["bbox"][2] / 2.0), w["bbox"][1]))
    return hits


def _lines_overlapping(lines: list[dict], region_bbox, min_iou: float = 0.05) -> list[dict]:
    hits = []
    for ln in lines or []:
        bb = ln.get("bbox")
        if not bb:
            continue
        if _centre_inside(bb, region_bbox) or _iou_xywh(bb, region_bbox) >= min_iou:
            hits.append(ln)
    hits.sort(key=lambda ln: ((ln.get("bbox") or [0, 0])[1], -((ln.get("bbox") or [0, 0])[0])))
    return hits


def _ocr_text_for_region(region_bbox, words: list[dict], lines: list[dict] | None) -> tuple[str, dict]:
    """Prefer overlapping line OCR text; fall back to word crops. Never use gold text."""
    olines = _lines_overlapping(lines or [], region_bbox)
    if olines:
        # Best: single highest-IoU line if one dominates; else join overlapping lines
        scored = [(_iou_xywh(ln["bbox"], region_bbox), ln) for ln in olines if ln.get("bbox")]
        scored.sort(key=lambda t: -t[0])
        if scored and scored[0][0] >= 0.25:
            text = (scored[0][1].get("text") or "").strip()
            ln = scored[0][1]
            return text, {
                "word_ids": [w["word_id"] for w in (ln.get("words") or [])],
                "crops": [w.get("crop") for w in (ln.get("words") or []) if w.get("crop")],
                "source": "line_ocr",
                "line_id": ln.get("line_id"),
            }
        text = " ".join((ln.get("text") or "").strip() for ln in olines if (ln.get("text") or "").strip())
        if text:
            return text, {
                "word_ids": [w["word_id"] for ln in olines for w in (ln.get("words") or [])],
                "crops": [w.get("crop") for ln in olines for w in (ln.get("words") or []) if w.get("crop")],
                "source": "multi_line_ocr",
            }
    hits = _words_in_region(words, region_bbox)
    text = " ".join((w.get("text") or "").strip() for w in hits if (w.get("text") or "").strip())
    return text, {
        "word_ids": [w["word_id"] for w in hits],
        "crops": [w.get("crop") for w in hits if w.get("crop")],
        "source": "word_ocr",
        "mean_confidence": round(
            sum(float(w.get("confidence") or 0) for w in hits) / max(len(hits), 1), 4
        ) if hits else None,
    }


def _ascii_digits(s: str) -> str:
    return "".join(DIGIT_MAP.get(c, c) for c in s)


def _clean_date(text: str) -> str:
    """Extract a date token; return '' if none found (do not dump full line)."""
    if not text:
        return ""
    text = _ascii_digits(text)
    for candidate in (text.replace(" ", ""), text, MORAKHA.split(text)[-1]):
        m = DATE_RE.search(candidate)
        if m:
            return re.sub(r"\s+", "", m.group(1))
    # After مورخہ / loose pattern — only if it looks date-like (≥4 digits total)
    tail = MORAKHA.split(text)[-1] if MORAKHA.search(text) else text
    m = DATE_LOOSE.search(tail)
    if m:
        tok = re.sub(r"\s+", "", m.group(1))
        if len(re.sub(r"\D", "", tok)) >= 4:
            return tok
    return ""


def _clean_ref(text: str) -> str:
    """Extract a reference token; return '' if none found."""
    if not text:
        return ""
    text = _ascii_digits(text)
    m = REF_RE.search(text)
    if m:
        return re.sub(r"\s+", "", m.group(1))
    # Fallback: first NNNN/YYYY or NNN-NN style near 'نمبر'
    m2 = re.search(r"(\d{2,5}\s*[/]\s*\d{2,4})", text)
    if m2:
        return re.sub(r"\s+", "", m2.group(1))
    return ""


def extract_fields(page: dict | None, words: list[dict], lines: list[dict] | None = None) -> dict[str, Any]:
    """
    Prefer annotated field *boxes* for localisation; fill text from OCR only
    (line_align line text overlapping the box, else word crops). Never copy gold text.
    """
    fields: dict[str, Any] = {k: None for k in ("department", "reference_no", "date", "subject")}
    regions = (page or {}).get("regions") or []

    for r in regions:
        fname = FIELD_LABELS.get(r.get("label") or "")
        if not fname or not r.get("bbox"):
            continue
        # Keep first (top-most) region per field if duplicates
        if fields[fname] is not None:
            continue
        text, evidence = _ocr_text_for_region(r["bbox"], words, lines)
        if fname == "date":
            text = _clean_date(text)
        elif fname == "reference_no":
            text = _clean_ref(text)
        fields[fname] = {
            "text": text,
            "bbox": r["bbox"],
            "region_id": r.get("id"),
            "flags": list(r.get("flags") or []),
            "evidence": evidence,
        }

    all_text = " ".join(
        [(ln.get("text") or "") for ln in (lines or [])] + [(w.get("text") or "") for w in words]
    )
    if fields["date"] is None or not (fields["date"] or {}).get("text"):
        cleaned = _clean_date(all_text)
        if DATE_RE.search(cleaned.replace(" ", "")) or DATE_RE.search(cleaned):
            fields["date"] = {
                "text": _clean_date(cleaned),
                "bbox": None,
                "region_id": None,
                "flags": ["regex"],
                "evidence": {"word_ids": [], "crops": [], "source": "regex"},
            }
    if fields["reference_no"] is None or not (fields["reference_no"] or {}).get("text"):
        cleaned = _clean_ref(all_text)
        if REF_RE.search(cleaned) or REF_RE.search(all_text):
            fields["reference_no"] = {
                "text": _clean_ref(all_text),
                "bbox": None,
                "region_id": None,
                "flags": ["regex"],
                "evidence": {"word_ids": [], "crops": [], "source": "regex"},
            }

    if fields["department"] is None or not (fields["department"] or {}).get("text"):
        candidates = sorted(
            [ln for ln in (lines or []) if (ln.get("text") or "")],
            key=lambda ln: (ln.get("bbox") or [0, 1e9])[1],
        )
        for ln in candidates[:3]:
            if len(ln["text"]) >= 12:
                fields["department"] = {
                    "text": ln["text"],
                    "bbox": ln.get("bbox"),
                    "region_id": ln.get("line_id"),
                    "flags": ["from_top_line"],
                    "evidence": {
                        "word_ids": [w["word_id"] for w in ln.get("words") or []],
                        "crops": [w.get("crop") for w in (ln.get("words") or []) if w.get("crop")],
                        "source": "top_line_ocr",
                    },
                }
                break
    return fields
