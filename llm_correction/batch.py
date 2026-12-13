"""
Resumable batch runner for Gemini OCR error correction on prediction TSVs.

Strict Phase 13 protections:
  * Defaults to the 257 held-out monitor lines (`results/ocr/mon_route_c1s.tsv`).
  * Never modifies original OCR TSVs or reads/sends ground truth to Gemini.
  * Refuses locked splits (`test`, `test_unseen`, `test_unseen_web`) unless explicitly unlocked.
  * Preserves exact 1-to-1 line ordering, raw vs. guarded predictions, and git-ignored resumable JSONL cache.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import eval_ocr as EV  # noqa: E402

from .corrector import GeminiOCRCorrector
from .gemini_client import DEFAULT_MODEL, GeminiClient, detect_api_keys
from .prompts import build_page_contexts, prompt_hash
from .validator import is_urdu_eligible, sanitize_tsv_field

DEFAULT_INPUT = os.path.join("results", "ocr", "mon_route_c1s.tsv")
DEFAULT_OUT_RAW = os.path.join("results", "ocr", "mon_c1s_llm_gemini_raw.tsv")
DEFAULT_OUT_GUARDED = os.path.join("results", "ocr", "mon_c1s_llm_gemini_guarded.tsv")
DEFAULT_CONFIG_OUT = os.path.join("results", "ocr", "mon_c1s_llm_gemini.config.json")
LOCKED_SPLITS = ("test", "test_unseen", "test_unseen_web")

AUDIT_COLS = [
    "crop", "page_id", "split", "type", "pred",
    "raw_ocr", "changed", "guard_status", "rejected_reason", "needs_human_review",
]


def default_cache_path(model: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", model)
    return os.path.join("build", "llm_cache", f"mon_c1s_gemini_{slug}.jsonl")


def load_cache(cache_path: str) -> dict[str, dict]:
    cache: dict[str, dict] = {}
    if not cache_path or not os.path.exists(cache_path):
        return cache
    with open(cache_path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                if "crop" in rec:
                    cache[rec["crop"]] = rec
            except json.JSONDecodeError:
                print(f"warning: skipping malformed cache line {line_no} in {cache_path}", file=sys.stderr)
    return cache


def append_cache(cache_path: str, record: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(cache_path)), exist_ok=True)
    with open(cache_path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
        f.flush()


def write_audit_tsv(path: str, rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(AUDIT_COLS) + "\n")
        for r in rows:
            f.write("\t".join(sanitize_tsv_field(str(r.get(c, ""))) for c in AUDIT_COLS) + "\n")


def run_batch(
    input_path: str = DEFAULT_INPUT,
    out_raw: str = DEFAULT_OUT_RAW,
    out_guarded: str = DEFAULT_OUT_GUARDED,
    config_out: str = DEFAULT_CONFIG_OUT,
    cache_path: str | None = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.0,
    top_p: float = 1.0,
    context_window: int = 2,
    edit_cap: float = 0.35,
    timeout_s: float = 45.0,
    max_retries: int = 3,
    min_delay_s: float = 0.0,
    limit: int | None = None,
    selected_crops: set[str] | None = None,
    no_cache: bool = False,
    dry_run: bool = False,
    allow_test_splits: bool = False,
    max_consecutive_failures: int = 10,
    client: GeminiClient | None = None,
) -> dict:
    if not os.path.exists(input_path):
        raise SystemExit(
            f"Input file not found: {input_path}\n"
            f"Report this missing file before regenerating predictions."
        )

    rows = EV.read_tsv(input_path)
    if not rows:
        raise SystemExit(f"Input TSV is empty: {input_path}")

    splits = sorted({r.get("split", "") for r in rows})
    if not allow_test_splits:
        if any(s in LOCKED_SPLITS for s in splits):
            raise SystemExit(
                f"Refusing to run on locked split(s): {splits}. "
                f"Development must use ONLY the 257 held-out monitor lines (results/ocr/mon_route_c1s.tsv)."
            )
        if len(rows) > 257:
            raise SystemExit(
                f"Refusing to run on {len(rows)} rows (> 257 monitor lines) during development. "
                f"Use ONLY results/ocr/mon_route_c1s.tsv."
            )

    contexts = build_page_contexts(rows, window=context_window, text_key="pred")
    eligible_total = sum(1 for r in rows if is_urdu_eligible(r.get("pred") or ""))
    skipped_total = len(rows) - eligible_total
    pages = sorted({r.get("page_id", "") for r in rows})
    cache_file = cache_path or default_cache_path(model)

    print(f"Input:    {input_path} ({len(rows)} lines across {len(pages)} pages; splits={splits})")
    print(f"Eligible: {eligible_total} Urdu lines | Skipped (empty / no Urdu): {skipped_total}")
    print(f"Model:    {model} (temp={temperature}, top_p={top_p}, window=±{context_window}, edit_cap={edit_cap})")

    if dry_run:
        key_info = detect_api_keys()
        print(f"API Key:  found={key_info['found']} (source={key_info['source']}, count={key_info['count']})")
        print("DRY RUN complete — no API requests sent, no files written.")
        return {"dry_run": True, "input_rows": len(rows), "eligible_rows": eligible_total, "api_key": key_info}

    corrector = GeminiOCRCorrector(
        client=client,
        model=model,
        edit_cap=edit_cap,
        context_window=context_window,
        temperature=temperature,
        timeout_s=timeout_s,
        max_retries=max_retries,
        min_delay_s=min_delay_s,
    )

    p_hash = prompt_hash()
    cache = {} if no_cache else load_cache(cache_file)
    reusable = {
        crop: rec for crop, rec in cache.items()
        if rec.get("model") == model
        and rec.get("prompt_hash") == p_hash
        and rec.get("temperature") == temperature
        and rec.get("status") == "ok"
    }
    if reusable:
        print(f"Cache:    {len(reusable)} reusable line results loaded from {cache_file}")

    raw_out_rows: list[dict] = []
    guarded_out_rows: list[dict] = []
    stats: dict[str, int] = defaultdict(int)
    latencies: list[float] = []
    attempted_calls = 0
    consecutive_api_failures = 0
    quota_aborted = False

    for idx, r in enumerate(rows):
        crop = r["crop"]
        raw_ocr = r.get("pred") or ""
        meta = {
            "crop": crop,
            "page_id": r.get("page_id", ""),
            "split": r.get("split", ""),
            "type": r.get("type", ""),
            "raw_ocr": raw_ocr,
        }

        if not raw_ocr.strip():
            stats["skipped_empty"] += 1
            row = dict(meta, pred=raw_ocr, changed="0", guard_status="skipped_empty",
                       rejected_reason="", needs_human_review="0")
            raw_out_rows.append(row)
            guarded_out_rows.append(row)
            continue

        if not is_urdu_eligible(raw_ocr):
            stats["skipped_no_urdu"] += 1
            row = dict(meta, pred=raw_ocr, changed="0", guard_status="skipped_no_urdu",
                       rejected_reason="", needs_human_review="0")
            raw_out_rows.append(row)
            guarded_out_rows.append(row)
            continue

        if selected_crops is not None and crop not in selected_crops:
            stats["skipped_filter"] += 1
            row = dict(meta, pred=raw_ocr, changed="0", guard_status="skipped_filter",
                       rejected_reason="", needs_human_review="0")
            raw_out_rows.append(row)
            guarded_out_rows.append(row)
            continue

        if limit is not None and attempted_calls >= limit:
            stats["skipped_limit"] += 1
            row = dict(meta, pred=raw_ocr, changed="0", guard_status="skipped_limit",
                       rejected_reason="", needs_human_review="0")
            raw_out_rows.append(row)
            guarded_out_rows.append(row)
            continue

        if quota_aborted:
            stats["status_api_failed"] += 1
            row = dict(meta, pred=raw_ocr, changed="0", guard_status="api_failed",
                       rejected_reason="api_failed:aborted_after_consecutive_failures", needs_human_review="1")
            raw_out_rows.append(row)
            guarded_out_rows.append(row)
            continue

        attempted_calls += 1
        prev_l, next_l = contexts[idx]
        cached_rec = reusable.get(crop)
        res = corrector.correct_line(raw_ocr, prev_lines=prev_l, next_lines=next_l, cached_response=cached_rec)

        if res.api_ok:
            consecutive_api_failures = 0
        else:
            consecutive_api_failures += 1
            if max_consecutive_failures > 0 and consecutive_api_failures >= max_consecutive_failures:
                quota_aborted = True
                print(
                    f"  [STOP] {consecutive_api_failures} consecutive API failures (likely daily quota exhausted). "
                    f"Preserving completed lines in cache and falling back remaining lines to original OCR.",
                    flush=True,
                )

        if cached_rec is not None:
            stats["cache_hit"] += 1
        else:
            append_cache(cache_file, {
                "crop": crop,
                "page_id": meta["page_id"],
                "model": model,
                "prompt_hash": p_hash,
                "temperature": temperature,
                "top_p": top_p,
                "raw_ocr": raw_ocr,
                "prev_lines": prev_l,
                "next_lines": next_l,
                "status": "ok" if res.api_ok else "error",
                "error": res.api_error,
                "raw_response": res.raw_response,
                "finish_reason": res.finish_reason,
                "prompt_tokens": res.prompt_tokens,
                "output_tokens": res.output_tokens,
                "latency_s": round(res.latency_s, 4),
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            })

        latencies.append(res.latency_s)
        stats["status_" + res.guard_status] += 1
        if res.rejected_reason and not res.rejected_reason.startswith("api_failed:"):
            for rsn in res.rejected_reason.split(";"):
                if rsn:
                    stats["reason_" + rsn] += 1

        raw_out_rows.append(dict(
            meta,
            pred=res.raw_pred,
            changed="1" if res.changed_raw else "0",
            guard_status=res.guard_status,
            rejected_reason=res.rejected_reason,
            needs_human_review="1" if res.needs_human_review else "0",
        ))
        guarded_out_rows.append(dict(
            meta,
            pred=res.guarded_pred,
            changed="1" if res.changed_guarded else "0",
            guard_status=res.guard_status,
            rejected_reason=res.rejected_reason,
            needs_human_review="1" if res.needs_human_review else "0",
        ))

        if attempted_calls % 10 == 0 or (limit is None and selected_crops is None and attempted_calls == eligible_total):
            avg_lat = sum(latencies) / max(1, len(latencies))
            print(
                f"  [{attempted_calls}/{limit or eligible_total}] avg_latency={avg_lat:.2f}s "
                f"accepted={stats['status_accepted']} unchanged={stats['status_unchanged']} "
                f"rejected={stats['status_rejected']} api_failed={stats['status_api_failed']}",
                flush=True,
            )

    assert len(raw_out_rows) == len(rows) and len(guarded_out_rows) == len(rows)
    assert all(a["crop"] == b["crop"] == c["crop"] for a, b, c in zip(rows, raw_out_rows, guarded_out_rows))

    write_audit_tsv(out_raw, raw_out_rows)
    write_audit_tsv(out_guarded, guarded_out_rows)

    cfg = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "input": input_path,
        "input_rows": len(rows),
        "eligible_urdu_rows": eligible_total,
        "attempted_rows": attempted_calls,
        "provider": "google-genai",
        "model": model,
        "api_key_source": getattr(corrector.client, "key_source", "custom_client"),
        "decoding": {
            "temperature": temperature,
            "top_p": top_p,
        },
        "context_window": context_window,
        "guardrails": {
            "digit_sequence_preservation": True,
            "protected_identifier_preservation": True,
            "latin_token_preservation": True,
            "foreign_script_rejection": True,
            "single_line_only": True,
            "reject_empty_or_malformed": True,
            "reject_commentary_or_markdown": True,
            "edit_distance_cap": edit_cap,
            "fallback_to_raw_ocr_on_failure": True,
        },
        "prompt_sha256": p_hash,
        "cache_path": cache_file,
        "outputs": {
            "raw_tsv": out_raw,
            "guarded_tsv": out_guarded,
        },
        "summary": {
            "stats": dict(sorted(stats.items())),
            "avg_latency_s": round(sum(latencies) / max(1, len(latencies)), 4) if latencies else 0.0,
            "total_latency_s": round(sum(latencies), 2),
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(config_out)), exist_ok=True)
    with open(config_out, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)

    print(f"\nWrote raw:     {out_raw}")
    print(f"Wrote guarded: {out_guarded}")
    print(f"Wrote config:  {config_out}")
    print(f"Cache file:    {cache_file}")
    return cfg
