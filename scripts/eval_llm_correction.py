#!/usr/bin/env python3
"""
eval_llm_correction.py: paired evaluation of Gemini LLM OCR correction against original c1s predictions.

    python scripts/eval_llm_correction.py \
        --baseline results/ocr/mon_route_c1s.tsv \
        --raw results/ocr/mon_c1s_llm_gemini_raw.tsv \
        --guarded results/ocr/mon_c1s_llm_gemini_guarded.tsv \
        --cache build/llm_cache/mon_c1s_gemini_gemini-flash-lite-latest.jsonl \
        --out results/ocr/mon_c1s_llm_gemini_audit.report.md

Uses eval_ocr.py's exact normalisation, edit distance, content_type, and Acc metrics without modifying eval_ocr.py.
Never sends ground truth to Gemini; reads verified_lines.tsv read-only for scoring.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import eval_ocr as EV  # noqa: E402
import paths as P      # noqa: E402

USABLE_STATUSES = ("gold_ok", "utrnet_ok", "corrected")
FORMAT_REASONS = ("empty_output", "malformed_response", "multiline_output", "commentary_or_markdown")


class PairedAcc:
    """Accumulates standard OCR metrics plus paired fixed-vs-introduced error counts against baseline."""

    def __init__(self):
        self.acc = EV.Acc()
        self.n = 0
        self.text_changed = 0
        self.char_fixed = 0
        self.char_intro = 0
        self.word_fixed = 0
        self.word_intro = 0
        self.char_imp = 0
        self.char_same = 0
        self.char_worse = 0
        self.word_imp = 0
        self.word_same = 0
        self.word_worse = 0

    def add(self, ref: str, base_hyp: str, cand_hyp: str):
        self.acc.add(ref, cand_hyp)
        self.n += 1
        if cand_hyp != base_hyp:
            self.text_changed += 1

        ce_base = EV.edit(ref, base_hyp)
        ce_cand = EV.edit(ref, cand_hyp)
        if ce_cand < ce_base:
            self.char_fixed += ce_base - ce_cand
            self.char_imp += 1
        elif ce_cand > ce_base:
            self.char_intro += ce_cand - ce_base
            self.char_worse += 1
        else:
            self.char_same += 1

        we_base = EV.edit(ref.split(), base_hyp.split())
        we_cand = EV.edit(ref.split(), cand_hyp.split())
        if we_cand < we_base:
            self.word_fixed += we_base - we_cand
            self.word_imp += 1
        elif we_cand > we_base:
            self.word_intro += we_cand - we_base
            self.word_worse += 1
        else:
            self.word_same += 1

    def ocr_row(self):
        return self.acc.row()

    def delta_row(self):
        c_net = self.char_fixed - self.char_intro
        w_net = self.word_fixed - self.word_intro
        c_ratio = "%.2fx" % (self.char_fixed / self.char_intro) if self.char_intro else (
            "inf" if self.char_fixed else "-")
        w_ratio = "%.2fx" % (self.word_fixed / self.word_intro) if self.word_intro else (
            "inf" if self.word_fixed else "-")
        return [
            str(self.n),
            str(self.text_changed),
            str(self.char_fixed),
            str(self.char_intro),
            f"{c_net:+d}",
            c_ratio,
            str(self.word_fixed),
            str(self.word_intro),
            f"{w_net:+d}",
            w_ratio,
            f"{self.word_imp}/{self.word_same}/{self.word_worse}",
            f"{self.char_imp}/{self.char_same}/{self.char_worse}",
        ]


def load_cache_stats(cache_path: str | None, crops_set: set[str]):
    if not cache_path or not os.path.exists(cache_path):
        return None
    latest = {}
    with open(cache_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            c = rec.get("crop")
            if c in crops_set:
                latest[c] = rec
    if not latest:
        return None
    latencies = [float(r["latency_s"]) for r in latest.values() if r.get("latency_s") is not None]
    failed = [r for r in latest.values() if r.get("status") != "ok"]
    return {
        "cached_lines": len(latest),
        "ok_requests": len(latest) - len(failed),
        "failed_requests": len(failed),
        "failed_items": failed,
        "avg_latency_s": (sum(latencies) / len(latencies)) if latencies else 0.0,
        "total_latency_s": sum(latencies),
        "records": latest,
    }


def guardrail_summary(rows: list[dict]) -> dict:
    attempted = skipped = api_failed = accepted = unchanged = rejected = needs_review = 0
    digit_violations = identifier_violations = format_violations = edit_cap_violations = 0
    latin_violations = foreign_script_violations = 0
    reason_counts = Counter()
    rejected_rows = []

    for r in rows:
        st = r.get("guard_status", "")
        rsn_str = r.get("rejected_reason", "")
        reasons = [x for x in rsn_str.split(";") if x]
        if r.get("needs_human_review") == "1":
            needs_review += 1

        if st.startswith("skipped"):
            skipped += 1
            continue
        if st in ("api_failed", "request_failed"):
            api_failed += 1
            attempted += 1
            rejected_rows.append(r)
            continue

        attempted += 1
        if st == "accepted":
            accepted += 1
        elif st == "unchanged":
            unchanged += 1
        elif st == "rejected":
            rejected += 1
            rejected_rows.append(r)

        for rsn in reasons:
            reason_counts[rsn] += 1
        if "digit_mismatch" in reasons:
            digit_violations += 1
        if "identifier_mismatch" in reasons:
            identifier_violations += 1
        if any(fr in reasons for fr in FORMAT_REASONS):
            format_violations += 1
        if "edit_cap_exceeded" in reasons:
            edit_cap_violations += 1
        if "latin_token_mismatch" in reasons:
            latin_violations += 1
        if "foreign_script" in reasons:
            foreign_script_violations += 1

    pct = lambda a, b: (100.0 * a / b) if b else 0.0
    return {
        "total_lines": len(rows),
        "attempted_urdu_lines": attempted,
        "skipped_lines": skipped,
        "api_failures": api_failed,
        "accepted_edits": accepted,
        "unchanged_lines": unchanged,
        "rejected_edits": rejected,
        "needs_human_review": needs_review,
        "digit_violations": digit_violations,
        "digit_violation_rate_pct": round(pct(digit_violations, attempted), 2),
        "identifier_violations": identifier_violations,
        "format_violations": format_violations,
        "format_violation_rate_pct": round(pct(format_violations, attempted), 2),
        "edit_cap_violations": edit_cap_violations,
        "latin_violations": latin_violations,
        "foreign_script_violations": foreign_script_violations,
        "reason_counts": dict(reason_counts),
        "rejected_rows": rejected_rows,
    }


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "\\|") for x in r) + " |")
    return out + [""]


def evaluate(baseline_path, candidate_specs, verified_path, lines_path, cache_path=None, worst_n=15):
    lines_meta = {r["crop"]: r for r in EV.read_tsv(lines_path)}
    ver_rows = {r["crop"]: r for r in EV.read_tsv(verified_path)}
    base_rows = EV.read_tsv(baseline_path)
    base_by_crop = {r["crop"]: r for r in base_rows}

    cands = []
    for label, path in candidate_specs:
        c_rows = EV.read_tsv(path)
        cands.append((label, path, c_rows, {r["crop"]: r for r in c_rows}))

    common_crops = []
    skipped_unusable = 0
    for r in base_rows:
        c = r["crop"]
        if not all(c in cm for _, _, _, cm in cands):
            continue
        vr = ver_rows.get(c)
        if not vr or vr.get("status") not in USABLE_STATUSES:
            skipped_unusable += 1
            continue
        if not EV.normalise(vr.get("verified_text") or ""):
            skipped_unusable += 1
            continue
        common_crops.append(c)

    base_acc = EV.Acc()
    base_by_ct = defaultdict(EV.Acc)
    base_by_type = defaultdict(EV.Acc)

    cand_overall = {label: PairedAcc() for label, _, _, _ in cands}
    cand_by_ct = {label: defaultdict(PairedAcc) for label, _, _, _ in cands}
    cand_by_type = {label: defaultdict(PairedAcc) for label, _, _, _ in cands}
    regressions = {label: [] for label, _, _, _ in cands}

    for c in common_crops:
        ref = EV.normalise(ver_rows[c]["verified_text"])
        base_hyp = EV.normalise(base_by_crop[c].get("pred") or "")
        ct = EV.content_type(ref)
        cap_type = (lines_meta.get(c) or {}).get("type") or base_by_crop[c].get("type") or "unknown"

        base_acc.add(ref, base_hyp)
        base_by_ct[ct].add(ref, base_hyp)
        base_by_type[cap_type].add(ref, base_hyp)

        ce_base = EV.edit(ref, base_hyp)
        we_base = EV.edit(ref.split(), base_hyp.split())

        for label, _, _, cm in cands:
            cand_raw_str = cm[c].get("pred") or ""
            cand_hyp = EV.normalise(cand_raw_str)
            cand_overall[label].add(ref, base_hyp, cand_hyp)
            cand_by_ct[label][ct].add(ref, base_hyp, cand_hyp)
            cand_by_type[label][cap_type].add(ref, base_hyp, cand_hyp)

            ce_cand = EV.edit(ref, cand_hyp)
            we_cand = EV.edit(ref.split(), cand_hyp.split())
            if ce_cand > ce_base or we_cand > we_base:
                regressions[label].append({
                    "crop": c,
                    "content_type": ct,
                    "capture_type": cap_type,
                    "char_added": ce_cand - ce_base,
                    "word_added": we_cand - we_base,
                    "raw_ocr": base_by_crop[c].get("pred") or "",
                    "llm_pred": cand_raw_str,
                    "gold": ver_rows[c]["verified_text"],
                })

    cache_info = load_cache_stats(cache_path, set(common_crops))
    guard_info = {label: guardrail_summary([cm[c] for c in common_crops]) for label, _, _, cm in cands}

    md = [
        "# Gemini LLM OCR Error Correction Evaluation",
        "",
        f"Baseline: `{baseline_path}`  ",
        "Candidates: " + ", ".join(f"`{lbl}` (`{pth}`)" for lbl, pth, _, _ in cands) + "  ",
        f"Reference: `{verified_path}` (human-verified, read-only)  ",
        f"Lines scored: **{len(common_crops)}** (skipped non-usable/empty: {skipped_unusable})  ",
        "Normalisation: `eval_ocr.normalise(full=True)` (identical to `scripts/eval_ocr.py`).",
        "",
        "## 1. Overall OCR Metrics",
        "",
    ]
    ocr_rows = [["baseline_c1s"] + base_acc.row()]
    for label, _, _, _ in cands:
        ocr_rows.append([label] + cand_overall[label].ocr_row())
    md += md_table(["system"] + EV.HEAD, ocr_rows)

    md += [
        "## 2. Errors Fixed vs. Errors Introduced (Paired vs. Baseline `c1s`)",
        "",
        "Line outcomes (`I/=/W`) count lines whose edit distance strictly decreased, stayed equal, or strictly increased.",
        "",
    ]
    delta_head = [
        "system", "lines", "text changed",
        "char fixed", "char intro", "char net", "char F/I",
        "word fixed", "word intro", "word net", "word F/I",
        "lines word (I/=/W)", "lines char (I/=/W)",
    ]
    md += md_table(delta_head, [[label] + cand_overall[label].delta_row() for label, _, _, _ in cands])

    md += ["## 3. Safeguards, Violations & API Latency", ""]
    g_rows = []
    for label, _, _, _ in cands:
        g = guard_info[label]
        g_rows.append([
            label,
            g["attempted_urdu_lines"],
            g["skipped_lines"],
            g["accepted_edits"],
            g["unchanged_lines"],
            g["rejected_edits"],
            g["api_failures"],
            f"{g['digit_violations']} ({g['digit_violation_rate_pct']:.1f}%)",
            g["identifier_violations"],
            f"{g['format_violations']} ({g['format_violation_rate_pct']:.1f}%)",
            g["edit_cap_violations"],
            g["needs_human_review"],
        ])
    md += md_table([
        "system", "attempted", "skipped", "accepted", "unchanged", "rejected",
        "API fail", "digit viol.", "id viol.", "format viol.", "edit-cap", "review flag",
    ], g_rows)

    if cache_info:
        md += [
            f"- **Cache (`{cache_path}`):** {cache_info['cached_lines']} cached lines "
            f"({cache_info['ok_requests']} ok, {cache_info['failed_requests']} failed).",
            f"- **Average API latency:** **{cache_info['avg_latency_s']:.2f} s/line** "
            f"(total **{cache_info['total_latency_s']:.1f} s**).",
            "",
        ]

    md += ["## 4. Breakdown by Content Type", ""]
    ct_ocr, ct_delta = [], []
    for ct in sorted(base_by_ct):
        ct_ocr.append([ct, "baseline_c1s"] + base_by_ct[ct].row())
        for label, _, _, _ in cands:
            ct_ocr.append([ct, label] + cand_by_ct[label][ct].ocr_row())
            ct_delta.append([ct, label] + cand_by_ct[label][ct].delta_row())
    md += ["### 4.1 OCR Metrics by Content Type", ""] + md_table(["content", "system"] + EV.HEAD, ct_ocr)
    md += ["### 4.2 Fixed vs. Introduced by Content Type", ""] + md_table(["content"] + delta_head, ct_delta)

    md += ["## 5. Breakdown by Capture Type", ""]
    tp_ocr, tp_delta = [], []
    for tp in sorted(base_by_type):
        tp_ocr.append([tp, "baseline_c1s"] + base_by_type[tp].row())
        for label, _, _, _ in cands:
            tp_ocr.append([tp, label] + cand_by_type[label][tp].ocr_row())
            tp_delta.append([tp, label] + cand_by_type[label][tp].delta_row())
    md += ["### 5.1 OCR Metrics by Capture Type", ""] + md_table(["capture_type", "system"] + EV.HEAD, tp_ocr)
    md += ["### 5.2 Fixed vs. Introduced by Capture Type", ""] + md_table(["capture_type"] + delta_head, tp_delta)

    md += ["## 6. Worst Newly Introduced Errors", ""]
    for label, _, _, _ in cands:
        regs = sorted(regressions[label], key=lambda x: (-x["word_added"], -x["char_added"], x["crop"]))
        md += [f"### {label} ({len(regs)} worsened lines; showing top {min(worst_n, len(regs))})", ""]
        if not regs:
            md += ["No lines worsened.", ""]
        else:
            r_rows = [[
                x["crop"], x["content_type"], f"+{x['word_added']}", f"+{x['char_added']}",
                x["raw_ocr"], x["llm_pred"], x["gold"],
            ] for x in regs[:worst_n]]
            md += md_table(["crop", "content", "+word", "+char", "raw_ocr (c1s)", "llm_pred", "verified_gold"], r_rows)

    md += ["## 7. Rejected Corrections & API Failures", ""]
    for label, _, _, _ in cands:
        rej = guard_info[label]["rejected_rows"]
        md += [f"### {label} ({len(rej)} rejected / failed lines; showing up to {worst_n})", ""]
        if not rej:
            md += ["No rejected corrections or API failures.", ""]
        else:
            cache_recs = (cache_info or {}).get("records", {})
            j_rows = []
            for r in rej[:worst_n]:
                raw_resp = (cache_recs.get(r["crop"]) or {}).get("raw_response")
                shown = (raw_resp if raw_resp is not None else r.get("pred", "")).replace("\n", " ↵ ")
                j_rows.append([r["crop"], r.get("rejected_reason", ""), r.get("raw_ocr", ""), shown[:160]])
            md += md_table(["crop", "rejected_reason", "raw_ocr (c1s)", "raw_llm_response"], j_rows)

    summary = {
        "lines_scored": len(common_crops),
        "baseline": base_acc.row(),
        "candidates": {
            label: {
                "ocr": cand_overall[label].ocr_row(),
                "delta": cand_overall[label].delta_row(),
                "guardrails": {k: v for k, v in guard_info[label].items() if k != "rejected_rows"},
                "worsened_lines_count": len(regressions[label]),
            } for label, _, _, _ in cands
        },
        "cache": {k: v for k, v in cache_info.items() if k not in ("failed_items", "records")} if cache_info else None,
    }
    return "\n".join(md), summary


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser(description="Evaluate Gemini LLM OCR correction against baseline c1s.")
    ap.add_argument("--baseline", default=os.path.join("results", "ocr", "mon_route_c1s.tsv"))
    ap.add_argument("--raw", default=None, help="Gemini raw prediction TSV")
    ap.add_argument("--guarded", default=None, help="Gemini guarded prediction TSV")
    ap.add_argument("--candidate", action="append", default=[], help="Extra candidate as label=path")
    ap.add_argument("--cache", default=None, help="Optional per-line JSONL cache for latency & failure stats")
    ap.add_argument("--verified", default=os.path.join(P.ANN_DIR, "verified_lines.tsv"))
    ap.add_argument("--lines", default=os.path.join(P.PROCESSED_DIR, "lines.tsv"))
    ap.add_argument("--worst", type=int, default=15)
    ap.add_argument("--out", default=None, help="Output markdown report path")
    ap.add_argument("--json-out", default=None, help="Optional JSON summary path")
    args = ap.parse_args(argv)

    specs = []
    if args.raw:
        specs.append(("gemini_raw", args.raw))
    if args.guarded:
        specs.append(("gemini_guarded", args.guarded))
    for item in args.candidate:
        if "=" not in item:
            raise SystemExit(f"--candidate must be label=path, got: {item}")
        lbl, pth = item.split("=", 1)
        specs.append((lbl, pth))
    if not specs:
        raise SystemExit("Provide at least one candidate via --raw, --guarded, or --candidate label=path.")

    md, summary = evaluate(args.baseline, specs, args.verified, args.lines, args.cache, worst_n=args.worst)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"Wrote audit report: {args.out}")
    else:
        print(md)

    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)), exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        print(f"Wrote JSON summary: {args.json_out}")


if __name__ == "__main__":
    main()
