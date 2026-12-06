#!/usr/bin/env python3
"""
run_full_pipeline.py — Full Nastaliq document intelligence pipeline (WordByWord branch).

Stages (architecture diagram):
  1. Input page image(s)
  2. OpenCV preprocess
  3. Line + word detection
  4. Word cropping (evidence)
  5–7. Recognition (recommended: line_align hybrid) + word boxes
  8. Validation
  9. Optional LLM correction (--llm)
  10. Reading order
  11. Field extraction
  12. Structured JSON + evidence links
  13. Overlay preview
  14. CER / raw WER / WER_tolerant evaluation

Recommended presentation:
  "line-level OCR with word-level alignment and evidence"
  (not "word-level OCR recognition")

Examples:
  .venv-utrnet\\Scripts\\python scripts/run_full_pipeline.py --page AJK_0150_p01
  .venv-utrnet\\Scripts\\python scripts/run_full_pipeline.py --split val --limit 3
  .venv-utrnet\\Scripts\\python scripts/run_full_pipeline.py --page AJK_0150_p01 --mode word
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

from eval_word_ocr import score_result  # noqa: E402
from word_pipeline.pipeline import run_page, run_pages  # noqa: E402

CONFIG_PATH = os.path.join("configs", "word_pipeline.json")


def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {"recommended_mode": "line_align"}


def page_ids_for_split(split: str, lines_tsv: str) -> list[str]:
    ids, seen = [], set()
    with open(lines_tsv, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if r.get("split") != split:
                continue
            pid = r["page_id"]
            if pid not in seen:
                seen.add(pid)
                ids.append(pid)
    return ids


def evaluate_results(result_paths: list[str], out_dir: str) -> dict:
    reports = [score_result(p) for p in result_paths if os.path.exists(p)]
    reports = [r for r in reports if r.get("scored_lines")]
    if not reports:
        summary = {"scored_lines": 0, "note": "no gold lines to score"}
    elif len(reports) == 1:
        summary = {k: v for k, v in reports[0].items() if k != "_raw"}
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
        summary = {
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
            "note": reports[0].get("note"),
        }

    metrics_path = os.path.join(out_dir, "metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    report_lines = [
        "# Full pipeline evaluation",
        "",
        "- Mode presentation: **line-level OCR with word-level alignment and evidence**",
        "- Metrics path: `%s`" % metrics_path.replace("\\", "/"),
        "",
        "| Metric | Value |",
        "|---|---|",
    ]
    for key in ("scored_lines", "CER", "CER_nosp", "WER", "WER_tolerant",
                "char_accuracy", "word_accuracy_tolerant", "exact_pct"):
        if key in summary:
            report_lines.append("| %s | %s |" % (key, summary[key]))
    if summary.get("note"):
        report_lines += ["", "> " + summary["note"]]
    report_path = os.path.join(out_dir, "REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines) + "\n")
    summary["_metrics_json"] = metrics_path.replace("\\", "/")
    summary["_report_md"] = report_path.replace("\\", "/")
    return summary


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    cfg = load_config()
    ap = argparse.ArgumentParser(
        description="Full Nastaliq pipeline: OCR + word evidence + CER/WER eval")
    ap.add_argument("--page", nargs="+", default=None)
    ap.add_argument("--split", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--image", default=None)
    ap.add_argument("--page-id", default=None)
    ap.add_argument("--images-dir", default=P.PAGE_IMAGES)
    ap.add_argument("--pages-dir", default=os.path.join(P.PROCESSED_DIR, "pages"))
    ap.add_argument("--lines", default=os.path.join(P.PROCESSED_DIR, "lines.tsv"))
    ap.add_argument("--out-dir", default=os.path.join("results", "word_ocr", "full_pipeline"))
    ap.add_argument("--mode", choices=["line_align", "word"],
                    default=cfg.get("recommended_mode", "line_align"))
    ap.add_argument("--imgW", type=int, default=None,
                    help="default 800 for line_align, 400 for word")
    ap.add_argument("--yolo-weights", default=None)
    ap.add_argument("--no-utrnet", action="store_true")
    ap.add_argument("--no-tesseract", action="store_true")
    ap.add_argument("--llm", action="store_true")
    ap.add_argument("--tess-lang", default="eng")
    ap.add_argument("--tessdata", default=os.path.join("third_party", "tessdata"))
    ap.add_argument("--min-conf", type=float, default=0.35)
    ap.add_argument("--gap-frac", type=float, default=0.04)
    ap.add_argument("--no-deskew", action="store_true")
    ap.add_argument("--no-eval", action="store_true", help="skip CER/WER scoring")
    ap.add_argument("--utrnet", default=os.path.join("third_party", "UTRNet"))
    ap.add_argument("--weights", default=os.path.join(
        "third_party", "UTRNet", "saved_models", "UTRNet-Large", "best_norm_ED.pth"))
    args = ap.parse_args()

    if args.imgW is None:
        args.imgW = 800 if args.mode == "line_align" else 400

    print("=" * 60, flush=True)
    print("Nastaliq full pipeline", flush=True)
    print("  mode: %s" % args.mode, flush=True)
    print("  presentation: %s" % cfg.get("presentation", ""), flush=True)
    print("  out:  %s" % args.out_dir, flush=True)
    print("=" * 60, flush=True)

    common = dict(
        out_dir=args.out_dir,
        deskew_page=not args.no_deskew,
        yolo_weights=args.yolo_weights,
        use_utrnet=not args.no_utrnet,
        use_tesseract=not args.no_tesseract,
        llm_correct=args.llm,
        utrnet_dir=args.utrnet,
        utrnet_weights=args.weights,
        tess_lang=args.tess_lang,
        tessdata=args.tessdata if os.path.isdir(args.tessdata) else None,
        min_conf=args.min_conf,
        gap_frac=args.gap_frac,
        mode=args.mode,
        utrnet_imgW=args.imgW,
    )

    t0 = time.time()
    results = []

    if args.image:
        pid = args.page_id or os.path.splitext(os.path.basename(args.image))[0]
        results = [run_page(args.image, page_id=pid, pages_dir=args.pages_dir, **common)]
    else:
        page_ids = list(args.page or [])
        if args.split:
            if not os.path.exists(args.lines):
                sys.exit("missing %s" % args.lines)
            page_ids += page_ids_for_split(args.split, args.lines)
        seen, uniq = set(), []
        for p in page_ids:
            if p not in seen:
                seen.add(p)
                uniq.append(p)
        page_ids = uniq[: args.limit] if args.limit else uniq
        if not page_ids:
            sys.exit("pass --page, --split, or --image")
        results = run_pages(page_ids, images_dir=args.images_dir,
                            pages_dir=args.pages_dir, **common)

    result_paths = [r["_out_json"] for r in results if r.get("_out_json")]
    index = {
        "config": cfg,
        "mode": args.mode,
        "imgW": args.imgW,
        "pages": [{
            "page_id": r["page_id"],
            "json": r.get("_out_json"),
            "overlay": r.get("_overlay"),
            "n_words": r["stats"]["n_words"],
            "n_lines": r["stats"]["n_lines"],
            "seconds": r["stats"]["seconds"],
        } for r in results],
        "seconds_total": round(time.time() - t0, 2),
    }

    os.makedirs(args.out_dir, exist_ok=True)
    index_path = os.path.join(args.out_dir, "index.json")
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    metrics = None
    if not args.no_eval and result_paths:
        print("\n--- Evaluation (CER / WER / WER_tolerant) ---", flush=True)
        metrics = evaluate_results(result_paths, args.out_dir)
        index["metrics"] = {k: v for k, v in metrics.items() if not str(k).startswith("_")}
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, indent=2)
        print(json.dumps(index["metrics"], ensure_ascii=False, indent=2), flush=True)

    print("\nDONE", flush=True)
    print("  index:   %s" % index_path.replace("\\", "/"), flush=True)
    if metrics:
        print("  metrics: %s" % metrics.get("_metrics_json"), flush=True)
        print("  report:  %s" % metrics.get("_report_md"), flush=True)
    for r in results:
        print("  page %s -> %s (%d words, %.1fs)" % (
            r["page_id"], r.get("_out_json"), r["stats"]["n_words"], r["stats"]["seconds"]),
              flush=True)


if __name__ == "__main__":
    main()
