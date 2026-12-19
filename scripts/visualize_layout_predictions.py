"""Render original-coordinate detections or representative annotation QA samples."""
import argparse
import json
import random
from pathlib import Path

from PIL import ImageDraw, ImageFont

from export_layout_annotations import CLASSES, ROOT
from predict_layout import open_page

COLORS = ("#1464ad", "#b22222", "#087a39", "#b44800", "#60469e",
          "#805440", "#007b83", "#9a337a", "#374151")


def truth(page):
    for region in page["regions"]:
        x, y, w, h = region["bbox"]
        yield {"class_name": region["label"], "bbox_xyxy": [x, y, x+w, y+h]}


def overlay(image, boxes, path):
    canvas = image.copy()
    canvas.thumbnail((1250, 1600))
    sx, sy = canvas.width / image.width, canvas.height / image.height
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=13)
    for box in boxes:
        name = box["class_name"]
        color = COLORS[CLASSES.index(name)]
        status = box.get("status", "")
        if status:
            color = {"TP": "#047857", "FN": "#be123c"}.get(status, "#b45309")
        x, y, right, bottom = box["bbox_xyxy"]
        rect = x*sx, y*sy, right*sx, bottom*sy
        draw.rectangle(rect, outline=color, width=1 if name == "text_line" else 2)
        label = (status + " " + ("L" if name == "text_line" else name)).strip()
        if "confidence" in box:
            label += f" {box['confidence']:.2f}"
        tx = max(0, min(rect[0], canvas.width - draw.textlength(label, font=font) - 3))
        ty = max(0, rect[1] - 15)
        draw.rectangle(draw.textbbox((tx, ty), label, font=font), fill=color)
        draw.text((tx, ty), label, font=font, fill="white")
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path, quality=92)


def annotation_samples(pages, output):
    """Seeded coverage of every class and capture type present in each split."""
    samples = pages.copy()
    random.Random(42).shuffle(samples)
    covered = set()
    for page in samples:
        tags = {(page["split"], page["type"]), (page["split"], f"low_res={page['low_res']}")}
        tags.update((page["split"], r["label"]) for r in page["regions"])
        if tags - covered:
            image = open_page(Path(ROOT) / page["image"].replace("\\", "/"))
            overlay(image, truth(page), output / page["split"] / (page["page_id"] + ".jpg"))
            covered.update(tags)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prediction", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    record = json.loads(args.prediction.read_text(encoding="utf-8"))
    overlay(open_page(Path(record["image"])), record["detections"], args.out)
