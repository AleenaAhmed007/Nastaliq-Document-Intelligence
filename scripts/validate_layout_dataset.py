"""Check the exported YOLO trees against the source pages before training."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from export_layout_annotations import (
    DATA, ROOT, SPLITS, TASKS, config, digest, inventory, load_pages, task_pages, write_json,
    yolo_labels,
)


def check_image(item):
    path, p = item
    source = Path(ROOT) / p["image"].replace("\\", "/")
    checksum = digest(path)
    if checksum != digest(source):
        raise ValueError(f"{path}: image differs from original")
    with Image.open(path) as image:
        if image.size != (p["width"], p["height"]):
            raise ValueError(f"{path}: wrong image dimensions")
        image.load()
    return checksum


def validate(root, pages, tasks=TASKS):
    if json.loads((root / "inventory.json").read_text(encoding="utf-8")) != inventory(pages):
        raise ValueError("Source inventory changed; re-export the datasets")
    for task in tasks:
        folder, names = root / task, TASKS[task]
        if json.loads((folder / "data.yaml").read_text(encoding="utf-8")) != config(folder, names):
            raise ValueError(f"{task}: wrong class mapping or split paths")
        selected = task_pages(pages, task)
        images = []
        for split in SPLITS:
            group = {p["page_id"]: p for p in selected if p["split"] == split}
            for kind, ext in (("images", ".png"), ("labels", ".txt")):
                actual = {f.name for f in (folder / kind / split).iterdir()}
                if actual != {pid + ext for pid in group}:
                    raise ValueError(f"{task}/{split}: missing or unexpected {kind}")
            for pid, p in group.items():
                label = folder / "labels" / split / f"{pid}.txt"
                # Exact source round-trip also checks IDs, missing/extra objects and geometry.
                if label.read_text(encoding="ascii") != yolo_labels(p, names):
                    raise ValueError(f"{label}: labels do not match source")
                images.append((folder / "images" / split / f"{pid}.png", p))
        seen = {}
        with ThreadPoolExecutor(max_workers=4) as pool:
            for (_, p), checksum in zip(images, pool.map(check_image, images)):
                if seen.setdefault(checksum, p["split"]) != p["split"]:
                    raise ValueError(f"{p['page_id']}: duplicate image crosses splits")
        print(f"{task}: {len(images)} image/label pairs verified", flush=True)


def review_candidates(pages):
    """Flag suspicious fields for human review, never rewrite labels or filter metrics."""
    from predict_layout import area, intersection
    from visualize_layout_predictions import truth
    for page in pages:
        if page["split"] not in ("train", "val"):
            continue
        fields = [(r["id"], t["bbox_xyxy"]) for r, t in zip(page["regions"], truth(page))
                  if r["label"] in ("date", "reference_no", "stamp_signature")]
        if not fields:
            continue
        with Image.open(Path(ROOT) / page["image"].replace("\\", "/")) as image:
            for i, (region, box) in enumerate(fields):
                hist = image.crop(box).convert("L").histogram()
                if sum(hist[:160]) < 0.002 * sum(hist):
                    yield {"page_id": page["page_id"], "region": region, "reason": "little dark ink"}
                for other, b in fields[:i]:
                    common = intersection(box, b)
                    if common > 0.8 * (area(box) + area(b) - common):
                        yield {"page_id": page["page_id"], "region": region, "other": other,
                               "reason": "field IoU > 0.8"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--overlays", type=Path, help="Draw class and capture samples for review")
    parser.add_argument("--review", type=Path, help="Write train/val field review candidates as JSON")
    args = parser.parse_args()
    pages = load_pages()
    validate(args.data, pages)
    if args.overlays:
        from visualize_layout_predictions import annotation_samples
        annotation_samples([p for p in pages if p["split"] in ("train", "val")], args.overlays)
    if args.review:
        write_json(args.review, list(review_candidates(pages)))
