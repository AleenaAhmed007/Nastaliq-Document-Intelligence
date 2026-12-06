"""Optional LLM error correction: context-aware, meaning-preserving, no hallucination."""
from __future__ import annotations

import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load_keys() -> list[str]:
    keys = [os.getenv("GEMINI_API_KEY", ""), os.getenv("GEMINI_API_KEY_FALLBACK", "")]
    keys = [k.strip() for k in keys if k and k.strip()]
    if keys:
        return keys
    for kf in (os.path.join(ROOT, ".gemini_keys"), ".gemini_keys"):
        if os.path.exists(kf):
            with open(kf, encoding="utf-8") as f:
                keys = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
            if keys:
                return keys
    return []


PROMPT = """You correct OCR errors in Urdu Nastaliq document words.
Rules:
- Fix only clear OCR mistakes (wrong glyphs, broken ligatures, digit order).
- Do NOT invent words that are not supported by the OCR text or line context.
- Keep original meaning. Prefer the OCR word when unsure.
- Return JSON only: {"corrections":[{"word_id":"...","text":"..."}]}.
- Only include words you changed.

Line context: {line_text}

Words JSON:
{words_json}
"""


def correct_line_words(line_text: str, words: list[dict], model: str = "gemini-flash-lite-latest",
                       enabled: bool = False) -> list[dict]:
    """
    Ask an LLM to correct low-confidence / invalid words in one line.
    If disabled or no API key, returns words unchanged.
    """
    if not enabled:
        return words
    keys = _load_keys()
    if not keys:
        return words

    todo = [w for w in words if (not w.get("valid", True)) or float(w.get("confidence") or 0) < 0.55]
    if not todo:
        return words

    payload_words = [{"word_id": w["word_id"], "text": w.get("text") or "",
                      "confidence": w.get("confidence"), "flags": w.get("validation_flags")}
                     for w in todo]
    body = {
        "contents": [{"parts": [{"text": PROMPT.format(
            line_text=line_text,
            words_json=json.dumps(payload_words, ensure_ascii=False),
        )}]}],
        "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"},
    }

    data = None
    for key in keys:
        url = ("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s"
               % (model, key))
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except Exception:
            continue
    if not data:
        return words

    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        m = re.search(r"\{.*\}", text, re.S)
        parsed = json.loads(m.group(0) if m else text)
        fixes = {c["word_id"]: c["text"] for c in parsed.get("corrections") or []
                 if c.get("word_id") and isinstance(c.get("text"), str)}
    except Exception:
        return words

    out = []
    for w in words:
        item = dict(w)
        if w["word_id"] in fixes and fixes[w["word_id"]].strip():
            item["text_ocr"] = w.get("text")
            item["text"] = fixes[w["word_id"]].strip()
            item["llm_corrected"] = True
        else:
            item["llm_corrected"] = False
        out.append(item)
    return out


LINE_PROMPT = """You correct OCR errors in one Urdu Nastaliq document line.
Rules:
- Fix only clear OCR mistakes (wrong glyphs, broken ligatures, digit order, obvious missing spaces).
- Do NOT invent content that is not supported by the OCR line.
- Keep original meaning. Prefer the OCR text when unsure.
- Return JSON only: {{"text":"..."}} with the corrected full line (same language/script mix).

OCR line:
{line_text}
"""


def correct_line_text(line_text: str, model: str = "gemini-flash-lite-latest",
                      enabled: bool = False) -> tuple[str, bool]:
    """
    Correct a full OCR line string. Returns (text, changed).
    Never receives ground truth — caller must pass OCR output only.
    """
    if not enabled or not (line_text or "").strip():
        return line_text or "", False
    keys = _load_keys()
    if not keys:
        return line_text, False

    body = {
        "contents": [{"parts": [{"text": LINE_PROMPT.format(line_text=line_text)}]}],
        "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"},
    }
    data = None
    for key in keys:
        url = ("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s"
               % (model, key))
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except Exception:
            continue
    if not data:
        return line_text, False
    try:
        raw = data["candidates"][0]["content"]["parts"][0]["text"]
        m = re.search(r"\{.*\}", raw, re.S)
        parsed = json.loads(m.group(0) if m else raw)
        new = (parsed.get("text") or "").strip()
        if not new:
            return line_text, False
        return new, new != line_text.strip()
    except Exception:
        return line_text, False


def correct_grouped(lines: list[dict], enabled: bool = False,
                    mode: str = "line", model: str = "gemini-flash-lite-latest") -> list[dict]:
    """
    mode:
      line — correct full OCR line text (preferred for line_align eval)
      words — correct low-confidence word fragments then rebuild line text
    """
    if not enabled:
        return lines
    out = []
    for ln in lines:
        item = dict(ln)
        if mode == "line":
            new_text, changed = correct_line_text(ln.get("text") or "", model=model, enabled=True)
            item["text_ocr"] = ln.get("text")
            item["text"] = new_text
            item["llm_corrected"] = changed
            # keep word boxes; mark text on words unchanged unless single-token line
            item["words"] = list(ln.get("words") or [])
        else:
            words = correct_line_words(ln.get("text") or "", ln.get("words") or [],
                                       model=model, enabled=True)
            text = " ".join((w.get("text") or "").strip() for w in words if (w.get("text") or "").strip())
            item["words"] = words
            item["text_ocr"] = ln.get("text")
            item["text"] = text
            item["llm_corrected"] = text != (ln.get("text") or "")
        out.append(item)
    return out
