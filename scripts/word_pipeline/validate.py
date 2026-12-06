"""Per-crop OCR validation: charset, confidence, empty / garbage checks."""
from __future__ import annotations

import re
import unicodedata

from .script_detect import URDU_LETTER, LATIN, DIGIT

# Characters that never appear in these notices (CJK etc.)
FORBIDDEN = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]")
CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def normalise_word(s: str) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("ي", "ی").replace("ى", "ی").replace("ك", "ک").replace("ه", "ہ")
    s = re.sub(r"[ـ​-‏‪-‮⁦-⁩﻿ً-ْٰ]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def validate_word(word: dict, min_conf: float = 0.35) -> dict:
    """
    Attach validation flags. Does not rewrite text except light normalisation.
    """
    raw = word.get("text") or ""
    text = normalise_word(raw)
    flags = []
    ok = True

    if not text:
        flags.append("empty")
        ok = False
    if FORBIDDEN.search(text):
        flags.append("forbidden_script")
        ok = False
    if CTRL.search(raw):
        flags.append("control_chars")
        ok = False

    conf = float(word.get("confidence") or 0.0)
    if conf >= 0 and conf < min_conf:
        flags.append("low_confidence")
        ok = False

    script = word.get("script") or "urdu"
    if script == "urdu" and text and not URDU_LETTER.search(text) and not DIGIT.search(text):
        # Allowed: punctuation-only tokens
        if LATIN.search(text):
            flags.append("script_mismatch")
    if script == "latin" and URDU_LETTER.search(text):
        flags.append("script_mismatch")

    # Very short crop with long prediction is suspicious
    bbox = word.get("bbox") or [0, 0, 1, 1]
    if bbox[2] < 12 and len(text) > 6:
        flags.append("implausible_length")
        ok = False

    out = dict(word)
    out["text"] = text
    out["text_raw"] = raw
    out["valid"] = ok and "forbidden_script" not in flags and "empty" not in flags
    out["validation_flags"] = flags
    return out


def validate_words(words: list[dict], min_conf: float = 0.35) -> list[dict]:
    return [validate_word(w, min_conf=min_conf) for w in words]
