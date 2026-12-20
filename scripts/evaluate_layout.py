"""Score original-page detections on val; require a matching validation freeze for final splits."""
import argparse
import json
import platform
from collections import Counter
from importlib.metadata import version
from pathlib import Path

import numpy as np

from export_layout_annotations import CLASSES, PAGES, ROOT, digest, load_pages, write_json
from predict_layout import AP_FLOOR, Detectors, detector_args, detector_settings, open_page
from visualize_layout_predictions import overlay, truth

IOU = np.arange(50, 100, 5) / 100


def match_page(targets, predictions):
    """Match confidence-ranked boxes one-to-one, independently at each IoU threshold."""
    pred = sorted(predictions, key=lambda p: -p["confidence"])
    flags = np.zeros((len(pred), len(IOU)), dtype=bool)
    matched = np.zeros((len(targets), len(IOU)), dtype=bool)
    gt = np.array([t["bbox_xyxy"] for t in targets], dtype=float).reshape(-1, 4)
    classes = np.array([t["class_name"] for t in targets], dtype=str)
    gt_area = np.prod(gt[:, 2:] - gt[:, :2], axis=1)
    for i, p in enumerate(pred):
        box = np.array(p["bbox_xyxy"])
        extent = np.minimum(gt[:, 2:], box[2:]) - np.maximum(gt[:, :2], box[:2])
        overlap = np.prod(extent.clip(min=0), axis=1)
        iou = overlap / (gt_area + np.prod(box[2:] - box[:2]) - overlap)
        same = classes == p["class_name"]
        for j in np.argsort(-iou):
            if iou[j] < 0.5:
                break
            if same[j]:
                hit = (iou[j] >= IOU) & ~matched[j] & ~flags[i]
                if hit[0]:
                    p["target_index"] = int(j)
                flags[i] |= hit
                matched[j] |= hit
        if flags[i, 0]:
            p["status"] = "TP"
        elif np.any(iou[same] >= 0.5):
            p["status"] = "duplicate"
        elif np.any(iou >= 0.5):
            p["status"] = "confusion"
        elif np.any(iou[same] >= 0.1):
            p["status"] = "localization"
        else:
            p["status"] = "FP"
    return list(zip(pred, flags))


def average_precision(hits, count):
    """101-point interpolated AP, with zero precision beyond maximum recall."""
    if count == 0:
        return None
    if not len(hits):
        return np.zeros(len(IOU))
    cumulative = np.cumsum(hits, axis=0)
    precision = cumulative / np.arange(1, len(hits)+1)[:, None]
    envelope = np.maximum.accumulate(precision[::-1], axis=0)[::-1]
    levels = np.arange(101) * count / 100
    return np.array([np.append(p, 0)[np.searchsorted(tp, levels)].mean()
                     for tp, p in zip(cumulative.T, envelope.T)])


def rates(count, tp, total):
    return {"instances": count, "tp": tp, "fp": total-tp, "fn": count-tp,
            "precision": tp / total if total else 0.0,
            "recall": tp / count if count else None,
            "f1": 2 * tp / (count + total) if count + total else 0.0}


def summarize(records, names):
    counts = Counter(t["class_name"] for rec in records for t in rec["targets"])
    per_class = {}
    aps = []
    for name in names:
        ranked = sorted(((p, hits) for rec in records for p, hits in rec["ranked"]
                         if p["class_name"] == name), key=lambda pair: -pair[0]["confidence"])
        ap = average_precision([hits for _, hits in ranked], counts[name])
        if ap is not None:
            aps.append(ap)
        errors = Counter(p["status"] for p, _ in ranked if p["kept"])
        tp = errors.pop("TP", 0)
        per_class[name] = {
            **rates(counts[name], tp, tp + sum(errors.values())), "fp_types": errors,
            "ap50": float(ap[0]) if ap is not None else None,
            "ap50_95": float(ap.mean()) if ap is not None else None,
        }
    tp = sum(c["tp"] for c in per_class.values())
    total = tp + sum(c["fp"] for c in per_class.values())
    return {"pages": len(records), "line_pages": sum(r["page"]["has_lines"] for r in records),
            "overall": {**rates(sum(counts.values()), tp, total),
                        "map50": float(np.mean(aps, axis=0)[0]) if aps else None,
                        "map50_95": float(np.mean(aps)) if aps else None},
            "classes": per_class}


