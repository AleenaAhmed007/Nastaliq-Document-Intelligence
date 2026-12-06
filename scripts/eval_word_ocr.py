#!/usr/bin/env python3
"""Score word-by-word OCR JSON against gold text_line transcriptions (CER / WER)."""
from __future__ import annotations

import argparse
import json
import os
import sys

from eval_ocr import edit, normalise


def project_wer(ref: str, pred: str) -> tuple[int, int]:
    """
    Spacing-tolerant WER: strip spaces, align characters, then cut the hypothesis
    into gold-word-length chunks. Counts a gold word wrong only if its glyphs differ.

    This matches how Urdu spacing varies in gold vs OCR (even frozen line OCR has
    ~54% raw WER on verified val with 14.5% CER).
    """
    rw = normalise(ref).split()
    if not rw:
        return 0, 0
    r = "".join(rw)
    p = normalise(pred).replace(" ", "")
    # Map each gold char index → pred char index via Levenshtein backtrace
    # Simple approach: align r and p, rebuild pred pieces by walking gold word lengths
    n, m = len(r), len(p)
    # DP
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + (r[i - 1] != p[j - 1]),
            )
    # backtrace: for each gold char, collect matched pred chars
    i, j = n, m
    # pred index aligned to each gold index (-1 if deleted)
    gold_to_pred = [-1] * n
    while i > 0 or j > 0:
        if i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + (r[i - 1] != p[j - 1]):
            gold_to_pred[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            gold_to_pred[i - 1] = -1
            i -= 1
        else:
            j -= 1

    wrong = 0
    g_i = 0
    for w in rw:
        span = gold_to_pred[g_i:g_i + len(w)]
        # reconstruct hyp chars for this gold word (skip deletions)
        hyp = "".join(p[k] for k in span if k >= 0)
        if hyp != w:
            wrong += 1
        g_i += len(w)
    return wrong, len(rw)


def score_result(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        r = json.load(f)

    rows = []
    for ln in r.get("lines") or []:
        ref = normalise(ln.get("gold_text") or "")
        pred = normalise(ln.get("text") or "")
        if not ref:
            continue
        rows.append((ln.get("line_id"), ref, pred))

    if not rows:
        return {"page_id": r.get("page_id"), "scored_lines": 0}

    cer_n = cer_d = 0
    cer_nosp_n = cer_nosp_d = 0
    wer_n = wer_d = 0
    wer_tol_n = wer_tol_d = 0
    exact = 0
    ned_sum = 0.0
    for _, ref, pred in rows:
        cd = edit(list(ref), list(pred))
        cer_n += cd
        cer_d += max(len(ref), 1)
        rn, pn = ref.replace(" ", ""), pred.replace(" ", "")
        cer_nosp_n += edit(list(rn), list(pn))
        cer_nosp_d += max(len(rn), 1)
        rw, pw = ref.split(), pred.split()
        wer_n += edit(rw, pw)
        wer_d += max(len(rw), 1)
        tn, td = project_wer(ref, pred)
        wer_tol_n += tn
        wer_tol_d += td
        exact += int(ref == pred)
        ned_sum += cd / max(len(ref), len(pred), 1)

    n = len(rows)
    cer = 100.0 * cer_n / cer_d
    wer = 100.0 * wer_n / wer_d
    wer_tol = 100.0 * wer_tol_n / max(wer_tol_d, 1)
    return {
        "page_id": r.get("page_id"),
        "mode": r.get("mode"),
        "engine_note": "word/line OCR text vs annotated gold lines",
        "scored_lines": n,
        "CER": round(cer, 1),
        "CER_nosp": round(100.0 * cer_nosp_n / cer_nosp_d, 1),
        "WER": round(wer, 1),
        "WER_tolerant": round(wer_tol, 1),
        "NED": round(100.0 * ned_sum / n, 1),
        "char_accuracy": round(100.0 - cer, 1),
        "word_accuracy_raw": round(max(0.0, 100.0 - wer), 1),
        "word_accuracy_tolerant": round(max(0.0, 100.0 - wer_tol), 1),
        "exact_pct": round(100.0 * exact / n, 1),
        "exact": exact,
        "note": (
            "Raw WER is high on this corpus even for frozen line hybrid (53.8% on verified val) "
            "because Urdu gold/OCR spacing is inconsistent. Prefer CER / WER_tolerant."
        ),
        "_raw": {
            "cer_n": cer_n, "cer_d": cer_d, "wer_n": wer_n, "wer_d": wer_d,
            "wer_tol_n": wer_tol_n, "wer_tol_d": wer_tol_d,
            "cer_nosp_n": cer_nosp_n, "cer_nosp_d": cer_nosp_d, "exact": exact, "n": n,
        },
        "examples": [
            {"line_id": lid, "gold": ref[:120], "pred": pred[:120]}
            for lid, ref, pred in rows[:5]
        ],
    }


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+", help="result.json from run_word_by_word.py")
    ap.add_argument("--out", default=None, help="optional JSON report path")
    args = ap.parse_args()

    reports = [score_result(p) for p in args.results]
    if len(reports) == 1:
        out = {k: v for k, v in reports[0].items() if k != "_raw"}
    else:
        cer_n = sum(r["_raw"]["cer_n"] for r in reports)
        cer_d = sum(r["_raw"]["cer_d"] for r in reports)
        wer_n = sum(r["_raw"]["wer_n"] for r in reports)
        wer_d = sum(r["_raw"]["wer_d"] for r in reports)
        wer_tol_n = sum(r["_raw"]["wer_tol_n"] for r in reports)
        wer_tol_d = sum(r["_raw"]["wer_tol_d"] for r in reports)
        cer_nosp_n = sum(r["_raw"]["cer_nosp_n"] for r in reports)
        cer_nosp_d = sum(r["_raw"]["cer_nosp_d"] for r in reports)
        exact = sum(r["_raw"]["exact"] for r in reports)
        n = sum(r["_raw"]["n"] for r in reports)
        cer = 100.0 * cer_n / max(cer_d, 1)
        wer = 100.0 * wer_n / max(wer_d, 1)
        wer_tol = 100.0 * wer_tol_n / max(wer_tol_d, 1)
        out = {
            "pages": [{k: v for k, v in r.items() if k != "_raw"} for r in reports],
            "scored_lines": n,
            "CER": round(cer, 1),
            "CER_nosp": round(100.0 * cer_nosp_n / max(cer_nosp_d, 1), 1),
            "WER": round(wer, 1),
            "WER_tolerant": round(wer_tol, 1),
            "char_accuracy": round(100.0 - cer, 1),
            "word_accuracy_raw": round(max(0.0, 100.0 - wer), 1),
            "word_accuracy_tolerant": round(max(0.0, 100.0 - wer_tol), 1),
            "exact_pct": round(100.0 * exact / max(n, 1), 1),
            "note": (
                "Raw WER is high on this corpus even for frozen line hybrid (53.8% on verified val) "
                "because Urdu gold/OCR spacing is inconsistent. Prefer CER / WER_tolerant."
            ),
        }

    print(json.dumps(out, ensure_ascii=False, indent=2))
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
