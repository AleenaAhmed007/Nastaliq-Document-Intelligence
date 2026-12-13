"""
Safety and validation guardrails for LLM OCR error correction.

Enforces safety safeguards:
  1. Preserve all digit sequences (ASCII 0-9, Urdu ۰-۹, Arabic-Indic ٠-٩) in exact order & script.
  2. Protect dates, reference numbers, SRO numbers, amounts, and alphanumeric identifiers containing digits.
  3. Preserve Latin-script tokens conservatively (reject removal, alteration, transliteration, or invention).
  4. Reject newly introduced foreign-script characters (e.g., Bengali, Devanagari, CJK).
  5. Reject empty or malformed API responses.
  6. Reject multi-line responses when a single line was requested.
  7. Reject markdown/commentary/wrapping-quote leakage (while allowing genuine notice-header `نوٹ:` lines).
  8. Reject excessive edits above a configurable normalised character edit-distance cap (default 0.35).
  9. Fall back to the original OCR prediction whenever validation fails and flag for human review.
"""
from __future__ import annotations

import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import eval_ocr as EV  # noqa: E402

# Digit sequences across ASCII, Urdu (Extended Arabic-Indic), and Arabic-Indic scripts
DIGIT_SEQ_RE = re.compile(r"[0-9۰-۹٠-٩]+")

# Contiguous ASCII Latin alphabetic tokens (ignores surrounding punctuation/spaces)
LATIN_TOKEN_RE = re.compile(r"[A-Za-z]+")

# Urdu official notice prefix ("نوٹ:") handled relative to raw_ocr rather than unconditionally rejected
URDU_NOTE_PREFIX_RE = re.compile(r"^\s*نوٹ\s*[:：]")
RAW_COLON_PREFIX_RE = re.compile(r"^\s*([^\s:：]{1,6})\s*[:：]")

# Structured numeric identifiers: dates (12-11-2026, 2026/02/09), ref/SRO ranges (8389-8400, 21A, F/1),
# currency/fee notations (-/2000, 2000/-), phone numbers (05827-960006), decimals (12.5)
PROTECTED_ID_RE = re.compile(
    r"(?:"
    r"-/[0-9۰-۹٠-٩]+|"                                           # Urdu fee prefix e.g. -/2000
    r"[0-9۰-۹٠-٩]+/-|"                                           # Suffix e.g. 2000/-
    r"[0-9۰-۹٠-٩]+(?:[-/.:][0-9۰-۹٠-٩]+)+|"                      # Dates, phones, ranges, decimals
    r"[A-Za-z]+[/-]?[0-9۰-۹٠-٩]+(?:[A-Za-z0-9۰-۹٠-٩/-]*)?|"      # Alphanumeric IDs e.g. F/1, S.R.O-12
    r"[0-9۰-۹٠-٩]+[A-Za-z]+(?:[A-Za-z0-9۰-۹٠-٩/-]*)?"            # e.g. 21A
    r")"
)

MARKDOWN_RE = re.compile(
    r"(```|`[^`]+`|\*\*[^*]+\*\*|^\s*#{1,6}\s|^\s*[-*•]\s+\S)",
    re.MULTILINE,
)
COMMENTARY_PREFIX_RE = re.compile(
    r"^\s*(?:"
    r"corrected(?:\s+target)?\s+line\s*:|"
    r"target\s+line\s*:|"
    r"output\s*:|"
    r"result\s*:|"
    r"here\s+is\s+|"
    r"the\s+corrected\s+|"
    r"note\s*:|"
    r"explanation\s*:|"
    r"no\s+(?:clear\s+)?(?:ocr\s+)?errors?\b|"
    r"unchanged\s*:|"
    r"\[(?:previous|target|next)\s+context|"
    r"تصحیح\s*:|"
    r"درست(?:\s+لائن)?\s*:|"
    r"وضاحت\s*:"
    r")",
    re.IGNORECASE,
)


def is_urdu_eligible(text: str | None) -> bool:
    """Return True iff text is non-empty and contains at least one Urdu letter."""
    return bool(EV.URDU_LETTER.search(text or ""))


def sanitize_tsv_field(text: str | None) -> str:
    """Make text safe for single-line tab-separated output without modifying normal characters."""
    if text is None:
        return ""
    return re.sub(r"[\r\n\t]+", " ", text).strip()


def extract_digit_sequences(text: str) -> list[str]:
    return DIGIT_SEQ_RE.findall(text or "")


def extract_protected_identifiers(text: str) -> list[str]:
    return PROTECTED_ID_RE.findall(text or "")


def extract_latin_tokens(text: str) -> list[str]:
    """Extract ordered contiguous ASCII Latin alphabetic tokens, ignoring surrounding punctuation/spaces."""
    return LATIN_TOKEN_RE.findall(text or "")


def _raw_starts_with_urdu_note_prefix(raw_ocr: str) -> bool:
    """Return True if raw_ocr already begins with an official notice `نوٹ:` header (or 1-char OCR typo like `آنوٹ:`)."""
    raw = raw_ocr or ""
    if URDU_NOTE_PREFIX_RE.match(raw):
        return True
    m = RAW_COLON_PREFIX_RE.match(raw)
    if not m:
        return False
    norm_tok = EV.normalise(m.group(1))
    return bool(norm_tok) and EV.edit(norm_tok, "نوٹ") <= 1


