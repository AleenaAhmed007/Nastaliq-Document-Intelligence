"""Align line-level OCR text onto detected word boxes (evidence links)."""
from __future__ import annotations

import re

from .script_detect import URDU_LETTER

SPACE = re.compile(r"\s+")


def tokenize(text: str) -> list[str]:
    text = SPACE.sub(" ", (text or "").strip())
    return text.split(" ") if text else []


def line_direction(text: str) -> str:
    return "rtl" if URDU_LETTER.search(text or "") else "ltr"


def _order_boxes(boxes: list[dict], direction: str) -> list[dict]:
    def cx(b):
        return b["bbox"][0] + b["bbox"][2] / 2.0
    return sorted(boxes, key=lambda b: -cx(b) if direction == "rtl" else cx(b))


def align_tokens_to_boxes(tokens: list[str], boxes: list[dict], direction: str = "rtl",
                          confidence: float = 0.9) -> list[dict]:
    """
    Map OCR tokens onto word boxes by reading order + width-proportional packing.

    When counts match → 1:1. Otherwise assign each token to the box whose
    centre is nearest in cumulative-width space (keeps evidence boxes stable).
    """
    if not boxes:
        return []
    ordered = _order_boxes(boxes, direction)
    n_b = len(ordered)
    widths = [max(1.0, float(b["bbox"][2])) for b in ordered]
    total_w = sum(widths) or 1.0
    box_centres = []
    acc = 0.0
    for w in widths:
        box_centres.append(acc + w / 2.0)
        acc += w

    groups: list[list[str]] = [[] for _ in range(n_b)]
    if tokens:
        n_t = len(tokens)
        if n_t == n_b:
            for i, tok in enumerate(tokens):
                groups[i] = [tok]
        else:
            for ti, tok in enumerate(tokens):
                centre = (ti + 0.5) * (total_w / n_t)
                bi = min(range(n_b), key=lambda j: abs(box_centres[j] - centre))
                groups[bi].append(tok)

    out = []
    for b, toks in zip(ordered, groups):
        item = dict(b)
        text = " ".join(toks).strip()
        if URDU_LETTER.search(text):
            script = "urdu"
        elif text:
            script = "latin"
        else:
            script = "urdu" if direction == "rtl" else "latin"
        item.update({
            "text": text,
            "confidence": float(confidence),
            "engine": "line_align",
            "script": script,
            "aligned_from_line": True,
        })
        out.append(item)
    return out


def align_line_prediction(line_text: str, boxes: list[dict], confidence: float = 0.9) -> list[dict]:
    tokens = tokenize(line_text)
    direction = line_direction(line_text)
    return align_tokens_to_boxes(tokens, boxes, direction=direction, confidence=confidence)
