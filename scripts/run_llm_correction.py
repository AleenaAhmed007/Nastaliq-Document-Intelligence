#!/usr/bin/env python3
"""
run_llm_correction.py: CLI for Gemini API-based Urdu Nastaliq OCR error correction.

    python scripts/run_llm_correction.py --check-key
    python scripts/run_llm_correction.py --test-api
    python scripts/run_llm_correction.py --dry-run
    python scripts/run_llm_correction.py --limit 5 --out-raw build/llm_cache/smoke_raw.tsv --out-guarded build/llm_cache/smoke_guarded.tsv --config-out build/llm_cache/smoke.config.json
    python scripts/run_llm_correction.py --llm-model gemini-flash-lite-latest

Defaults target the 257 held-out monitoring lines (`results/ocr/mon_route_c1s.tsv`) only.
Never modifies original OCR predictions or ground truth. Never sends ground truth to Gemini.
"""
from __future__ import annotations

import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from llm_correction.batch import (  # noqa: E402
    DEFAULT_CONFIG_OUT,
    DEFAULT_INPUT,
    DEFAULT_OUT_GUARDED,
    DEFAULT_OUT_RAW,
    run_batch,
)
from llm_correction.gemini_client import DEFAULT_MODEL, GeminiClient, detect_api_keys  # noqa: E402


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Gemini API-based OCR error correction for Urdu Nastaliq text.")
    ap.add_argument("--input", default=DEFAULT_INPUT, help="Input OCR TSV (default: results/ocr/mon_route_c1s.tsv)")
    ap.add_argument("--llm-model", default=DEFAULT_MODEL, help=f"Gemini model name (default: {DEFAULT_MODEL})")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--top-p", type=float, default=1.0)
    ap.add_argument("--context-window", type=int, default=2, help="Read-only neighbor lines before/after target (default: 2)")
    ap.add_argument("--edit-cap", type=float, default=0.35, help="Max normalised char edit ratio allowed (default: 0.35)")
    ap.add_argument("--timeout", type=float, default=45.0, help="Per-request API timeout in seconds")
    ap.add_argument("--retries", type=int, default=3, help="Max retries on transient / 429 rate-limit errors")
    ap.add_argument("--min-delay-s", type=float, default=0.0, help="Optional delay between API calls (seconds)")
    ap.add_argument("--out-raw", default=DEFAULT_OUT_RAW)
    ap.add_argument("--out-guarded", default=DEFAULT_OUT_GUARDED)
    ap.add_argument("--config-out", default=DEFAULT_CONFIG_OUT)
    ap.add_argument("--cache", default=None, help="Resumable per-line JSONL cache path (default: build/llm_cache/...)")
    ap.add_argument("--no-cache", action="store_true", help="Ignore cached responses when calling Gemini")
    ap.add_argument("--limit", type=int, default=None, help="Correct at most N eligible Urdu lines (smoke testing)")
    ap.add_argument("--crops", default=None, help="Comma-separated crop paths to test on specific lines only")
    ap.add_argument("--check-key", action="store_true", help="Verify API key presence without printing any secret")
    ap.add_argument("--test-api", action="store_true", help="Send a minimal health-check request to Gemini API")
    ap.add_argument("--dry-run", action="store_true", help="Validate inputs, split guard, and eligibility only")
    ap.add_argument("--allow-test-splits", action="store_true", help="Unlock non-monitor splits (frozen run only)")
    return ap.parse_args(argv)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    args = parse_args(argv)

    if args.check_key:
        info = detect_api_keys()
        print(f"API key detected: {info['found']} (source={info['source']}, count={info['count']})")
        if not info["found"]:
            print("Set GEMINI_API_KEY in your environment or add your key to a git-ignored .gemini_keys file.")
            sys.exit(1)
        return

    if args.test_api:
        info = detect_api_keys()
        if not info["found"]:
            print("API key NOT found. Set GEMINI_API_KEY or create a git-ignored .gemini_keys file first.")
            sys.exit(1)
        client = GeminiClient(model=args.llm_model, timeout_s=args.timeout, max_retries=args.retries)
        resp = client.test_connection()
        if not resp.ok:
            print(f"Gemini API check FAILED (model={args.llm_model}, latency={resp.latency_s:.2f}s): {resp.error}")
            sys.exit(2)
        print(f"Gemini API check OK (model={args.llm_model}, source={info['source']}, "
              f"latency={resp.latency_s:.2f}s, reply={resp.text!r})")
        return

    selected_crops = None
    if args.crops:
        selected_crops = {c.strip() for c in args.crops.split(",") if c.strip()}

    run_batch(
        input_path=args.input,
        out_raw=args.out_raw,
        out_guarded=args.out_guarded,
        config_out=args.config_out,
        cache_path=args.cache,
        model=args.llm_model,
        temperature=args.temperature,
        top_p=args.top_p,
        context_window=args.context_window,
        edit_cap=args.edit_cap,
        timeout_s=args.timeout,
        max_retries=args.retries,
        min_delay_s=args.min_delay_s,
        limit=args.limit,
        selected_crops=selected_crops,
        no_cache=args.no_cache,
        dry_run=args.dry_run,
        allow_test_splits=args.allow_test_splits,
    )


if __name__ == "__main__":
    main()
