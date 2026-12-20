#!/usr/bin/env python3
"""Score field extraction against the processed page records.

    python scripts/eval_fields.py --split val --run --out results/fields/val
    python scripts/eval_fields.py --split val --pred-dir results/fields/val/pages

Gold text comes from data/processed/pages/*.json. Those records mix human and
Gemini annotations, so this is a development score, not a frozen held-out result.
The test splits are not used unless --split is set explicitly after freeze.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from eval_ocr import edit, normalise  # noqa: E402
from pipeline.engine import analyze_page  # noqa: E402

FIELDS = ("department", "reference_no", "date", "subject")
PAGE_MANIFEST = ROOT / "data" / "interim" / "manifest.csv"
PROCESSED = ROOT / "data" / "processed" / "pages"
IMAGES = ROOT / "data" / "interim" / "images"


def digits(text: str) -> str:
    return "".join(ch for ch in normalise(text or "") if ch.isdigit())


def gold_box(field: dict | None):
    if not field or not field.get("bbox"):
        return None
    x, y, w, h = field["bbox"]
    return [x, y, x + w, y + h]


def iou(a, b) -> float:
    if not a or not b:
        return 0.0
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    area_a = max(0, a[2] - a[0]) * max(0, a[3] - a[1])
    area_b = max(0, b[2] - b[0]) * max(0, b[3] - b[1])
    denom = area_a + area_b - inter
    return inter / denom if denom else 0.0


def matches(pred: str, gold: str, field: str, relaxed: bool) -> bool:
    p, g = normalise(pred or ""), normalise(gold or "")
    if not g:
        return not p
    if p == g:
        return True
    if not relaxed or not p:
        return False
    if field in {"date", "reference_no"} and digits(p) and sorted(digits(p)) == sorted(digits(g)):
        return True
    cer = edit(g, p) / max(len(g), 1)
    return cer <= 0.25


def f1(tp, fp, fn) -> dict:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    score = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": score}


def split_pages(split: str) -> list[str]:
    with PAGE_MANIFEST.open(encoding="utf-8-sig", newline="") as handle:
        return [row["page_id"] for row in csv.DictReader(handle) if row["split"] == split]


def load_gold(page_id: str) -> dict:
    return json.loads((PROCESSED / f"{page_id}.json").read_text(encoding="utf-8"))


def run_page(page_id: str, out_dir: Path) -> dict:
    target = out_dir / "pages" / page_id
    result_path = target / "result.json"
    if result_path.is_file():
        return json.loads(result_path.read_text(encoding="utf-8"))
    return analyze_page(IMAGES / f"{page_id}.png", target, use_llm=False)


def score_page(page_id: str, pred: dict, gold: dict) -> dict:
    rows = {}
    for field in FIELDS:
        g = (gold.get("fields") or {}).get(field) or {}
        p = (pred.get("fields") or {}).get(field) or {}
        gold_text = (g.get("text") or "").strip()
        pred_text = (p.get("text") or "").strip()
        rows[field] = {
            "gold": gold_text,
            "pred": pred_text,
            "gold_present": bool(gold_text),
            "pred_present": bool(pred_text),
            "exact": matches(pred_text, gold_text, field, relaxed=False) if gold_text or pred_text else True,
            "relaxed": matches(pred_text, gold_text, field, relaxed=True) if gold_text or pred_text else True,
            "iou": iou(p.get("bbox_xyxy"), gold_box(g)),
            "bbox": p.get("bbox_xyxy"),
        }
    return {"page_id": page_id, "fields": rows}


def summarise(scored: list[dict], key: str) -> dict:
    out = {}
    totals = {"tp": 0, "fp": 0, "fn": 0}
    for field in FIELDS:
        tp = fp = fn = 0
        linked_tp = 0
        present = 0
        for page in scored:
            row = page["fields"][field]
            if row["gold_present"]:
                present += 1
            hit = row[key] and row["gold_present"] and row["pred_present"]
            if hit:
                tp += 1
                if row["iou"] >= 0.5:
                    linked_tp += 1
            elif row["pred_present"] and not hit:
                fp += 1
            elif row["gold_present"] and not row["pred_present"]:
                fn += 1
            elif row["gold_present"] and row["pred_present"] and not hit:
                fn += 1
        metrics = f1(tp, fp, fn)
        metrics["gold_present"] = present
        metrics["linked_tp"] = linked_tp
        metrics["linked_recall"] = linked_tp / present if present else 0.0
        out[field] = metrics
        totals["tp"] += tp
        totals["fp"] += fp
        totals["fn"] += fn
    out["micro"] = f1(totals["tp"], totals["fp"], totals["fn"])
    return out


def write_report(path: Path, split: str, scored: list[dict], exact: dict, relaxed: dict) -> None:
    lines = [
        f"# Field extraction — {split}",
        "",
        "Development score against `data/processed/pages/*.json`.",
        "Those field strings mix human and Gemini annotations.",
        "If the local YOLO or fine-tuned UTRNet weights are missing, the run uses fallback layout and pretrained UTRNet.",
        "Exact match uses the same Urdu normalisation as `eval_ocr.py`.",
        "Relaxed match also accepts date/reference values with the same digits, or CER ≤ 25%.",
        "Linked recall is the share of gold fields whose predicted box has IoU ≥ 0.5 and a relaxed text match.",
        "",
        f"Pages: {len(scored)}",
        "",
        "## Exact match",
        "",
        "| field | gold | P | R | F1 | linked recall |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for field in FIELDS + ("micro",):
        row = exact[field]
        gold = row.get("gold_present", "")
        linked = row.get("linked_recall")
        lines.append(
            f"| {field} | {gold} | {row['precision']:.3f} | {row['recall']:.3f} | {row['f1']:.3f} | "
            f"{'' if linked is None else f'{linked:.3f}'} |"
        )
    lines += ["", "## Relaxed match", "",
              "| field | gold | P | R | F1 | linked recall |",
              "|---|---:|---:|---:|---:|---:|"]
    for field in FIELDS + ("micro",):
        row = relaxed[field]
        gold = row.get("gold_present", "")
        linked = row.get("linked_recall")
        lines.append(
            f"| {field} | {gold} | {row['precision']:.3f} | {row['recall']:.3f} | {row['f1']:.3f} | "
            f"{'' if linked is None else f'{linked:.3f}'} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="val")
    parser.add_argument("--run", action="store_true", help="Run the attached pipeline on each page")
    parser.add_argument("--pred-dir", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=Path("results/fields/val"))
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    if args.split in {"test", "test_unseen", "test_unseen_web"} and args.run:
        print("Refusing to invent a new held-out field run from this helper; score frozen predictions instead.",
              file=sys.stderr)
        raise SystemExit(2)
    pages = split_pages(args.split)
    if args.limit:
        pages = pages[: args.limit]
    args.out.mkdir(parents=True, exist_ok=True)
    scored = []
    for i, page_id in enumerate(pages, 1):
        if args.run:
            pred = run_page(page_id, args.out)
        else:
            pred_dir = args.pred_dir or (args.out / "pages")
            pred = json.loads((pred_dir / page_id / "result.json").read_text(encoding="utf-8"))
        scored.append(score_page(page_id, pred, load_gold(page_id)))
        print(f"{i}/{len(pages)} {page_id}", flush=True)
    exact = summarise(scored, "exact")
    relaxed = summarise(scored, "relaxed")
    payload = {"split": args.split, "pages": len(scored), "exact": exact, "relaxed": relaxed, "pages_scored": scored}
    (args.out / "metrics.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_report(args.out / "report.md", args.split, scored, exact, relaxed)
    print(json.dumps({"exact_micro_f1": exact["micro"]["f1"], "relaxed_micro_f1": relaxed["micro"]["f1"]}, indent=2))


if __name__ == "__main__":
    main()
