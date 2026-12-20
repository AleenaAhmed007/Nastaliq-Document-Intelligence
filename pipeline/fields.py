"""Extract date, department, subject and reference number from layout boxes and OCR lines."""
from __future__ import annotations

import re

FIELD_CLASSES = {
    "department": "header_department",
    "reference_no": "reference_no",
    "date": "date",
    "subject": "subject",
}
DATE_RE = re.compile(
    r"(?<!\d)(\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}|\d{1,2}\s*[-/.]\s*\d{1,2}\s*[-/.]\s*\d{2,4})(?!\d)"
)
REF_RE = re.compile(
    r"(?<!\w)(\d{2,6}\s*[-/]\s*\d{2,6}(?:\s*[-/]\s*\d{2,4})?|\d{3,6}\s*/\s*\d{2,4})(?!\w)"
)
SUBJECT_HINTS = ("موضوع", "عنوان", "پریس ریلیز", "نوٹیفکیشن", "اطلاع", "اشتہار")
DEPT_HINTS = ("بورڈ", "محکمہ", "حکومت", "یونیورسٹی", "ادارہ", "کمیشن")


def area(box) -> float:
    x, y, right, bottom = box
    return max(0, right - x) * max(0, bottom - y)


def intersection(a, b) -> float:
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def overlap_fraction(inner, outer) -> float:
    denom = area(inner)
    return intersection(inner, outer) / denom if denom else 0.0


def line_blob(line: dict) -> str:
    parts = [(line.get("ocr_text") or "").strip(), (line.get("tesseract_text") or "").strip()]
    return " ".join(part for part in parts if part)


def _join_line_text(lines: list[dict]) -> str:
    ordered = sorted(lines, key=lambda line: (line.get("row", 0), -(line["bbox_xyxy"][2])))
    return " ".join((line.get("ocr_text") or "").strip() for line in ordered if (line.get("ocr_text") or "").strip())


def best_pattern(pattern, lines: list[dict], prefer_tesseract: bool = False):
    keys = ("tesseract_text", "ocr_text") if prefer_tesseract else ("ocr_text", "tesseract_text")
    for line in sorted(lines, key=lambda item: -item["bbox_xyxy"][1]):
        for key in keys:
            for match in pattern.finditer(line.get(key) or ""):
                value = match.group(1)
                compact = value.replace(" ", "")
                if pattern is REF_RE and (DATE_RE.fullmatch(compact) or compact.count("-") >= 2):
                    continue
                return value, line
    return "", None


def _best_detection(detections: list[dict], class_name: str) -> dict | None:
    matches = [d for d in detections if d.get("class_name") == class_name]
    if not matches:
        return None
    return max(matches, key=lambda d: float(d.get("confidence") or 0))


def _lines_in_region(lines: list[dict], box) -> list[dict]:
    hits = []
    for line in lines:
        if overlap_fraction(line["bbox_xyxy"], box) >= 0.4 or overlap_fraction(box, line["bbox_xyxy"]) >= 0.4:
            hits.append(line)
    return hits


def guess_field_lines(lines: list[dict]) -> dict[str, dict | None]:
    """Pick likely field lines from OCR text when layout field boxes are absent."""
    usable = [line for line in lines if (line.get("ocr_text") or line.get("tesseract_text") or "").strip()]
    guessed = {name: None for name in FIELD_CLASSES}
    if not usable:
        return guessed

    top = sorted(usable, key=lambda line: line["bbox_xyxy"][1])
    for line in top[:6]:
        text = line_blob(line)
        if any(hint in text for hint in DEPT_HINTS) or len(text) >= 18:
            guessed["department"] = line
            break
    if guessed["department"] is None:
        guessed["department"] = top[0]

    for line in top[:10]:
        text = line_blob(line)
        if any(hint in text for hint in SUBJECT_HINTS):
            guessed["subject"] = line
            break

    dated = [line for line in usable if DATE_RE.search(line_blob(line))]
    marked = [line for line in dated if any(hint in line_blob(line) for hint in ("مورخہ", "تاریخ", "date"))]
    pool = marked or dated
    if pool:
        guessed["date"] = max(pool, key=lambda line: line["bbox_xyxy"][1])

    refs = [
        line for line in usable
        if REF_RE.search(line_blob(line)) and (
            not DATE_RE.search(line_blob(line)) or "/" in line_blob(line)
        )
    ]
    if refs:
        guessed["reference_no"] = max(refs, key=lambda line: line["bbox_xyxy"][1])
    return guessed


def extract_fields(record: dict) -> dict:
    detections = record.get("detections") or []
    lines = record.get("lines") or []
    fields = {}
    guessed = guess_field_lines(lines)
    for field, class_name in FIELD_CLASSES.items():
        detection = _best_detection(detections, class_name)
        source = "layout"
        region_lines = []
        text = ""
        bbox = None
        if detection:
            bbox = detection["bbox_xyxy"]
            region_lines = _lines_in_region(lines, bbox)
            text = _join_line_text(region_lines)
        if not text and guessed.get(field):
            source = "ocr-heuristic"
            line = guessed[field]
            region_lines = [line]
            text = (line.get("ocr_text") or "").strip()
            bbox = line["bbox_xyxy"]
            detection = detection or {
                "detection_id": line.get("region_id") or line.get("detection_id"),
                "confidence": 0.35,
                "class_name": class_name,
            }
        if field == "date":
            value, line = best_pattern(DATE_RE, region_lines or lines, prefer_tesseract=True)
            if not value:
                value, line = best_pattern(DATE_RE, lines, prefer_tesseract=True)
            if value:
                text = value
                if line:
                    region_lines = [line]
                    bbox = line["bbox_xyxy"]
        if field == "reference_no":
            value, line = best_pattern(REF_RE, region_lines or lines, prefer_tesseract=True)
            if not value:
                value, line = best_pattern(REF_RE, lines, prefer_tesseract=True)
            if value:
                text = value
                if line:
                    region_lines = [line]
                    bbox = line["bbox_xyxy"]
        fields[field] = {
            "text": text,
            "bbox_xyxy": bbox,
            "region_id": None if not detection else detection.get("detection_id"),
            "confidence": None if not detection else detection.get("confidence"),
            "source": source if text else "missing",
            "line_ids": [line.get("line_id") for line in region_lines],
        }
    return fields


def page_text(lines: list[dict]) -> str:
    rows: dict[int, list[dict]] = {}
    for line in lines:
        rows.setdefault(int(line.get("row") or 0), []).append(line)
    parts = []
    for row in sorted(rows):
        cells = sorted(rows[row], key=lambda line: -line["bbox_xyxy"][2])
        parts.append("  |  ".join((cell.get("ocr_text") or "").strip() for cell in cells if (cell.get("ocr_text") or "").strip()))
    return "\n".join(part for part in parts if part)
