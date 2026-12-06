#!/usr/bin/env python3
"""
Priority #4: Field F1 + layout mAP@0.5 on the same verified val pages.

Field F1
  Gold: page JSON `fields` (department / reference_no / date / subject).
  Pred: OCR-filled fields only (never gold text). Prefers line OCR overlapping
  the annotated field *box*; date/ref cleaned with regex.
  Reports exact-match and soft-match micro P/R/F1.

Layout mAP@0.5
  Gold: annotated `text_line` boxes.
  Pred: OpenCV horizontal-projection line boxes (no GT boxes — otherwise mAP≈1).
  Single-class COCO-style AP at IoU 0.5.

    python scripts/eval_fields_layout.py
    python scripts/eval_fields_layout.py --pred-dir results/word_ocr/verified_val_batch --refresh-fields
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict

import paths as P

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from eval_ocr import edit, normalise  # noqa: E402
from word_pipeline.detect_words import detect_lines_projection  # noqa: E402
from word_pipeline.field_extract import extract_fields  # noqa: E402
from word_pipeline.preprocess import load_bgr, preprocess  # noqa: E402

FIELD_NAMES = ("department", "reference_no", "date", "subject")
DIGITS = re.compile(r"\d+")
NON_ALNUM = re.compile(r"[^\w\u0600-\u06FF]+", re.UNICODE)


def iou_xywh(a, b) -> float:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    ax1, ay1, bx1, by1 = ax + aw, ay + ah, bx + bw, by + bh
    ix0, iy0 = max(ax, bx), max(ay, by)
    ix1, iy1 = min(ax1, bx1), min(ay1, by1)
    iw, ih = max(0.0, ix1 - ix0), max(0.0, iy1 - iy0)
    inter = iw * ih
    if inter <= 0:
        return 0.0
    union = aw * ah + bw * bh - inter
    return inter / union if union > 0 else 0.0


def gold_field_text(page: dict, name: str) -> str:
    f = (page.get("fields") or {}).get(name)
    if isinstance(f, dict):
        return normalise(f.get("text") or "")
    return ""


def pred_field_text(fields: dict, name: str) -> str:
    f = (fields or {}).get(name)
    if isinstance(f, dict):
        return normalise(f.get("text") or "")
    return normalise(f or "") if f else ""


def digit_sig(s: str) -> str:
    return "".join(DIGITS.findall(normalise(s or "")))


def soft_match(name: str, gold: str, pred: str) -> bool:
    if not gold or not pred:
        return False
    g, p = normalise(gold), normalise(pred)
    if g == p:
        return True
    if name in ("date", "reference_no"):
        gd, pd = digit_sig(g), digit_sig(p)
        if gd and pd and (gd == pd or gd in pd or pd in gd):
            return True
        # tolerate 1 digit edit on short numeric fields
        if gd and pd and max(len(gd), len(pd)) <= 12 and edit(gd, pd) <= 1:
            return True
        return False
    # department / subject: CER ≤ 25% or substantial containment
    # Strip trailing punctuation (! : . ) that OCR often swaps
    g_core = g.strip("!:.۔)(")
    p_core = p.strip("!:.۔)(")
    if g_core and g_core == p_core:
        return True
    cer = edit(list(g_core or g), list(p_core or p)) / max(len(g_core or g), 1)
    if cer <= 0.25:
        return True
    g2, p2 = NON_ALNUM.sub("", g), NON_ALNUM.sub("", p)
    if len(g2) >= 6 and (g2 in p2 or p2 in g2):
        return True
    # space-insensitive
    gs, ps = g.replace(" ", ""), p.replace(" ", "")
    if gs == ps:
        return True
    cer_ns = edit(list(gs), list(ps)) / max(len(gs), 1)
    return cer_ns <= 0.20


def exact_match(gold: str, pred: str) -> bool:
    return bool(gold) and normalise(gold) == normalise(pred)


def prf(tp: int, pred_n: int, gold_n: int) -> dict:
    p = tp / pred_n if pred_n else 0.0
    r = tp / gold_n if gold_n else 0.0
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return {
        "precision": round(100.0 * p, 1),
        "recall": round(100.0 * r, 1),
        "f1": round(100.0 * f1, 1),
        "tp": tp,
        "pred_n": pred_n,
        "gold_n": gold_n,
    }


def average_precision_at_iou(preds: list, golds: list, iou_thr: float = 0.5) -> float:
    """
    Single-class AP: preds = [(score, bbox), ...] sorted by score desc;
    golds = [bbox, ...]. Greedy matching at IoU >= thr.
    """
    if not golds:
        return 1.0 if not preds else 0.0
    if not preds:
        return 0.0
    preds = sorted(preds, key=lambda x: -x[0])
    matched = [False] * len(golds)
    tps, fps = [], []
    for score, pb in preds:
        best_i, best_iou = -1, 0.0
        for i, gb in enumerate(golds):
            if matched[i]:
                continue
            v = iou_xywh(pb, gb)
            if v > best_iou:
                best_iou, best_i = v, i
        if best_iou >= iou_thr and best_i >= 0:
            matched[best_i] = True
            tps.append(1)
            fps.append(0)
        else:
            tps.append(0)
            fps.append(1)
    # cumulative precision-recall, then AP = sum (Δrecall * prec)
    cum_tp = cum_fp = 0
    recalls, precisions = [], []
    n_gt = len(golds)
    for t, f in zip(tps, fps):
        cum_tp += t
        cum_fp += f
        recalls.append(cum_tp / n_gt)
        precisions.append(cum_tp / max(cum_tp + cum_fp, 1))
    # 11-point style interpolation
    ap = 0.0
    for t in [i / 10.0 for i in range(11)]:
        ps = [pr for rc, pr in zip(recalls, precisions) if rc >= t]
        ap += max(ps) if ps else 0.0
    return ap / 11.0


def refresh_fields(page: dict, result: dict) -> dict:
    """Recompute OCR-only fields from existing line/word evidence + gold boxes."""
    words = []
    for ln in result.get("lines") or []:
        for w in ln.get("words") or []:
            words.append(w)
    if not words:
        words = result.get("words") or []
    lines = result.get("lines") or []
    return extract_fields(page, words, lines)


def score_fields(page: dict, pred_fields: dict) -> dict:
    per = {}
    exact_tp = soft_tp = gold_n = pred_n = 0
    for name in FIELD_NAMES:
        g = gold_field_text(page, name)
        p = pred_field_text(pred_fields, name)
        has_g, has_p = bool(g), bool(p)
        ex = exact_match(g, p) if has_g and has_p else False
        sm = soft_match(name, g, p) if has_g and has_p else False
        if has_g:
            gold_n += 1
        if has_p:
            pred_n += 1
        if ex:
            exact_tp += 1
        if sm:
            soft_tp += 1
        per[name] = {
            "gold": g,
            "pred": p,
            "exact": ex,
            "soft": sm,
            "gold_empty": not has_g,
            "pred_empty": not has_p,
        }
    return {
        "per_field": per,
        "exact": prf(exact_tp, pred_n, gold_n),
        "soft": prf(soft_tp, pred_n, gold_n),
        "_raw": {"exact_tp": exact_tp, "soft_tp": soft_tp, "gold_n": gold_n, "pred_n": pred_n},
    }


def score_layout(image_path: str, page: dict, iou_thr: float = 0.5) -> dict:
    gold = [r["bbox"] for r in (page.get("regions") or [])
            if r.get("label") == "text_line" and r.get("bbox")]
    bgr = load_bgr(image_path)
    # Match pipeline: no deskew when annotated line boxes exist (coords stay aligned)
    prep = preprocess(bgr, deskew_page=False)
    dets = detect_lines_projection(prep["binary"])
    # Score = band height * width (ink extent proxy); taller/wider → more confident
    preds = []
    for d in dets:
        x, y, w, h = d["bbox"]
        preds.append((float(w * h), d["bbox"]))
    ap = average_precision_at_iou(preds, gold, iou_thr=iou_thr)
    # also report matched recall / precision at IoU thr with all preds equal score
    matched = 0
    used = [False] * len(gold)
    for _, pb in sorted(preds, key=lambda x: -x[0]):
        best_i, best = -1, 0.0
        for i, gb in enumerate(gold):
            if used[i]:
                continue
            v = iou_xywh(pb, gb)
            if v > best:
                best, best_i = v, i
        if best >= iou_thr and best_i >= 0:
            used[best_i] = True
            matched += 1
    prec = matched / len(preds) if preds else 0.0
    rec = matched / len(gold) if gold else 0.0
    return {
        "gold_lines": len(gold),
        "pred_lines": len(preds),
        "matched_iou05": matched,
        "precision_iou05": round(100.0 * prec, 1),
        "recall_iou05": round(100.0 * rec, 1),
        "mAP_50": round(100.0 * ap, 1),
        "ap_raw": ap,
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
    ap = argparse.ArgumentParser(description="Priority #4 Field F1 + layout mAP@0.5")
    ap.add_argument("--pages", nargs="+", default=default_pages)
    ap.add_argument("--pred-dir", default=os.path.join("results", "word_ocr", "verified_val_batch"),
                    help="line_align result.json directory (per page_id/)")
    ap.add_argument("--out-dir", default=os.path.join("results", "word_ocr", "fields_layout_priority4"))
    ap.add_argument("--pages-dir", default=os.path.join(P.PROCESSED_DIR, "pages"))
    ap.add_argument("--images-dir", default=P.PAGE_IMAGES)
    ap.add_argument("--refresh-fields", action="store_true",
                    help="rewrite result.json fields with OCR-only extract_fields")
    ap.add_argument("--iou", type=float, default=0.5)
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    page_rows = []
    exact_tp = soft_tp = gold_n = pred_n = 0
    ap_sum = 0.0
    layout_pages = 0
    by_field = {n: {"exact_tp": 0, "soft_tp": 0, "gold_n": 0, "pred_n": 0} for n in FIELD_NAMES}

    for pid in args.pages:
        page_path = os.path.join(args.pages_dir, pid + ".json")
        result_path = os.path.join(args.pred_dir, pid, "result.json")
        image_path = os.path.join(args.images_dir, pid + ".png")
        if not os.path.exists(image_path):
            for ext in (".jpg", ".jpeg", ".tif", ".tiff"):
                alt = os.path.join(args.images_dir, pid + ext)
                if os.path.exists(alt):
                    image_path = alt
                    break
        if not os.path.exists(page_path):
            print("SKIP %s: no page JSON" % pid, flush=True)
            continue
        if not os.path.exists(result_path):
            print("SKIP %s: no result.json under %s" % (pid, args.pred_dir), flush=True)
            continue
        with open(page_path, encoding="utf-8") as f:
            page = json.load(f)
        with open(result_path, encoding="utf-8") as f:
            result = json.load(f)

        fields = refresh_fields(page, result)
        if args.refresh_fields:
            result["fields"] = fields
            with open(result_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)

        fs = score_fields(page, fields)
        exact_tp += fs["_raw"]["exact_tp"]
        soft_tp += fs["_raw"]["soft_tp"]
        gold_n += fs["_raw"]["gold_n"]
        pred_n += fs["_raw"]["pred_n"]
        for name in FIELD_NAMES:
            pf = fs["per_field"][name]
            if not pf["gold_empty"]:
                by_field[name]["gold_n"] += 1
                if pf["exact"]:
                    by_field[name]["exact_tp"] += 1
                if pf["soft"]:
                    by_field[name]["soft_tp"] += 1
            if not pf["pred_empty"]:
                by_field[name]["pred_n"] += 1

        lay = {"mAP_50": None, "gold_lines": 0, "pred_lines": 0}
        if os.path.exists(image_path):
            lay = score_layout(image_path, page, iou_thr=args.iou)
            ap_sum += lay["ap_raw"]
            layout_pages += 1
        else:
            print("WARN %s: image missing for layout mAP" % pid, flush=True)

        row = {
            "page_id": pid,
            "fields_exact_f1": fs["exact"]["f1"],
            "fields_soft_f1": fs["soft"]["f1"],
            "layout_mAP_50": lay.get("mAP_50"),
            "layout_recall_iou05": lay.get("recall_iou05"),
            "layout_precision_iou05": lay.get("precision_iou05"),
            "gold_lines": lay.get("gold_lines"),
            "pred_lines": lay.get("pred_lines"),
            "per_field": fs["per_field"],
        }
        page_rows.append(row)
        print(
            "%s  exactF1=%.1f softF1=%.1f  mAP@0.5=%s  lines gold/pred=%s/%s"
            % (pid, fs["exact"]["f1"], fs["soft"]["f1"],
               lay.get("mAP_50"), lay.get("gold_lines"), lay.get("pred_lines")),
            flush=True,
        )

    agg_exact = prf(exact_tp, pred_n, gold_n)
    agg_soft = prf(soft_tp, pred_n, gold_n)
    mean_map = round(100.0 * ap_sum / max(layout_pages, 1), 1)

    per_field_metrics = {}
    for name, c in by_field.items():
        per_field_metrics[name] = {
            "exact": prf(c["exact_tp"], c["pred_n"], c["gold_n"]),
            "soft": prf(c["soft_tp"], c["pred_n"], c["gold_n"]),
        }

    summary = {
        "experiment": "priority4_field_f1_layout_map",
        "pages": [r["page_id"] for r in page_rows],
        "pred_dir": args.pred_dir,
        "notes": {
            "field_text": (
                "OCR-only via extract_fields: prefer overlapping line OCR, "
                "else word crops; date/ref regex cleanup. Gold boxes for localisation only."
            ),
            "layout": (
                "Pred = detect_lines_projection on Otsu binary (no deskew when gold "
                "text_line boxes exist). Gold = annotated text_line boxes. mAP@0.5 single-class."
            ),
            "soft_match": (
                "date/ref: digit-signature equality/containment (±1 digit). "
                "department/subject: CER≤25% or containment / space-insensitive CER≤20%."
            ),
        },
        "aggregate": {
            "field_exact": agg_exact,
            "field_soft": agg_soft,
            "layout_mAP_50": mean_map,
            "layout_pages": layout_pages,
            "per_field": per_field_metrics,
        },
        "per_page": page_rows,
    }
    with open(os.path.join(args.out_dir, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    # REPORT.md
    lines = [
        "# Priority #4: Field F1 + layout mAP@0.5",
        "",
        "Same **8 verified val pages** as Priority #2 / #3. Predictions from "
        "`%s` (line_align). Field text is **OCR-only** (annotated boxes for localisation only)."
        % args.pred_dir.replace("\\", "/"),
        "",
        "## Aggregate",
        "",
        "| Metric | Value |",
        "|---|---|",
        "| Field F1 (exact) | **%.1f** (P %.1f / R %.1f) |" % (
            agg_exact["f1"], agg_exact["precision"], agg_exact["recall"]),
        "| Field F1 (soft) | **%.1f** (P %.1f / R %.1f) |" % (
            agg_soft["f1"], agg_soft["precision"], agg_soft["recall"]),
        "| Layout mAP@0.5 (text_line, projection) | **%.1f** |" % mean_map,
        "",
        "### Per-field soft F1",
        "",
        "| Field | soft F1 | exact F1 | gold n |",
        "|---|---|---|---|",
    ]
    for name in FIELD_NAMES:
        pe = per_field_metrics[name]["exact"]
        ps = per_field_metrics[name]["soft"]
        lines.append("| %s | %.1f | %.1f | %d |" % (
            name, ps["f1"], pe["f1"], ps["gold_n"]))

    lines += [
        "",
        "## Definitions",
        "",
        "- **Exact** — normalised string equality (Urdu digit/yeh/kaf map, NFKC).",
        "- **Soft** — date/ref digit-signature match; department/subject CER ≤ 25% "
        "(or space-insensitive ≤ 20% / containment).",
        "- **Layout mAP@0.5** — projection line finder vs gold `text_line` boxes "
        "(not annotated boxes as predictions — that would be circular).",
        "",
        "## Caveats",
        "",
        "- Field boxes come from gold annotations; this is **OCR field reading**, "
        "not end-to-end field localisation.",
        "- Some pages share one bbox for date + reference_no; regex tries to split them.",
        "- Projection lines are a weak detector (no trained layout model yet).",
        "- Do not claim translation; LLM correction not used here.",
        "",
        "## Per page",
        "",
        "| page | exact F1 | soft F1 | mAP@0.5 | gold/pred lines |",
        "|---|---|---|---|---|",
    ]
    for r in page_rows:
        lines.append("| %s | %.1f | %.1f | %s | %s/%s |" % (
            r["page_id"], r["fields_exact_f1"], r["fields_soft_f1"],
            r["layout_mAP_50"], r["gold_lines"], r["pred_lines"]))

    lines += ["", "## Sample field pairs", ""]
    for r in page_rows[:3]:
        lines.append("### %s" % r["page_id"])
        lines.append("")
        lines.append("| field | gold | pred | soft |")
        lines.append("|---|---|---|---|")
        for name in FIELD_NAMES:
            pf = r["per_field"][name]
            g = (pf["gold"] or "")[:50]
            p = (pf["pred"] or "")[:50]
            lines.append("| %s | %s | %s | %s |" % (
                name, g, p, "Y" if pf["soft"] else "N"))
        lines.append("")

    report_path = os.path.join(args.out_dir, "REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("", flush=True)
    print("AGG exact F1=%.1f  soft F1=%.1f  layout mAP@0.5=%.1f" % (
        agg_exact["f1"], agg_soft["f1"], mean_map), flush=True)
    print("Wrote %s" % report_path, flush=True)


if __name__ == "__main__":
    main()
