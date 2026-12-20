"""Prepare separate Label Studio field reviews and validate human training corrections."""
import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from export_layout_annotations import PAGES, ROOT, TASKS, digest, load_pages, write_json, yolo_labels
from export_to_json import EXCLUDE_FLAGS
from validate_layout_dataset import review_candidates

FIELDS = ("date", "reference_no", "stamp_signature")


def eligible(page):
    return (page["split"] in ("train", "val") and page["annotation_source"] == "label_studio"
            and not EXCLUDE_FLAGS.intersection(page.get("page_flags", [])))


def conflicts(page):
    """Flag suspect geometry without treating nested text lines as errors."""
    regions = [r for r in page["regions"] if r["label"] != "text_line"]
    counts = Counter(r["label"] for r in regions)
    for name in ("date", "reference_no"):
        if counts[name] > 1:
            yield f"multiple {name}"
    if counts["stamp_signature"] > 3:
        yield "check repeated signatures"
    for i, r in enumerate(regions):
        for other in regions[:i]:
            if r["bbox"] == other["bbox"] and {r["label"], other["label"]}.intersection(FIELDS):
                yield f"same box: {r['label']} / {other['label']}"


def make_task(page, reasons, version):
    width, height = page["width"], page["height"]
    image = page["image"].replace("\\", "/")
    data = {"page_id": page["page_id"], "split": page["split"], "pages_sha256": version,
            "image": "/data/local-files/?d=" + image, "image_sha256": digest(Path(ROOT) / image),
            "review_reason": "; ".join(sorted(reasons)) or "check all fields"}
    result = []
    for r in page["regions"]:
        if r["label"] not in FIELDS:
            continue
        x, y, w, h = r["bbox"]
        result.append({"id": r["id"], "type": "rectanglelabels", "from_name": "layout",
                       "to_name": "image", "original_width": width, "original_height": height,
                       "image_rotation": 0, "value": {
                           "x": 100*x/width, "y": 100*y/height, "width": 100*w/width,
                           "height": 100*h/height, "rotation": 0, "rectanglelabels": [r["label"]]}})
    # Suggestions are not completed reviews. Never pre-fill the confirmation.
    return {"data": data, "predictions": [{"model_version": "original-boxes", "result": result}]}


def prepare(pages, out):
    version = digest(PAGES)
    selected = [p for p in pages if eligible(p)]
    reasons = defaultdict(set)
    for flag in review_candidates(selected):
        reasons[flag["page_id"]].add(flag["reason"])
    for p in selected:
        reasons[p["page_id"]].update(conflicts(p))
    for split in ("train", "val"):
        group = [p for p in selected if p["split"] == split]
        group.sort(key=lambda p: (-len(reasons[p["page_id"]]), p["page_id"]))
        tasks = [make_task(p, reasons[p["page_id"]], version) for p in group]
        write_json(out / f"{split}.json", tasks)
        print(f"{split}: {len(tasks)} review tasks, "
              f"{sum(bool(reasons[p['page_id']]) for p in group)} flagged")


def reviewed_regions(page, annotation):
    """Replace only the three field classes on a completely reviewed training page."""
    pid = page["page_id"]
    boxes = []
    choices = set()
    for item in annotation["result"]:
        v = item["value"]
        if item["to_name"] != "image":
            raise ValueError(f"{pid}: unexpected review target")
        if item["type"] == "choices" and item["from_name"] == "review":
            choices.update(v["choices"])
            continue
        if (item["type"] != "rectanglelabels" or item["from_name"] != "layout"
                or len(v["rectanglelabels"]) != 1 or v["rectanglelabels"][0] not in FIELDS):
            raise ValueError(f"{pid}: unexpected field review result")
        if (item["original_width"] != page["width"] or item["original_height"] != page["height"]
                or item.get("image_rotation", 0) or v.get("rotation", 0)):
            raise ValueError(f"{pid}: image size or rotation changed")
        x, y, w, h = (v[k] for k in ("x", "y", "width", "height"))
        if not (all(math.isfinite(n) for n in (x, y, w, h))
                and 0 <= x < x+w <= 100.000001 and 0 <= y < y+h <= 100.000001):
            raise ValueError(f"{pid}: invalid field geometry")
        bbox = [round(n * dim / 100, 4) for n, dim in
                zip((x, y, w, h), (page["width"], page["height"]) * 2)]
        boxes.append({"label": v["rectanglelabels"][0], "bbox": bbox})
    if EXCLUDE_FLAGS & choices:
        raise ValueError(f"{pid}: resolve page exclusion in the source dataset before training")
    if "checked_all_three" not in choices:
        raise ValueError(f"{pid}: review confirmation missing")
    if choices - {"checked_all_three"} - {"no_" + field for field in FIELDS}:
        raise ValueError(f"{pid}: unexpected review choice")
    for field in FIELDS:
        count = sum(r["label"] == field for r in boxes)
        if (count == 0) != ("no_" + field in choices) or (field != "stamp_signature" and count > 1):
            raise ValueError(f"{pid}: missing, contradictory or multiple {field} labels")
    retained = [r for r in page["regions"] if r["label"] not in FIELDS]
    # Equal duplicate field/paragraph geometry needs adjudication, not automatic approval.
    occupied = {tuple(r["bbox"]) for r in retained if r["label"] != "text_line"}
    for box in boxes:
        coords = tuple(box["bbox"])
        if coords in occupied:
            raise ValueError(f"{pid}: identical field and region boxes need review")
        occupied.add(coords)
    regions = retained + boxes
    yolo_labels(dict(page, regions=regions), TASKS["regions"])
    return regions


def training_corrections(pages, path):
    """Read a normal Label Studio JSON export; reject non-training or stale annotations."""
    training = {p["page_id"]: p for p in pages if p["split"] == "train" and eligible(p)}
    version = digest(PAGES)
    corrections = {}
    for task in json.loads(path.read_text(encoding="utf-8-sig")):
        data = task["data"]
        pid = data["page_id"]
        if data["split"] != "train" or pid not in training:
            raise ValueError(f"{pid}: only eligible training reviews are accepted")
        page = training[pid]
        image = page["image"].replace("\\", "/")
        if (data["pages_sha256"] != version or data["image"] != "/data/local-files/?d=" + image
                or data["image_sha256"] != digest(Path(ROOT) / image)):
            raise ValueError(f"{pid}: stale or mismatched review")
        annotations = [a for a in task.get("annotations", []) if not a.get("was_cancelled")]
        if not annotations:
            continue
        if len(annotations) != 1 or pid in corrections:
            raise ValueError(f"{pid}: resolve multiple reviews before training")
        corrections[pid] = reviewed_regions(page, annotations[0])
    if not corrections:
        raise ValueError("No confirmed field reviews; predictions alone are not annotations")
    return corrections


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("build/layout_review"))
    parser.add_argument("--check", type=Path, help="Check a training review export without training")
    args = parser.parse_args()
    pages = load_pages()
    if args.check:
        print(f"Accepted {len(training_corrections(pages, args.check))} training pages")
    else:
        prepare(pages, args.out)
