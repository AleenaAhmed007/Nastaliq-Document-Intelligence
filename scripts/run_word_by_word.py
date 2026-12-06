#!/usr/bin/env python3
"""
run_word_by_word.py — Word-by-word OCR with evidence, validation and field mapping.

Implements the Final Architecture pipeline:
  preprocess → line/word detect → crop → script route (UTRNet | Tesseract) →
  validate → optional LLM correct → reading order → fields → structured JSON

Examples:
  # one page (uses annotated text_line boxes when present)
  python scripts/run_word_by_word.py --page AJK_0075_p01

  # several pages from a split
  python scripts/run_word_by_word.py --split val --limit 3

  # raw image without page JSON (projection line finder + deskew)
  python scripts/run_word_by_word.py --image path/to/scan.png --page-id demo_01

  # optional YOLO word weights + Gemini correction
  python scripts/run_word_by_word.py --page AJK_0075_p01 --yolo-weights weights/words.pt --llm

Recommended mode is line_align: line-level hybrid OCR + word-box evidence alignment.
Experimental --mode word: true per-crop word OCR (weaker with line-trained UTRNet).

UTRNet needs the .venv-utrnet environment (same as scripts/ocr_utrnet.py):
  .venv-utrnet\\Scripts\\python scripts/run_word_by_word.py --page AJK_0075_p01
Without UTRNet weights the run still works with Tesseract-only (--no-utrnet).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

import paths as P

# Allow `python scripts/run_word_by_word.py` to import the package next to it
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from word_pipeline.pipeline import run_page, run_pages  # noqa: E402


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


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    ap = argparse.ArgumentParser(description="Word-by-word Nastaliq OCR pipeline")
    ap.add_argument("--page", nargs="+", default=None, help="page_id(s), e.g. AJK_0075_p01")
    ap.add_argument("--split", default=None, help="run all pages that appear in lines.tsv for this split")
    ap.add_argument("--limit", type=int, default=0, help="cap number of pages (with --split / --page)")
    ap.add_argument("--image", default=None, help="single image path (skips pages dir lookup)")
    ap.add_argument("--page-id", default=None, help="override page id when using --image")
    ap.add_argument("--images-dir", default=P.PAGE_IMAGES)
    ap.add_argument("--pages-dir", default=os.path.join(P.PROCESSED_DIR, "pages"))
    ap.add_argument("--lines", default=os.path.join(P.PROCESSED_DIR, "lines.tsv"))
    ap.add_argument("--out-dir", default=os.path.join("results", "word_ocr"))
    ap.add_argument("--yolo-weights", default=None, help="optional ultralytics YOLO word/line weights")
    ap.add_argument("--no-utrnet", action="store_true")
    ap.add_argument("--no-tesseract", action="store_true")
    ap.add_argument("--llm", action="store_true", help="Gemini context-aware correction (needs API key)")
    ap.add_argument("--tess-lang", default="eng",
                    help="Tesseract lang for hybrid fallback (frozen config uses eng)")
    ap.add_argument("--tessdata", default=os.path.join("third_party", "tessdata"),
                    help="folder with *.traineddata (default: third_party/tessdata)")
    ap.add_argument("--min-conf", type=float, default=0.35)
    ap.add_argument("--gap-frac", type=float, default=0.04,
                    help="minimum whitespace gap as fraction of line height (valleys also cut dense lines)")
    ap.add_argument("--mode", choices=["line_align", "word"], default="line_align",
                    help="line_align=recommended line OCR + word evidence; word=experimental per-crop OCR")
    ap.add_argument("--imgW", type=int, default=800, help="UTRNet width (800 for line_align; try 400 for word)")
    ap.add_argument("--no-deskew", action="store_true")
    ap.add_argument("--utrnet", default=os.path.join("third_party", "UTRNet"))
    ap.add_argument("--weights", default=os.path.join("third_party", "UTRNet", "saved_models",
                                                      "UTRNet-Large", "best_norm_ED.pth"))
    args = ap.parse_args()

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

    if args.image:
        pid = args.page_id or os.path.splitext(os.path.basename(args.image))[0]
        r = run_page(args.image, page_id=pid, pages_dir=args.pages_dir, **common)
        print(json.dumps({"page_id": r["page_id"], "stats": r["stats"], "json": r["_out_json"],
                          "fields": {k: (v or {}).get("text") if v else None
                                     for k, v in (r.get("fields") or {}).items()}},
                         ensure_ascii=False, indent=2))
        return

    page_ids = list(args.page or [])
    if args.split:
        if not os.path.exists(args.lines):
            sys.exit("missing %s (needed for --split)" % args.lines)
        page_ids += page_ids_for_split(args.split, args.lines)
    # unique, stable order
    seen, uniq = set(), []
    for p in page_ids:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    page_ids = uniq
    if args.limit:
        page_ids = page_ids[: args.limit]
    if not page_ids:
        sys.exit("pass --page, --split, or --image")

    results = run_pages(page_ids, images_dir=args.images_dir, pages_dir=args.pages_dir, **common)
    print("DONE %d pages -> %s" % (len(results), os.path.join(args.out_dir, "index.json")), flush=True)
    for r in results:
        print("  %s  words=%d  valid=%d  %.1fs  %s" % (
            r["page_id"], r["stats"]["n_words"], r["stats"]["n_valid"],
            r["stats"]["seconds"], r["_out_json"]), flush=True)


if __name__ == "__main__":
    main()
