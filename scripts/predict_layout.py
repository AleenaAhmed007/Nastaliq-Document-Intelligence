"""Detect regions and optional lines on one or more original page images."""
import argparse
import math
import os
import re
from pathlib import Path

from PIL import Image, ImageOps

from export_layout_annotations import CLASSES, ROOT, TASKS, digest, write_json

AP_FLOOR = 0.001
MAX_DETECTIONS = 500


def area(box):
    x, y, right, bottom = box
    return (right - x) * (bottom - y)


def intersection(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def pixel_box(coords, size):
    """Ultralytics xyxy is already unletterboxed. Round outwards for lossless cropping."""
    if not all(math.isfinite(v) for v in coords):
        return None
    x, y, right, bottom = coords
    if right <= x or bottom <= y:
        return None
    box = [max(0, math.floor(x)), max(0, math.floor(y)),
           min(size[0], math.ceil(right)), min(size[1], math.ceil(bottom))]
    return box if box[0] < box[2] and box[1] < box[3] else None


def open_page(path):
    try:
        with Image.open(path) as im:
            return ImageOps.exif_transpose(im).convert("RGB")
    except (OSError, ValueError) as exc:
        raise ValueError(f"Cannot decode page {path}: {exc}") from exc


def detector_args(parser):
    parser.add_argument("--regions", type=Path, default=Path("models/layout/regions/weights/best.pt"))
    parser.add_argument("--lines", type=Path, help="Optional pass-2 text_line checkpoint")
    parser.add_argument("--region-size", type=int, default=1024)
    parser.add_argument("--line-size", type=int, default=1024)
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--line-conf", type=float, default=0.25)
    parser.add_argument("--iou", type=float, default=0.4, help="Class-aware NMS IoU")
    parser.add_argument("--device", default=None)


def detector_settings(args):
    return {"classes": list(CLASSES if args.lines else CLASSES[:-1]),
            "regions_sha256": digest(args.regions),
            "lines_sha256": digest(args.lines) if args.lines else None,
            "region_size": args.region_size, "line_size": args.line_size,
            "conf": args.conf, "line_conf": args.line_conf, "iou": args.iou,
            "class_aware_nms": True, "max_det": MAX_DETECTIONS, "device": args.device}


class Detectors:
    def __init__(self, args):
        if not all(AP_FLOOR <= v <= 1 for v in (args.conf, args.line_conf, args.iou)):
            raise ValueError(f"Confidence and NMS thresholds must be in [{AP_FLOOR}, 1]")
        os.environ.setdefault("YOLO_CONFIG_DIR", str(Path(ROOT) / "build/yolo-config"))
        from ultralytics import YOLO

        self.models = {}
        self.args = args
        for task, size in (("regions", args.region_size), ("lines", args.line_size)):
            weights = getattr(args, task)
            if weights is None:
                continue
            if not weights.is_file():
                raise ValueError(f"Missing {task} checkpoint: {weights}")
            model = YOLO(str(weights))
            if model.task != "detect" or model.names != dict(enumerate(TASKS[task])):
                raise ValueError(f"Unexpected class mapping for {task}: {model.names}")
            self.models[task] = (model, size)

    def predict(self, image, *, for_ap=False):
        detections = []
        for task, (model, size) in self.models.items():
            conf = self.args.line_conf if task == "lines" else self.args.conf
            result = model.predict(image, imgsz=size, conf=AP_FLOOR if for_ap else conf,
                                   iou=self.args.iou, device=self.args.device, verbose=False,
                                   agnostic_nms=False, max_det=MAX_DETECTIONS)[0]
            if tuple(result.orig_shape) != image.size[::-1]:
                raise ValueError("Detector returned coordinates for a different page size")
            for x, y, right, bottom, score, cls in result.boxes.data.cpu().tolist():
                box = pixel_box((x, y, right, bottom), image.size)
                if box and math.isfinite(score):
                    name = model.names[int(cls)]
                    detections.append({"class_name": name, "class_id": CLASSES.index(name),
                                       "bbox_xyxy": box, "confidence": score})
        return detections


def ordered_lines(detections):
    """Group lines by the tightest containing region; read blocks and rows in Urdu order."""
    regions = [d for d in detections if d["class_name"] != "text_line"]
    blocks = {}
    for line in detections:
        if line["class_name"] != "text_line":
            continue
        box = line["bbox_xyxy"]
        overlaps = [(intersection(box, r["bbox_xyxy"]) / area(box), r) for r in regions]
        matches = [r for fraction, r in sorted(overlaps, key=lambda pair: (
            -pair[0], area(pair[1]["bbox_xyxy"]))) if fraction >= 0.5]
        line["region_ids"] = [r["detection_id"] for r in matches]
        region = matches[0] if matches else None
        line["region_id"] = region["detection_id"] if region else None
        line["region_type"] = region["class_name"] if region else None
        # Only group multi-line regions. Unassigned lines must not form a page-sized block.
        key = region["detection_id"] if region else line["detection_id"]
        blocks.setdefault(key, []).append(line)

    def rows(items):
        # At least half of the shorter item's height must align with the row anchor.
        pending = sorted(items, key=lambda item: item[0][1])
        while pending:
            _, top, _, bottom = pending[0][0]
            row, rest = [], []
            for item in pending:
                _, y, _, end = item[0]
                overlap = min(end, bottom) - max(y, top)
                (row if overlap >= min(end-y, bottom-top) / 2 else rest).append(item)
            yield sorted(row, key=lambda item: -item[0][2])
            pending = rest

    groups = []
    for lines in blocks.values():
        coords = list(zip(*(line["bbox_xyxy"] for line in lines)))
        bounds = [min(coords[0]), min(coords[1]), max(coords[2]), max(coords[3])]
        groups.append((bounds, lines))
    row_id = 0
    for peers in rows(groups):
        for _, lines in peers:
            for row in rows([(line["bbox_xyxy"], line) for line in lines]):
                for _, line in row:
                    yield row_id, line
                row_id += 1


def page_record(path, image, detections, output):
    match = re.fullmatch(r"(.+)_p(\d+)", path.stem)
    doc, number = (match[1], int(match[2])) if match else (path.stem, 1)
    identity = {"document_id": doc, "page_number": number, "page_id": path.stem}
    for i, detection in enumerate(detections, 1):
        detection["detection_id"] = f"DET_{i:03d}"
    lines = []
    for i, (row, line) in enumerate(ordered_lines(detections), 1):
        line_id = f"LINE_{i:03d}"
        crop = output / "crops" / f"{path.stem}_{line_id}.png"
        crop.parent.mkdir(parents=True, exist_ok=True)
        image.crop(line["bbox_xyxy"]).save(crop)
        lines.append({**identity, **line, "line_id": line_id, "row": row,
                      "crop_path": crop.as_posix(), "ocr_text": None})
    return {**identity, "image": path.as_posix(), "image_sha256": digest(path),
            "image_width": image.width, "image_height": image.height,
            "detections": detections, "lines": lines}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    detector_args(parser)
    parser.add_argument("images", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, default=Path("results/layout"))
    args = parser.parse_args()
    if len({p.stem.casefold() for p in args.images}) != len(args.images):
        parser.error("Duplicate page IDs: use unique image stems within a batch")
    from visualize_layout_predictions import overlay
    try:
        detectors = Detectors(args)
        settings = detector_settings(args)
        for path in args.images:
            image = open_page(path)
            record = page_record(path, image, detectors.predict(image), args.out)
            record["settings"] = settings
            target = args.out / "predictions" / f"{path.stem}.json"
            write_json(target, record)
            overlay(image, record["detections"], args.out / "overlays" / f"{path.stem}.jpg")
            print(f"{target}: {len(record['detections'])} detections, {len(record['lines'])} lines")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
