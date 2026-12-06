#!/usr/bin/env python3
"""
Priority #2: same-page word vs line_align on verified validation pages.

Scores both modes against verified_lines.tsv (joined via lines.tsv crop → region_id).
Writes REPORT.md + comparison.json under --out-dir.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time

import paths as P

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from eval_ocr import edit, normalise  # noqa: E402
from eval_word_ocr import project_wer  # noqa: E402
from word_pipeline.pipeline import run_pages  # noqa: E402

USABLE = {"gold_ok", "utrnet_ok", "corrected"}


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def build_verified_refs(verified_tsv: str, lines_tsv: str, page_ids: set[str]) -> dict:
    """
    -> {page_id: {region_id: verified_text}}
    Only usable statuses; join verified crop → lines.tsv region_id.
    """
    lines_by_crop = {}
    for r in read_tsv(lines_tsv):
        if r["page_id"] not in page_ids:
            continue
        crop = r["crop"].replace("\\", "/")
        lines_by_crop[crop] = r

    out = {pid: {} for pid in page_ids}
    skipped = {"no_crop": 0, "bad_status": 0, "empty": 0}
    for r in read_tsv(verified_tsv):
        pid = r.get("page_id") or ""
        if pid not in page_ids:
            continue
        status = (r.get("status") or "").strip()
        if status not in USABLE:
            skipped["bad_status"] += 1
            continue
        crop = (r.get("crop") or "").replace("\\", "/")
        meta = lines_by_crop.get(crop)
        if not meta:
            skipped["no_crop"] += 1
            continue
        text = normalise(r.get("verified_text") or "")
        if not text:
            skipped["empty"] += 1
            continue
        out[pid][meta["region_id"]] = text
    return out, skipped, lines_by_crop


def score_page(result_json: str, refs: dict, runtime: float | None = None) -> dict | None:
    with open(result_json, encoding="utf-8") as f:
        data = json.load(f)
    page_id = data["page_id"]
    page_refs = refs.get(page_id) or {}
    if not page_refs:
        return None

    by_line = {ln.get("line_id"): ln for ln in (data.get("lines") or [])}
    cer_n = cer_d = 0
    cer_nosp_n = cer_nosp_d = 0
    wer_n = wer_d = 0
    wer_tol_n = wer_tol_d = 0
    exact = 0
    n = 0
    missing_pred = 0
    for rid, ref in page_refs.items():
        ln = by_line.get(rid)
        if not ln:
            missing_pred += 1
            continue
        pred = normalise(ln.get("text") or "")
        n += 1
        cd = edit(list(ref), list(pred))
        cer_n += cd
        cer_d += max(len(ref), 1)
        rn, pn = ref.replace(" ", ""), pred.replace(" ", "")
        cer_nosp_n += edit(list(rn), list(pn))
        cer_nosp_d += max(len(rn), 1)
        wer_n += edit(ref.split(), pred.split())
        wer_d += max(len(ref.split()), 1)
        tn, td = project_wer(ref, pred)
        wer_tol_n += tn
        wer_tol_d += td
        exact += int(ref == pred)

    if n == 0:
        return None
    cer = 100.0 * cer_n / cer_d
    wer = 100.0 * wer_n / wer_d
    wer_tol = 100.0 * wer_tol_n / max(wer_tol_d, 1)
    return {
        "page_id": page_id,
        "mode": data.get("mode"),
        "scored_lines": n,
        "missing_pred_lines": missing_pred,
        "CER": round(cer, 1),
        "CER_nosp": round(100.0 * cer_nosp_n / max(cer_nosp_d, 1), 1),
        "WER": round(wer, 1),
        "WER_tolerant": round(wer_tol, 1),
        "char_accuracy": round(100.0 - cer, 1),
        "word_accuracy_tolerant": round(max(0.0, 100.0 - wer_tol), 1),
        "exact_pct": round(100.0 * exact / n, 1),
        "seconds": runtime if runtime is not None else (data.get("stats") or {}).get("seconds"),
        "_raw": {
            "cer_n": cer_n, "cer_d": cer_d, "cer_nosp_n": cer_nosp_n, "cer_nosp_d": cer_nosp_d,
            "wer_n": wer_n, "wer_d": wer_d, "wer_tol_n": wer_tol_n, "wer_tol_d": wer_tol_d,
            "exact": exact, "n": n,
        },
    }


def aggregate(reports: list[dict]) -> dict:
    reports = [r for r in reports if r]
    if not reports:
        return {"scored_lines": 0}
    cer_n = sum(r["_raw"]["cer_n"] for r in reports)
    cer_d = sum(r["_raw"]["cer_d"] for r in reports)
    cer_nosp_n = sum(r["_raw"]["cer_nosp_n"] for r in reports)
    cer_nosp_d = sum(r["_raw"]["cer_nosp_d"] for r in reports)
    wer_n = sum(r["_raw"]["wer_n"] for r in reports)
    wer_d = sum(r["_raw"]["wer_d"] for r in reports)
    wer_tol_n = sum(r["_raw"]["wer_tol_n"] for r in reports)
    wer_tol_d = sum(r["_raw"]["wer_tol_d"] for r in reports)
    exact = sum(r["_raw"]["exact"] for r in reports)
    n = sum(r["_raw"]["n"] for r in reports)
    secs = sum(float(r.get("seconds") or 0) for r in reports)
    cer = 100.0 * cer_n / max(cer_d, 1)
    wer = 100.0 * wer_n / max(wer_d, 1)
    wer_tol = 100.0 * wer_tol_n / max(wer_tol_d, 1)
    return {
        "scored_lines": n,
        "CER": round(cer, 1),
        "CER_nosp": round(100.0 * cer_nosp_n / max(cer_nosp_d, 1), 1),
        "WER": round(wer, 1),
        "WER_tolerant": round(wer_tol, 1),
        "char_accuracy": round(100.0 - cer, 1),
        "word_accuracy_tolerant": round(max(0.0, 100.0 - wer_tol), 1),
        "exact_pct": round(100.0 * exact / max(n, 1), 1),
        "seconds_total": round(secs, 1),
    }


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    default_pages = [
        "AJK_0479_p01", "AJK_0150_p01", "AJK_0137_p01", "AJK_0351_p01",
        "AJK_0148_p01", "AJK_0352_p01", "AJK_0079_p01", "AJK_0521_p01",
    ]
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", nargs="+", default=default_pages)
    ap.add_argument("--out-dir", default=os.path.join("results", "word_ocr", "compare_priority2"))
    ap.add_argument("--line-align-dir", default=os.path.join("results", "word_ocr", "verified_val_batch"),
                    help="reuse existing line_align outputs if present")
    ap.add_argument("--verified", default=os.path.join("data", "annotations", "verified_lines.tsv"))
    ap.add_argument("--lines", default=os.path.join(P.PROCESSED_DIR, "lines.tsv"))
    ap.add_argument("--images-dir", default=P.PAGE_IMAGES)
    ap.add_argument("--pages-dir", default=os.path.join(P.PROCESSED_DIR, "pages"))
    ap.add_argument("--imgW", type=int, default=800)
    ap.add_argument("--skip-run", action="store_true", help="only re-score existing outputs")
    ap.add_argument("--utrnet", default=os.path.join("third_party", "UTRNet"))
    ap.add_argument("--weights", default=os.path.join(
        "third_party", "UTRNet", "saved_models", "UTRNet-Large", "best_norm_ED.pth"))
    ap.add_argument("--tessdata", default=os.path.join("third_party", "tessdata"))
    args = ap.parse_args()

    page_ids = list(args.pages)
    os.makedirs(args.out_dir, exist_ok=True)
    word_dir = os.path.join(args.out_dir, "word")
    line_dir = os.path.join(args.out_dir, "line_align")
    os.makedirs(word_dir, exist_ok=True)
    os.makedirs(line_dir, exist_ok=True)

    refs, skipped, _ = build_verified_refs(args.verified, args.lines, set(page_ids))
    n_refs = sum(len(v) for v in refs.values())
    print("Verified refs usable: %d lines across %d pages (skipped %s)" % (
        n_refs, sum(1 for v in refs.values() if v), skipped), flush=True)

    # Capture type from lines.tsv
    types = {}
    for r in read_tsv(args.lines):
        types[r["page_id"]] = r.get("type")

    common = dict(
        deskew_page=True,
        use_utrnet=True,
        use_tesseract=True,
        llm_correct=False,
        utrnet_dir=args.utrnet,
        utrnet_weights=args.weights,
        tess_lang="eng",
        tessdata=args.tessdata if os.path.isdir(args.tessdata) else None,
        min_conf=0.35,
        gap_frac=0.04,
        utrnet_imgW=args.imgW,
        pages_dir=args.pages_dir,
    )

    if not args.skip_run:
        # line_align: reuse Priority #1 outputs when available, else run
        need_line = []
        for pid in page_ids:
            src = os.path.join(args.line_align_dir, pid, "result.json")
            dst = os.path.join(line_dir, pid, "result.json")
            if os.path.exists(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                if not os.path.exists(dst):
                    import shutil
                    # copy page folder essentials
                    src_page = os.path.join(args.line_align_dir, pid)
                    if os.path.isdir(src_page):
                        if os.path.exists(os.path.join(line_dir, pid)):
                            shutil.rmtree(os.path.join(line_dir, pid))
                        shutil.copytree(src_page, os.path.join(line_dir, pid))
                    print("REUSE line_align %s" % pid, flush=True)
            else:
                need_line.append(pid)
        if need_line:
            print("RUN line_align on %d pages..." % len(need_line), flush=True)
            run_pages(need_line, images_dir=args.images_dir, out_dir=line_dir,
                      mode="line_align", **common)

        print("RUN word on %d pages (imgW=%d)..." % (len(page_ids), args.imgW), flush=True)
        t0 = time.time()
        run_pages(page_ids, images_dir=args.images_dir, out_dir=word_dir,
                  mode="word", **common)
        print("word batch seconds: %.1f" % (time.time() - t0), flush=True)

    # Score both
    line_reports, word_reports = [], []
    rows = []
    for pid in page_ids:
        lr = score_page(os.path.join(line_dir, pid, "result.json"), refs)
        wr = score_page(os.path.join(word_dir, pid, "result.json"), refs)
        if lr:
            line_reports.append(lr)
        if wr:
            word_reports.append(wr)
        if lr and wr:
            better = "line_align" if lr["CER"] < wr["CER"] else (
                "word" if wr["CER"] < lr["CER"] else "tie")
            rows.append({
                "page_id": pid,
                "type": types.get(pid),
                "word_CER": wr["CER"],
                "line_align_CER": lr["CER"],
                "word_CER_nosp": wr["CER_nosp"],
                "line_align_CER_nosp": lr["CER_nosp"],
                "word_WER": wr["WER"],
                "line_align_WER": lr["WER"],
                "word_WER_tolerant": wr["WER_tolerant"],
                "line_align_WER_tolerant": lr["WER_tolerant"],
                "word_char_accuracy": wr["char_accuracy"],
                "line_align_char_accuracy": lr["char_accuracy"],
                "word_seconds": wr.get("seconds"),
                "line_align_seconds": lr.get("seconds"),
                "scored_lines": lr["scored_lines"],
                "better_CER": better,
            })

    line_agg = aggregate(line_reports)
    word_agg = aggregate(word_reports)

    comparison = {
        "experiment": "priority2_word_vs_line_align",
        "reference": args.verified,
        "imgW": args.imgW,
        "pages": page_ids,
        "alignment_note": (
            "Predictions matched to verified_lines.tsv via lines.tsv crop→region_id. "
            "Only status in {gold_ok, utrnet_ok, corrected}. "
            "word = independent word recognition; line_align = line-level OCR + word alignment/evidence."
        ),
        "skipped_verified_rows": skipped,
        "per_page": rows,
        "aggregate": {
            "line_align": line_agg,
            "word": word_agg,
        },
        "line_align_pages": [{k: v for k, v in r.items() if k != "_raw"} for r in line_reports],
        "word_pages": [{k: v for k, v in r.items() if k != "_raw"} for r in word_reports],
    }
    with open(os.path.join(args.out_dir, "comparison.json"), "w", encoding="utf-8") as f:
        json.dump(comparison, f, ensure_ascii=False, indent=2)

    # REPORT.md
    lines_out = [
        "# Priority #2: word vs line_align (same verified pages)",
        "",
        "**Reference:** `verified_lines.tsv` (joined via `lines.tsv` crop → region_id)",
        "**imgW:** %d for both modes · **UTRNet-Large** same weights" % args.imgW,
        "",
        "## Definitions",
        "",
        "- **word** — independent recognition on each word crop (experimental).",
        "- **line_align** — line-level hybrid OCR + word-level alignment and evidence (recommended candidate).",
        "",
        "Do not present line_align as word-level OCR recognition.",
        "",
        "## Aggregate",
        "",
        "| Mode | Lines | CER | CER_nosp | Raw WER | WER_tolerant | Char acc | Seconds |",
        "|---|---|---|---|---|---|---|---|",
        "| **line_align** | %s | **%s** | **%s** | **%s** | **%s** | **%s** | %s |" % (
            line_agg.get("scored_lines"), line_agg.get("CER"), line_agg.get("CER_nosp"),
            line_agg.get("WER"), line_agg.get("WER_tolerant"), line_agg.get("char_accuracy"),
            line_agg.get("seconds_total")),
        "| **word** | %s | %s | %s | %s | %s | %s | %s |" % (
            word_agg.get("scored_lines"), word_agg.get("CER"), word_agg.get("CER_nosp"),
            word_agg.get("WER"), word_agg.get("WER_tolerant"), word_agg.get("char_accuracy"),
            word_agg.get("seconds_total")),
        "",
        "## Per page (CER)",
        "",
        "| Page | Type | Word CER | Line-align CER | Better mode |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        lines_out.append("| %s | %s | %s | %s | **%s** |" % (
            r["page_id"], r["type"], r["word_CER"], r["line_align_CER"], r["better_CER"]))

    lines_out += [
        "",
        "## Per page (full metrics)",
        "",
        "| Page | Type | Lines | W CER | LA CER | W WER | LA WER | W WER_tol | LA WER_tol | W sec | LA sec |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines_out.append(
            "| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                r["page_id"], r["type"], r["scored_lines"],
                r["word_CER"], r["line_align_CER"],
                r["word_WER"], r["line_align_WER"],
                r["word_WER_tolerant"], r["line_align_WER_tolerant"],
                r["word_seconds"], r["line_align_seconds"],
            ))

    wins = sum(1 for r in rows if r["better_CER"] == "line_align")
    word_wins = sum(1 for r in rows if r["better_CER"] == "word")
    ties = sum(1 for r in rows if r["better_CER"] == "tie")
    lines_out += [
        "",
        "## Decision",
        "",
        "- Pages where **line_align** has lower CER: **%d / %d**" % (wins, len(rows)),
        "- Pages where **word** has lower CER: **%d / %d**" % (word_wins, len(rows)),
        "- Ties: %d" % ties,
        "",
        "Recommendation: keep **line_align** as production default unless word becomes competitive "
        "after a word-trained recognizer is available.",
        "",
        "Production default was **not** changed by this experiment.",
    ]
    report_path = os.path.join(args.out_dir, "REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines_out) + "\n")
    print("\nWrote %s" % report_path.replace("\\", "/"), flush=True)
    print("line_align CER=%s  word CER=%s" % (line_agg.get("CER"), word_agg.get("CER")), flush=True)


if __name__ == "__main__":
    main()
