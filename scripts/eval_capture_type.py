#!/usr/bin/env python3
"""
Priority #5: capture-type / quality stress breakdown on verified val pages.

Splits line_align (and optional word) CER / WER by:
  - capture type: photo | scan | digital
  - low_res flag from page JSON (1 = low-res / phone-ish quality)

Uses existing pipeline outputs — no re-OCR required.

    python scripts/eval_capture_type.py
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

import paths as P

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from compare_modes_verified import aggregate, build_verified_refs, score_page  # noqa: E402


def page_meta(pages_dir: str, lines_tsv: str, page_ids: list[str]) -> dict:
    types = {}
    with open(lines_tsv, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["page_id"] in page_ids:
                types[r["page_id"]] = (r.get("type") or "unknown").strip() or "unknown"
    meta = {}
    for pid in page_ids:
        path = os.path.join(pages_dir, pid + ".json")
        low_res = None
        ptype = types.get(pid, "unknown")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                page = json.load(f)
            low_res = bool(page.get("low_res"))
            ptype = (page.get("type") or ptype or "unknown")
        meta[pid] = {"type": ptype, "low_res": low_res}
    return meta


def bucket_aggregate(reports: list[dict], meta: dict, key_fn) -> dict:
    buckets: dict[str, list] = {}
    for r in reports:
        if not r:
            continue
        k = key_fn(meta.get(r["page_id"]) or {})
        buckets.setdefault(k, []).append(r)
    out = {}
    for k, rs in sorted(buckets.items()):
        agg = aggregate(rs)
        agg["pages"] = [r["page_id"] for r in rs]
        agg["n_pages"] = len(rs)
        out[k] = agg
    return out


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    default_pages = [
        "AJK_0479_p01", "AJK_0150_p01", "AJK_0137_p01", "AJK_0351_p01",
        "AJK_0148_p01", "AJK_0352_p01", "AJK_0079_p01", "AJK_0521_p01",
    ]
    ap = argparse.ArgumentParser(description="Priority #5 capture-type stress breakdown")
    ap.add_argument("--pages", nargs="+", default=default_pages)
    ap.add_argument("--line-align-dir",
                    default=os.path.join("results", "word_ocr", "verified_val_batch"))
    ap.add_argument("--word-dir",
                    default=os.path.join("results", "word_ocr", "compare_priority2", "word"))
    ap.add_argument("--fields-metrics",
                    default=os.path.join("results", "word_ocr", "fields_layout_priority4", "metrics.json"))
    ap.add_argument("--out-dir",
                    default=os.path.join("results", "word_ocr", "capture_type_priority5"))
    ap.add_argument("--verified", default=os.path.join("data", "annotations", "verified_lines.tsv"))
    ap.add_argument("--lines", default=os.path.join(P.PROCESSED_DIR, "lines.tsv"))
    ap.add_argument("--pages-dir", default=os.path.join(P.PROCESSED_DIR, "pages"))
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    page_ids = list(args.pages)
    meta = page_meta(args.pages_dir, args.lines, page_ids)
    refs, skipped, _ = build_verified_refs(args.verified, args.lines, set(page_ids))

    def score_dir(pred_dir: str) -> list[dict]:
        out = []
        for pid in page_ids:
            path = os.path.join(pred_dir, pid, "result.json")
            if not os.path.exists(path):
                print("SKIP missing %s" % path, flush=True)
                continue
            r = score_page(path, refs)
            if r:
                r["type"] = meta[pid]["type"]
                r["low_res"] = meta[pid]["low_res"]
                out.append(r)
                print("%s  type=%s low_res=%s  CER=%.1f WER_tol=%.1f lines=%d" % (
                    pid, r["type"], r["low_res"], r["CER"], r["WER_tolerant"], r["scored_lines"]),
                    flush=True)
        return out

    print("=== line_align ===", flush=True)
    line_reports = score_dir(args.line_align_dir)
    print("=== word (if present) ===", flush=True)
    word_reports = score_dir(args.word_dir) if os.path.isdir(args.word_dir) else []

    def breakdown(reports):
        return {
            "by_type": bucket_aggregate(reports, meta, lambda m: m.get("type") or "unknown"),
            "by_low_res": bucket_aggregate(
                reports, meta,
                lambda m: "low_res" if m.get("low_res") else "normal_res",
            ),
            "overall": aggregate(reports),
        }

    line_bd = breakdown(line_reports)
    word_bd = breakdown(word_reports) if word_reports else None

    # Field / layout from Priority #4, split by type
    fields_by_type = {}
    if os.path.exists(args.fields_metrics):
        with open(args.fields_metrics, encoding="utf-8") as f:
            fm = json.load(f)
        buckets = {}
        for row in fm.get("per_page") or []:
            pid = row["page_id"]
            t = (meta.get(pid) or {}).get("type") or "unknown"
            buckets.setdefault(t, []).append(row)
        for t, rows in sorted(buckets.items()):
            maps = [r["layout_mAP_50"] for r in rows if r.get("layout_mAP_50") is not None]
            fields_by_type[t] = {
                "n_pages": len(rows),
                "mean_soft_field_f1": round(
                    sum(r["fields_soft_f1"] for r in rows) / max(len(rows), 1), 1),
                "mean_exact_field_f1": round(
                    sum(r["fields_exact_f1"] for r in rows) / max(len(rows), 1), 1),
                "mean_layout_mAP_50": round(sum(maps) / max(len(maps), 1), 1) if maps else None,
                "pages": [r["page_id"] for r in rows],
            }

    summary = {
        "experiment": "priority5_capture_type",
        "pages": page_ids,
        "page_meta": meta,
        "skipped_verified_rows": skipped,
        "line_align": line_bd,
        "word": word_bd,
        "fields_layout_by_type": fields_by_type,
        "notes": {
            "capture_type": "From page JSON / lines.tsv (photo, scan, digital).",
            "low_res": "Page JSON low_res flag (phone / compressed / small scans).",
            "scope": (
                "Same 8 verified val pages as Priorities #1–#4. "
                "Not a full-val sweep — stress slice only."
            ),
        },
    }
    with open(os.path.join(args.out_dir, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    def fmt_bucket_table(title: str, buckets: dict) -> list[str]:
        lines = [
            "### %s" % title, "",
            "| bucket | pages | lines | CER | CER_nosp | WER | WER_tolerant | char acc |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for k, a in buckets.items():
            lines.append(
                "| %s | %d | %d | **%.1f** | %.1f | %.1f | **%.1f** | %.1f |" % (
                    k, a.get("n_pages", 0), a.get("scored_lines", 0),
                    a.get("CER", 0), a.get("CER_nosp", 0), a.get("WER", 0),
                    a.get("WER_tolerant", 0), a.get("char_accuracy", 0))
            )
        lines.append("")
        return lines

    report = [
        "# Priority #5: capture-type / quality stress",
        "",
        "Same **8 verified val pages** as Priorities #1–#4. "
        "`line_align` predictions from `%s`."
        % args.line_align_dir.replace("\\", "/"),
        "",
        "## Page mix",
        "",
        "| page | type | low_res |",
        "|---|---|---|",
    ]
    for pid in page_ids:
        m = meta[pid]
        report.append("| %s | %s | %s |" % (pid, m["type"], m["low_res"]))

    report += ["", "## line_align OCR by capture type", ""]
    report += fmt_bucket_table("By capture type", line_bd["by_type"])
    report += fmt_bucket_table("By low_res flag", line_bd["by_low_res"])
    oa = line_bd["overall"]
    report += [
        "### Overall (this slice)",
        "",
        "| CER | WER_tolerant | scored lines |",
        "|---|---|---|",
        "| **%.1f** | **%.1f** | %d |" % (
            oa.get("CER", 0), oa.get("WER_tolerant", 0), oa.get("scored_lines", 0)),
        "",
    ]

    if word_bd:
        report += ["## word mode (experimental) by capture type", ""]
        report += fmt_bucket_table("By capture type", word_bd["by_type"])
        report += fmt_bucket_table("By low_res flag", word_bd["by_low_res"])

    if fields_by_type:
        report += [
            "## Field F1 / layout mAP by capture type",
            "",
            "(From Priority #4 metrics, mean over pages in each type.)",
            "",
            "| type | pages | mean soft Field F1 | mean exact Field F1 | mean mAP@0.5 |",
            "|---|---|---|---|---|",
        ]
        for t, a in fields_by_type.items():
            report.append("| %s | %d | %.1f | %.1f | %s |" % (
                t, a["n_pages"], a["mean_soft_field_f1"], a["mean_exact_field_f1"],
                a["mean_layout_mAP_50"]))
        report.append("")

    report += [
        "## Takeaways",
        "",
        "- Report OCR quality **by capture type**; phone/photo pages are a harder stress case than clean scans.",
        "- `low_res=1` pages check robustness to compression / small images.",
        "- `line_align` remains the recommended mode across types; `word` stays experimental.",
        "- This is an **8-page verified slice**, not a full validation sweep.",
        "",
        "## Caveats",
        "",
        "- No synthetic degradations applied — uses natural photo/scan/low_res labels from the dataset.",
        "- Field F1 still uses gold boxes for localisation (OCR reading only).",
        "- Translation not in scope; LLM optional and not used here.",
        "",
    ]

    report_path = os.path.join(args.out_dir, "REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")

    print("", flush=True)
    print("line_align by type:", {k: v.get("CER") for k, v in line_bd["by_type"].items()}, flush=True)
    print("line_align by low_res:", {k: v.get("CER") for k, v in line_bd["by_low_res"].items()}, flush=True)
    print("Wrote %s" % report_path, flush=True)


if __name__ == "__main__":
    main()
