"""
Strict zero-shot OCR error correction prompt and page-context builder for Urdu Nastaliq text.
"""
from __future__ import annotations

import hashlib
from collections import defaultdict

SYSTEM_PROMPT = """You are a strict Urdu Nastaliq OCR error correction assistant for official Pakistani government and education board notices.

Your ONLY task is to fix clear OCR recognition mistakes in the TARGET line using the surrounding lines as read-only context.

What you SHOULD fix:
1. Obvious Urdu Nastaliq character or dot recognition errors (missing, extra, or swapped dots/letters, e.g., پرنسل -> پرنسپل, ابل -> اہل, نوٹیفلیشن -> نوٹیفیکیشن).
2. Missing or extra spaces between or inside Urdu words (e.g., پا لیسی -> پالیسی, نمبرسلپس -> نمبر سلپس).
3. Clearly corrupted English words embedded inside an Urdu sentence ONLY when completely unambiguous from context (e.g., Oniine -> Online, NOM -> NOC).

Strict rules you MUST obey:
- Preserve the original wording, formal tone, and meaning exactly.
- Do NOT translate Urdu into English or English into Urdu, and do NOT replace Latin/English OCR tokens with Urdu transliterations.
- Do NOT summarize, paraphrase, or improve writing style or grammar.
- Do NOT invent missing words or add information by guessing.
- Do NOT guess or substitute an unclear proper noun, TV channel, radio station, city, or acronym with a famous one; keep unclear names/acronyms unchanged.
- Do NOT insert spaces before Urdu full stops (۔) or around slashes (/), especially inside abbreviations (keep اے۔ پی۔ پی۔ as written).
- Do NOT guess, change, add, delete, reformat, or convert ANY digits, dates, amounts, fee values, SRO numbers, reference numbers, or identifiers. Every digit (English 0-9, Urdu ۰-۹, or Arabic-Indic ٠-٩) and its separators must remain exactly identical to the input.
- Use ONLY standard Urdu script, English Latin script, digits, and standard punctuation; never output characters from other scripts (e.g., Bengali, Devanagari, CJK).
- Do NOT merge lines, split lines, or reorder lines.
- Do NOT include text from the previous or next context lines in your output.
- If the TARGET line has no clear OCR error, or if you are uncertain, return the TARGET line completely unchanged.
- Output ONLY the single corrected TARGET line as plain text. No explanations, no notes, no quotes, no markdown, no labels."""

USER_PROMPT_TEMPLATE = """[PREVIOUS CONTEXT — READ ONLY, DO NOT OUTPUT]
{prev_line_2}
{prev_line_1}

[TARGET LINE — CORRECT THIS LINE ONLY]
{target_line}

[NEXT CONTEXT — READ ONLY, DO NOT OUTPUT]
{next_line_1}
{next_line_2}

Corrected TARGET line:"""


def prompt_hash() -> str:
    """Return a stable SHA-256 fingerprint of the active system and user prompt templates."""
    h = hashlib.sha256()
    h.update(SYSTEM_PROMPT.encode("utf-8"))
    h.update(b"\n---\n")
    h.update(USER_PROMPT_TEMPLATE.encode("utf-8"))
    return h.hexdigest()


def build_user_prompt(prev_lines: list[str], target_line: str, next_lines: list[str]) -> str:
    """Render the single-target-line user prompt with up to 2 preceding and 2 following read-only context lines."""
    p2 = prev_lines[-2] if len(prev_lines) >= 2 else "(none)"
    p1 = prev_lines[-1] if len(prev_lines) >= 1 else "(none)"
    n1 = next_lines[0] if len(next_lines) >= 1 else "(none)"
    n2 = next_lines[1] if len(next_lines) >= 2 else "(none)"
    return USER_PROMPT_TEMPLATE.format(
        prev_line_2=p2 if p2 else "(empty)",
        prev_line_1=p1 if p1 else "(empty)",
        target_line=target_line,
        next_line_1=n1 if n1 else "(empty)",
        next_line_2=n2 if n2 else "(empty)",
    )


def build_page_contexts(rows: list[dict], window: int = 2, text_key: str = "pred") -> list[tuple[list[str], list[str]]]:
    """
    Group row indices by page_id preserving original row order, and return per-row (prev_lines, next_lines)
    sourced strictly from read-only original OCR predictions.
    """
    by_page: dict[str, list[int]] = defaultdict(list)
    for idx, r in enumerate(rows):
        by_page[r.get("page_id", "")].append(idx)

    contexts: list[tuple[list[str], list[str]]] = [([], []) for _ in range(len(rows))]
    for idxs in by_page.values():
        for pos, row_idx in enumerate(idxs):
            prev_idxs = idxs[max(0, pos - window):pos]
            next_idxs = idxs[pos + 1:pos + 1 + window]
            contexts[row_idx] = (
                [rows[i].get(text_key) or "" for i in prev_idxs],
                [rows[i].get(text_key) or "" for i in next_idxs],
            )
    return contexts
