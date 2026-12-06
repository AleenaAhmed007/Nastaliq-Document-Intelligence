"""Reading order & grouping: lines top→bottom; Urdu RTL, Latin LTR within a line."""
from __future__ import annotations

from collections import defaultdict

from .script_detect import URDU_LETTER


def group_by_line(words: list[dict], lines: list[dict] | None = None) -> list[dict]:
    """
    Build ordered lines of words.

    Urdu-majority lines: right→left by box centre-x.
    Latin/digit-majority lines: left→right.
    """
    by_line: dict[str, list] = defaultdict(list)
    for w in words:
        by_line[w.get("line_id") or "ungrouped"].append(w)

    line_meta = {L["line_id"]: L for L in (lines or [])}
    ordered_ids = sorted(by_line.keys(), key=lambda lid: (
        line_meta.get(lid, {}).get("bbox", [0, 1e9])[1],
        -(line_meta.get(lid, {}).get("bbox", [0, 0])[0]),
    ))

    grouped = []
    for lid in ordered_ids:
        ws = by_line[lid]
        urdu_n = sum(1 for w in ws if (w.get("script") == "urdu") or URDU_LETTER.search(w.get("text") or ""))
        direction = "rtl" if urdu_n >= max(1, len(ws) - urdu_n) else "ltr"
        if direction == "rtl":
            ws = sorted(ws, key=lambda w: -(w["bbox"][0] + w["bbox"][2] / 2.0))
        else:
            ws = sorted(ws, key=lambda w: (w["bbox"][0] + w["bbox"][2] / 2.0))

        # Bidirectional runs: keep engine-script islands in their natural order
        text = " ".join((w.get("text") or "").strip() for w in ws if (w.get("text") or "").strip())
        meta = line_meta.get(lid) or {}
        grouped.append({
            "line_id": lid,
            "bbox": meta.get("bbox"),
            "direction": direction,
            "text": text,
            "gold_text": meta.get("gold_text") or "",
            "words": [{"word_id": w["word_id"], "text": w.get("text") or "",
                       "bbox": w["bbox"], "confidence": w.get("confidence"),
                       "script": w.get("script"), "crop": w.get("crop"),
                       "valid": w.get("valid", True)} for w in ws],
        })
    return grouped