def validation_thresholds(records, names):
    """Explore operating points separately for regions and lines, never on held-out data."""
    count = sum(t["class_name"] in names for r in records for t in r["targets"])
    ranked = [(p["confidence"], int(hits[0])) for r in records for p, hits in r["ranked"]
              if p["class_name"] in names]
    scores = {}
    for threshold in (0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.15, 0.2, 0.25,
                      0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
        hits = [hit for conf, hit in ranked if conf >= threshold]
        scores[str(threshold)] = rates(count, sum(hits), len(hits))
    return scores


def score_page(page, predictions, args):
    # Absence of pass-2 annotations does not imply a page with zero real lines.
    include_lines = args.lines is not None and page["has_lines"]
    targets = [t for t in truth(page) if include_lines or t["class_name"] != "text_line"]
    pred = [p for p in predictions if include_lines or p["class_name"] != "text_line"]
    ranked = match_page(targets, pred)
    apply_thresholds(ranked, args.conf, args.line_conf, getattr(args, "field_conf", {}))
    return {"page": page, "targets": targets, "ranked": ranked}


def apply_thresholds(ranked, conf, line_conf, overrides):
    for p, _ in ranked:
        name = p["class_name"]
        threshold = line_conf if name == "text_line" else overrides.get(name, conf)
        p["kept"] = p["confidence"] >= threshold


def select_confidence(split, records, config, sweeps):
    if split != "val":
        raise ValueError("Confidence selection is validation-only")
    overrides = config.get("field_conf", {})
    for key, curve in sweeps.items():
        if not any(point["instances"] for point in curve.values()):
            raise ValueError(f"No validation instances for {key}")
        target = overrides if key in overrides else config
        target[key] = float(max(curve, key=lambda t: (curve[t]["f1"], float(t))))
    for record in records:
        apply_thresholds(record["ranked"], config["conf"], config["line_conf"], overrides)


def error_boxes(record):
    kept = [p for p, _ in record["ranked"] if p["kept"]]
    matched = {p["target_index"] for p in kept if p["status"] == "TP"}
    return kept + [dict(t, status="FN") for i, t in enumerate(record["targets"]) if i not in matched]


def settings(args):
    return {**detector_settings(args), "pages_sha256": digest(PAGES), "ap_conf_floor": AP_FLOOR,
            "python": platform.python_version(), "torch": version("torch"),
            "ultralytics": version("ultralytics")}


def check_protocol(split, freeze, config, out):
    lock = out / "freeze.json"
    if split == "val":
        if lock.exists():
            raise ValueError("Already frozen. Use a different output directory for experiments.")
    elif freeze or not lock.exists() or json.loads(lock.read_text(encoding="utf-8")) != config:
        raise ValueError("Final scoring requires an identical configuration frozen on validation")
    elif (out / "metrics" / f"{split}.json").exists():
        raise ValueError(f"Already scored {split}; refusing to overwrite the final result")


def evaluate(args):
    if args.select_confidence and args.split != "val":
        raise ValueError("Confidence selection is validation-only")
    config = settings(args)
    check_protocol(args.split, args.freeze, config, args.out)
    pages = [p for p in load_pages() if p["split"] == args.split]
    if not pages:
        raise ValueError(f"No pages on {args.split}")
    detectors = Detectors(args)
    records = []
    for page in pages:
        image = open_page(Path(ROOT) / page["image"].replace("\\", "/"))
        if image.size != (page["width"], page["height"]):
            raise ValueError(f"{page['page_id']}: image size mismatch")
        records.append(score_page(page, detectors.predict(image, for_ap=True), args))

    sweeps = {}
    if args.split == "val":
        shared = [name for name in CLASSES[:-1] if name not in args.field_conf]
        if shared:
            sweeps["conf"] = validation_thresholds(records, shared)
        for name in args.field_conf:
            sweeps[name] = validation_thresholds(records, [name])
        if args.lines:
            sweeps["line_conf"] = validation_thresholds(records, ["text_line"])
        if args.select_confidence:
            select_confidence(args.split, records, config, sweeps)
            print("Selected validation thresholds:", config["conf"], config["line_conf"],
                  config.get("field_conf", {}))
    examples = {}
    for record in records:
        page = record["page"]
        boxes = error_boxes(record)
        tags = {f"{d['class_name']}:{d['status']}" for d in boxes}
        tags.add(f"capture:{page['type']}:low_res={page['low_res']}")
        if tags - examples.keys():
            target = args.out / "errors" / args.split / (page["page_id"] + ".jpg")
            image = open_page(Path(ROOT) / page["image"].replace("\\", "/"))
            overlay(image, boxes, target)
            for tag in sorted(tags):
                examples.setdefault(tag, target.name)
    names = CLASSES if args.lines else CLASSES[:-1]
    groups = {p["type"] for p in pages}
    report = {"split": args.split, "settings": config, "processor": platform.processor(),
              **summarize(records, names), "examples": examples,
              "by_capture": {kind: summarize([r for r in records if r["page"]["type"] == kind], names)
                             for kind in sorted(groups)}}
    low_res = [r for r in records if int(r["page"]["low_res"])]
    if low_res:
        report["low_resolution"] = summarize(low_res, names)
    if sweeps:
        report["thresholds"] = sweeps
    write_json(args.out / "metrics" / f"{args.split}.json", report)
    if args.freeze:
        write_json(args.out / "freeze.json", config)
    print(args.split, report["overall"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, fromfile_prefix_chars="@")
    detector_args(parser)
    parser.add_argument("--out", type=Path, default=Path("results/layout"))
    parser.add_argument("--split", choices=("val", "test", "test_unseen"), default="val")
    parser.add_argument("--select-confidence", action="store_true",
                        help="Select region, line and named --field-conf thresholds by validation F1")
    parser.add_argument("--freeze", action="store_true", help="Lock settings after validation")
    try:
        evaluate(parser.parse_args())
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
