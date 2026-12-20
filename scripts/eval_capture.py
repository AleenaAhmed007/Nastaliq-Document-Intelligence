#!/usr/bin/env python3
"""Compare frozen OCR scores on clean digital pages, scans, photos and low-resolution pages.

    python scripts/eval_capture.py

Uses the already frozen recommended-pipeline predictions. Does not retune anything.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from eval_ocr import Acc, normalise, read_tsv  # noqa: E402

PRED = {
    "test": ROOT / "results" / "ocr" / "final_ft_c1s_test.tsv",
    "test_unseen": ROOT / "results" / "ocr" / "final_ft_c1s_test_unseen.tsv",
}
VERIFIED = ROOT / "data" / "annotations" / "verified_lines.tsv"
MANIFEST = ROOT / "data" / "interim" / "manifest.csv"
USABLE = {"gold_ok", "utrnet_ok", "corrected"}


def load_verified():
    refs = {}
    for row in read_tsv(VERIFIED):
        if row.get("status") in USABLE and (row.get("verified_text") or "").strip():
            refs[row["crop"]] = row["verified_text"]
    return refs


def load_manifest():
    with MANIFEST.open(encoding="utf-8-sig", newline="") as handle:
        return {row["page_id"]: row for row in csv.DictReader(handle)}


def group_name(meta: dict) -> list[str]:
    capture = meta.get("type") or "unknown"
    low = "low_res" if meta.get("low_res") == "1" else "standard_res"
    names = [capture, low, f"{capture}/{low}"]
    if capture == "digital":
        names.append("clean_digital")
    elif capture == "scan" and low == "standard_res":
        names.append("clean_scan")
    elif capture == "photo":
        names.append("phone_photo")
    return names


def main():
    refs = load_verified()
    manifest = load_manifest()
    groups = defaultdict(Acc)
    overall = Acc()
    scored = 0
    for split, path in PRED.items():
        for row in read_tsv(path):
            crop = row["crop"]
            if crop not in refs:
                continue
            ref = normalise(refs[crop])
            hyp = normalise(row.get("pred") or "")
            if not ref:
                continue
            overall.add(ref, hyp)
            scored += 1
            meta = manifest.get(row.get("page_id") or "", {})
            for name in group_name(meta):
                groups[name].add(ref, hyp)

    def row(acc: Acc) -> dict:
        cer = acc.ce / acc.cn if acc.cn else 0.0
        wer = acc.we / acc.wn if acc.wn else 0.0
        exact = acc.exact / acc.n if acc.n else 0.0
        return {"lines": acc.n, "cer": cer, "wer": wer, "exact": exact}

    payload = {
        "system": "final_ft_c1s (fine-tuned UTRNet + Tesseract routing + serial-dash)",
        "reference": "human-verified line text",
        "splits": ["test", "test_unseen"],
        "overall": row(overall),
        "groups": {name: row(acc) for name, acc in sorted(groups.items())},
        "notes": [
            "clean_digital = FBR test_unseen pages",
            "clean_scan = AJK test scans that are not tagged low_res",
            "phone_photo = AJK test pages tagged photo",
            "low_res uses the triage flag already stored in the manifest",
        ],
    }
    out_dir = ROOT / "results" / "ocr"
    (out_dir / "capture_compare.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Capture-type comparison",
        "",
        f"System: {payload['system']}",
        f"Reference: {payload['reference']}",
        f"Lines: {scored}",
        "",
        "| group | lines | CER % | WER % | exact % |",
        "|---|---:|---:|---:|---:|",
    ]
    order = ["clean_digital", "clean_scan", "scan", "phone_photo", "photo", "low_res", "standard_res"]
    for name in order:
        if name not in payload["groups"]:
            continue
        item = payload["groups"][name]
        lines.append(
            f"| {name} | {item['lines']} | {100*item['cer']:.1f} | {100*item['wer']:.1f} | {100*item['exact']:.1f} |"
        )
    (out_dir / "capture_compare.report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
