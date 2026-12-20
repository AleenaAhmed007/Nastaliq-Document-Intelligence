#!/usr/bin/env python3
"""Run the attached layout → OCR → optional LLM → field pipeline on one page.

    python scripts/run_pipeline.py data/interim/images/AJK_0150_p01.png
    python scripts/run_pipeline.py page.jpg --llm --out results/app/demo
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline.engine import analyze_page  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    parser.add_argument("--out", default=None)
    parser.add_argument("--llm", action="store_true")
    args = parser.parse_args()
    result = analyze_page(args.image, args.out, use_llm=args.llm)
    json.dump({
        "page_id": result["page_id"],
        "layout_mode": result["layout_mode"],
        "fields": {k: v.get("text") for k, v in result["fields"].items()},
        "lines": len(result["lines"]),
        "elapsed_s": result["elapsed_s"],
    }, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
