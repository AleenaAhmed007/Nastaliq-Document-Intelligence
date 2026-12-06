#!/usr/bin/env python3
"""
Priority #3: LLM before/after OCR correction on verified lines.

Input: existing line_align result.json pages (OCR only — no ground truth to the LLM).
Applies Gemini correction to each line's OCR text, then scores:
  - before LLM vs verified_lines.tsv
  - after LLM vs verified_lines.tsv
  - errors fixed / new errors introduced (char-level, on space-stripped strings)

Never sends verified_text / gold to the LLM.
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import shutil
import sys
import time

import paths as P

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from compare_modes_verified import (  # noqa: E402
    USABLE,
    aggregate,
    build_verified_refs,
    score_page,
)
from eval_ocr import align, normalise  # noqa: E402
from word_pipeline.llm_correct import _load_keys, correct_grouped  # noqa: E402

DEFAULT_PAGES = [
    "AJK_0479_p01", "AJK_0150_p01", "AJK_0137_p01", "AJK_0351_p01",
    "AJK_0148_p01", "AJK_0352_p01", "AJK_0079_p01", "AJK_0521_p01",
]


def char_ops(ref: str, hyp: str):
    """Return (subs, dels, ins) on space-stripped normalised strings."""
    a, b = normalise(ref).replace(" ", ""), normalise(hyp).replace(" ", "")
    _, ops = align(a, b)
    sub = dele = ins = 0
    for x, y in ops:
        if x == "∅":
            ins += 1
        elif y == "∅":
            dele += 1
        else:
            sub += 1
    return sub, dele, ins, len(a)


def line_error_delta(ref: str, before: str, after: str) -> dict:
    """Compare space-stripped edit distance before/after; classify fixed vs new."""
    ref_n = normalise(ref).replace(" ", "")
    b_n = normalise(before).replace(" ", "")
    a_n = normalise(after).replace(" ", "")
    dist_b = align(ref_n, b_n)[0]
    dist_a = align(ref_n, a_n)[0]
    # Approximate fixed/new via op-set difference on alignments is heavy;
    # use distance delta + whether strings changed.
    changed = b_n != a_n
    return {
        "dist_before": dist_b,
        "dist_after": dist_a,
        "chars_ref": len(ref_n),
        "improved": dist_a < dist_b,
        "worsened": dist_a > dist_b,
        "unchanged_quality": dist_a == dist_b,
        "text_changed": changed,
        "errors_fixed_est": max(0, dist_b - dist_a),
        "new_errors_est": max(0, dist_a - dist_b),
    }


def apply_llm_to_result(result: dict, model: str) -> tuple[dict, dict]:
    """
    Return (corrected_result, stats).
    LLM sees only OCR line text — never gold / verified_text.
    Uses line-level correction (fits line_align production path).
    """
    data = copy.deepcopy(result)
    lines = data.get("lines") or []
    t0 = time.time()
    corrected_lines = correct_grouped(lines, enabled=True, mode="line", model=model)
    n_line_text_changed = sum(
        1 for old, new in zip(lines, corrected_lines)
        if normalise(old.get("text") or "") != normalise(new.get("text") or "")
    )
    data["lines"] = corrected_lines
    data["mode"] = (data.get("mode") or "line_align") + "+llm"
    data["llm"] = {
        "enabled": True,
        "model": model,
        "correction_unit": "line",
        "lines_text_changed": n_line_text_changed,
        "seconds": round(time.time() - t0, 2),
        "gold_sent_to_llm": False,
    }
    stats = {
        "lines_text_changed": n_line_text_changed,
        "seconds": data["llm"]["seconds"],
    }
    return data, stats


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    ap = argparse.ArgumentParser(description="Priority #3 LLM before/after on verified lines")
    ap.add_argument("--pages", nargs="+", default=DEFAULT_PAGES)
    ap.add_argument("--before-dir", default=os.path.join("results", "word_ocr", "compare_priority2", "line_align"),
                    help="line_align OCR outputs (before LLM)")
    ap.add_argument("--out-dir", default=os.path.join("results", "word_ocr", "llm_priority3"))
    ap.add_argument("--verified", default=os.path.join("data", "annotations", "verified_lines.tsv"))
    ap.add_argument("--lines", default=os.path.join(P.PROCESSED_DIR, "lines.tsv"))
    ap.add_argument("--model", default="gemini-flash-lite-latest")
    ap.add_argument("--skip-llm", action="store_true", help="only re-score existing after/ outputs")
    args = ap.parse_args()

    keys = _load_keys()
    if not args.skip_llm and not keys:
        sys.exit("No Gemini API keys found (.gemini_keys or GEMINI_API_KEY). Cannot run LLM stage.")

    page_ids = list(args.pages)
    before_dir = args.before_dir
    after_dir = os.path.join(args.out_dir, "after_llm")
    os.makedirs(after_dir, exist_ok=True)
    os.makedirs(args.out_dir, exist_ok=True)

    refs, skipped, _ = build_verified_refs(args.verified, args.lines, set(page_ids))
    n_refs = sum(len(v) for v in refs.values())
    print("Verified refs: %d lines | skipped %s" % (n_refs, skipped), flush=True)
    print("LLM keys loaded: %d | gold_sent_to_llm=False" % len(keys), flush=True)

    types = {}
    with open(args.lines, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            types[r["page_id"]] = r.get("type")

    before_reports, after_reports = [], []
    deltas = []
    llm_stats_pages = []

    for pid in page_ids:
        before_path = os.path.join(before_dir, pid, "result.json")
        if not os.path.exists(before_path):
            print("SKIP missing before %s" % before_path, flush=True)
            continue
        with open(before_path, encoding="utf-8") as f:
            before = json.load(f)

        after_path = os.path.join(after_dir, pid, "result.json")
        if args.skip_llm and os.path.exists(after_path):
            with open(after_path, encoding="utf-8") as f:
                after = json.load(f)
            stats = (after.get("llm") or {})
        else:
            print("LLM correct %s ..." % pid, flush=True)
            after, stats = apply_llm_to_result(before, args.model)
            os.makedirs(os.path.dirname(after_path), exist_ok=True)
            with open(after_path, "w", encoding="utf-8") as f:
                json.dump(after, f, ensure_ascii=False, indent=2)
            # copy overlay if present (unchanged boxes)
            src_ov = os.path.join(before_dir, pid, "overlay.png")
            if os.path.exists(src_ov):
                shutil.copy2(src_ov, os.path.join(after_dir, pid, "overlay.png"))

        llm_stats_pages.append({"page_id": pid, **stats})

        br = score_page(before_path, refs, runtime=(before.get("stats") or {}).get("seconds"))
        ar = score_page(after_path, refs, runtime=stats.get("seconds"))
        if br:
            before_reports.append(br)
        if ar:
            after_reports.append(ar)

        # Per verified line delta
        page_refs = refs.get(pid) or {}
        before_lines = {ln["line_id"]: ln for ln in (before.get("lines") or [])}
        after_lines = {ln["line_id"]: ln for ln in (after.get("lines") or [])}
        for rid, ref in page_refs.items():
            btxt = (before_lines.get(rid) or {}).get("text") or ""
            atxt = (after_lines.get(rid) or {}).get("text") or ""
            d = line_error_delta(ref, btxt, atxt)
            d.update({"page_id": pid, "line_id": rid, "type": types.get(pid)})
            deltas.append(d)

    before_agg = aggregate(before_reports)
    after_agg = aggregate(after_reports)

    fixed = sum(d["errors_fixed_est"] for d in deltas)
    new_err = sum(d["new_errors_est"] for d in deltas)
    improved_lines = sum(1 for d in deltas if d["improved"])
    worsened_lines = sum(1 for d in deltas if d["worsened"])
    unchanged_lines = sum(1 for d in deltas if d["unchanged_quality"])
    text_changed_lines = sum(1 for d in deltas if d["text_changed"])

    per_page = []
    for br, ar in zip(before_reports, after_reports):
        per_page.append({
            "page_id": br["page_id"],
            "type": types.get(br["page_id"]),
            "scored_lines": br["scored_lines"],
            "CER_before": br["CER"],
            "CER_after": ar["CER"],
            "WER_tol_before": br["WER_tolerant"],
            "WER_tol_after": ar["WER_tolerant"],
            "char_acc_before": br["char_accuracy"],
            "char_acc_after": ar["char_accuracy"],
            "CER_delta": round(ar["CER"] - br["CER"], 1),
            "better": "after" if ar["CER"] < br["CER"] else ("before" if ar["CER"] > br["CER"] else "tie"),
        })

    out = {
        "experiment": "priority3_llm_before_after",
        "reference": args.verified,
        "baseline": "line_align OCR (no LLM)",
        "model": args.model,
        "gold_sent_to_llm": False,
        "pages": page_ids,
        "n_verified_lines": n_refs,
        "skipped_verified_rows": skipped,
        "aggregate_before": before_agg,
        "aggregate_after": after_agg,
        "error_accounting": {
            "lines_scored": len(deltas),
            "lines_text_changed_by_llm": text_changed_lines,
            "lines_improved": improved_lines,
            "lines_worsened": worsened_lines,
            "lines_unchanged_quality": unchanged_lines,
            "errors_fixed_est": fixed,
            "new_errors_introduced_est": new_err,
            "net_error_change_est": new_err - fixed,
            "note": (
                "errors_fixed_est / new_errors_est are from per-line edit-distance delta "
                "on space-stripped text (sum of improvements / regressions)."
            ),
        },
        "per_page": per_page,
        "llm_page_stats": llm_stats_pages,
    }
    with open(os.path.join(args.out_dir, "comparison.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    report = [
        "# Priority #3: LLM before / after (verified lines)",
        "",
        "**Baseline:** line_align OCR · **LLM:** %s · **Reference:** verified_lines.tsv" % args.model,
        "**Leakage check:** `gold_sent_to_llm = false` (LLM receives OCR text + word fragments only).",
        "",
        "## Aggregate",
        "",
        "| Metric | Before LLM | After LLM | Δ |",
        "|---|---|---|---|",
        "| CER | %s | %s | %+0.1f |" % (
            before_agg.get("CER"), after_agg.get("CER"),
            float(after_agg.get("CER") or 0) - float(before_agg.get("CER") or 0)),
        "| CER_nosp | %s | %s | %+0.1f |" % (
            before_agg.get("CER_nosp"), after_agg.get("CER_nosp"),
            float(after_agg.get("CER_nosp") or 0) - float(before_agg.get("CER_nosp") or 0)),
        "| Raw WER | %s | %s | %+0.1f |" % (
            before_agg.get("WER"), after_agg.get("WER"),
            float(after_agg.get("WER") or 0) - float(before_agg.get("WER") or 0)),
        "| WER_tolerant | %s | %s | %+0.1f |" % (
            before_agg.get("WER_tolerant"), after_agg.get("WER_tolerant"),
            float(after_agg.get("WER_tolerant") or 0) - float(before_agg.get("WER_tolerant") or 0)),
        "| Char accuracy | %s | %s | %+0.1f |" % (
            before_agg.get("char_accuracy"), after_agg.get("char_accuracy"),
            float(after_agg.get("char_accuracy") or 0) - float(before_agg.get("char_accuracy") or 0)),
        "| Scored lines | %s | %s | — |" % (before_agg.get("scored_lines"), after_agg.get("scored_lines")),
        "",
        "## Error accounting (space-stripped edit distance)",
        "",
        "| Quantity | Count |",
        "|---|---|",
        "| Lines improved | %d |" % improved_lines,
        "| Lines worsened | %d |" % worsened_lines,
        "| Lines unchanged quality | %d |" % unchanged_lines,
        "| Lines with text changed by LLM | %d |" % text_changed_lines,
        "| Errors fixed (est.) | %d |" % fixed,
        "| New errors introduced (est.) | %d |" % new_err,
        "| Net (new − fixed) | %d |" % (new_err - fixed),
        "",
        "## Per page",
        "",
        "| Page | Type | Lines | CER before | CER after | Better |",
        "|---|---|---|---|---|---|",
    ]
    for r in per_page:
        report.append("| %s | %s | %s | %s | %s | **%s** |" % (
            r["page_id"], r["type"], r["scored_lines"],
            r["CER_before"], r["CER_after"], r["better"]))

    net = new_err - fixed
    if float(after_agg.get("CER") or 99) < float(before_agg.get("CER") or 0) and net < 0:
        decision = "LLM correction **helps** on this batch (lower CER, net error reduction)."
    elif float(after_agg.get("CER") or 0) > float(before_agg.get("CER") or 0) or net > 0:
        decision = "LLM correction is **mixed/harmful** on this batch — do not enable by default."
    else:
        decision = "LLM correction has **little net effect** on this batch — keep optional (`--llm`)."

    report += [
        "",
        "## Decision",
        "",
        decision,
        "",
        "Default pipeline remains **line_align without LLM** unless this (or a larger) eval shows clear gains.",
    ]
    report_path = os.path.join(args.out_dir, "REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")
    print("Wrote %s" % report_path.replace("\\", "/"), flush=True)
    print("Before CER=%s After CER=%s | fixed=%d new=%d" % (
        before_agg.get("CER"), after_agg.get("CER"), fixed, new_err), flush=True)


if __name__ == "__main__":
    main()