def _is_allowed_letter(ch: str) -> bool:
    """Allow Urdu/Arabic letters and Latin letters only (reject Bengali, Devanagari, CJK, etc.)."""
    cp = ord(ch)
    return (
        (0x0600 <= cp <= 0x06FF)
        or (0x0750 <= cp <= 0x077F)
        or (0x08A0 <= cp <= 0x08FF)
        or (0xFB50 <= cp <= 0xFDFF)
        or (0xFE70 <= cp <= 0xFEFF)
        or (0x0041 <= cp <= 0x005A)
        or (0x0061 <= cp <= 0x007A)
        or (0x00C0 <= cp <= 0x024F)
    )


def has_new_foreign_script(raw_ocr: str, candidate: str) -> bool:
    """Return True if candidate introduces any non-Urdu, non-Latin Unicode letter not present in raw_ocr."""
    orig_chars = set(raw_ocr or "")
    for ch in candidate or "":
        if ch in orig_chars:
            continue
        if unicodedata.category(ch).startswith("L") and not _is_allowed_letter(ch):
            return True
    return False


def has_commentary_or_markdown(raw_ocr: str, stripped_resp: str) -> bool:
    """Detect markdown syntax, meta-labels/commentary, or newly introduced wrapping quotes."""
    if not stripped_resp:
        return False
    if MARKDOWN_RE.search(stripped_resp):
        if not (re.match(r"^\s*[-*•]\s", raw_ocr)
                and not re.search(r"(```|`|\*\*|^\s*#)", stripped_resp, re.MULTILINE)):
            return True
    if COMMENTARY_PREFIX_RE.search(stripped_resp):
        return True
    m_note = URDU_NOTE_PREFIX_RE.match(stripped_resp)
    if m_note:
        if not _raw_starts_with_urdu_note_prefix(raw_ocr):
            return True
        remainder = stripped_resp[m_note.end():]
        if COMMENTARY_PREFIX_RE.search(remainder):
            return True
    for q_open, q_close in (('"', '"'), ("'", "'"), ("«", "»")):
        if (stripped_resp.startswith(q_open) and stripped_resp.endswith(q_close) and len(stripped_resp) >= 2
                and not (raw_ocr.strip().startswith(q_open) and raw_ocr.strip().endswith(q_close))):
            return True
    return False


def validate_correction(raw_ocr: str, raw_response: str | None, edit_cap: float = 0.35) -> dict:
    """
    Validate a single-line LLM response against all safety guardrails.

    Returns dict:
        accepted:           bool
        guarded_pred:       str  (candidate if accepted, else raw_ocr)
        guard_status:       'accepted' | 'unchanged' | 'rejected'
        reasons:            list[str]  (every violated guardrail, empty if accepted)
        needs_human_review: bool
        edit_ratio:         float | None
    """
    reasons: list[str] = []

    if raw_response is None or not isinstance(raw_response, str):
        return {
            "accepted": False,
            "guarded_pred": raw_ocr,
            "guard_status": "rejected",
            "reasons": ["malformed_response"],
            "needs_human_review": True,
            "edit_ratio": None,
        }

    stripped = raw_response.strip()

    # 1. Empty-output rejection
    if not stripped and (raw_ocr or "").strip():
        reasons.append("empty_output")

    # 2. Single-line output validation
    if "\n" in stripped or "\r" in stripped:
        reasons.append("multiline_output")

    # 3. Commentary / markdown rejection
    if has_commentary_or_markdown(raw_ocr or "", stripped):
        reasons.append("commentary_or_markdown")

    cand_single = re.sub(r"[\r\n\t]+", " ", stripped).strip()

    # 4. Strict digit-sequence preservation (exact ASCII / Urdu / Arabic-Indic digits & order)
    if extract_digit_sequences(cand_single) != extract_digit_sequences(raw_ocr or ""):
        reasons.append("digit_mismatch")

    # 5. Protected structured numeric identifiers (dates, ref numbers, SROs, amounts)
    orig_ids = extract_protected_identifiers(raw_ocr or "")
    cand_ids = extract_protected_identifiers(cand_single)
    if orig_ids and cand_ids != orig_ids:
        reasons.append("identifier_mismatch")

    # 5b. Foreign-script rejection (e.g., Bengali / Devanagari / CJK hallucinations)
    if has_new_foreign_script(raw_ocr or "", cand_single):
        reasons.append("foreign_script")

    # 5c. Conservative Latin-token preservation (prevent removal, transliteration, alteration, or invention)
    if extract_latin_tokens(cand_single) != extract_latin_tokens(raw_ocr or ""):
        reasons.append("latin_token_mismatch")

    # 6. Edit-distance safety cap (on project-normalised text)
    norm_orig = EV.normalise(raw_ocr or "")
    norm_cand = EV.normalise(cand_single)
    edit_ratio = EV.edit(norm_orig, norm_cand) / max(1, len(norm_orig))
    if edit_ratio > edit_cap:
        reasons.append("edit_cap_exceeded")

    # 7. Fallback to original OCR on any failure, flagged for human review
    if reasons:
        return {
            "accepted": False,
            "guarded_pred": raw_ocr,
            "guard_status": "rejected",
            "reasons": reasons,
            "needs_human_review": True,
            "edit_ratio": round(edit_ratio, 4),
        }

    if cand_single == raw_ocr:
        return {
            "accepted": True,
            "guarded_pred": raw_ocr,
            "guard_status": "unchanged",
            "reasons": [],
            "needs_human_review": False,
            "edit_ratio": round(edit_ratio, 4),
        }

    return {
        "accepted": True,
        "guarded_pred": cand_single,
        "guard_status": "accepted",
        "reasons": [],
        "needs_human_review": False,
        "edit_ratio": round(edit_ratio, 4),
    }
