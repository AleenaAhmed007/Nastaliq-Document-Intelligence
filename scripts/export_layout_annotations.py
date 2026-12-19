"""Export two YOLO datasets: semantic regions on all pages, lines on pass-2 pages only."""
import argparse
import csv
import hashlib
import json
import math
import shutil
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from paths import EXPORT_GOLD, LABELSTUDIO_CONFIG, PAGE_MANIFEST, PROCESSED_DIR, ROOT

DATA = Path(ROOT) / "build/layout_yolo"
PAGES = Path(ROOT) / PROCESSED_DIR / "all_pages.jsonl"
SPLITS = ("train", "val", "test", "test_unseen")
# Label Studio has names, not integer IDs. Pin its order for checkpoint compatibility.
CLASSES = ("header_department", "reference_no", "date", "subject", "body",
           "table", "stamp_signature", "distribution_list", "text_line")
TASKS = {"regions": CLASSES[:-1], "lines": CLASSES[-1:]}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8")


def load_pages():
    labels = ET.parse(Path(ROOT) / LABELSTUDIO_CONFIG).findall(".//RectangleLabels/Label")
    if tuple(label.get("value") for label in labels) != CLASSES:
        raise ValueError("Label Studio class order changed; review the mapping and checkpoints")
    with (Path(ROOT) / PAGE_MANIFEST).open(encoding="utf-8-sig", newline="") as f:
        manifest = list(csv.DictReader(f))
    with PAGES.open(encoding="utf-8") as f:
        pages = [json.loads(line) for line in f]
    check_splits(pages, manifest)
    with (Path(ROOT) / EXPORT_GOLD).open(encoding="utf-8") as f:
        tasks = json.load(f)
    by_id = {t["data"]["page_id"]: t for t in tasks}
    if len(by_id) != len(tasks) or by_id.keys() != {p["page_id"] for p in pages}:
        raise ValueError("Label Studio export and processed pages have different page IDs")
    for p in pages:
        task = by_id[p["page_id"]]
        labels = Counter(label for a in task["annotations"] for r in a["result"]
                         for label in r["value"].get("rectanglelabels", []))
        if labels != Counter(r["label"] for r in p["regions"]):
            raise ValueError(f"{p['page_id']}: re-check export; source label counts differ")
        if bool(int(task["data"]["pass2"])) != p["has_lines"]:
            raise ValueError(f"{p['page_id']}: pass2 flag and text_line coverage disagree")
    return pages


def check_splits(pages, manifest):
    rows = {r["page_id"]: r for r in manifest}
    ids = {p["page_id"] for p in pages}
    if not ids or len(ids) != len(pages) or len(rows) != len(manifest) or ids != rows.keys():
        raise ValueError("Missing or duplicate page IDs in manifest or processed pages")
    seen = {}
    for p in pages:
        pid, split = p["page_id"], p["split"]
        row = rows[pid]
        if split not in SPLITS or any(str(p[k]) != row[k] for k in
                                     ("split", "file", "type", "source", "width", "height")):
            raise ValueError(f"{pid}: manifest mismatch or invalid split")
        image = Path(p["image"].replace("\\", "/"))
        if image.name != pid + ".png" or image.as_posix() != row["image"].replace("\\", "/"):
            raise ValueError(f"{pid}: incorrect image pairing")
        for key in ("doc_id", "group", "file"):
            identity = (key, row[key].casefold())
            if seen.setdefault(identity, split) != split:
                raise ValueError(f"{pid}: {key} crosses splits")
        p.update(document_id=row["doc_id"], page_number=int(row["page"]),
                 annotation_source="label_studio" if row["annotate"] == "1" else "gemini",
                 has_lines=any(r["label"] == "text_line" for r in p["regions"]))


def yolo_labels(page, names):
    width, height = page["width"], page["height"]
    lines = []
    for r in page["regions"]:
        label = r["label"]
        if label not in CLASSES:
            raise ValueError(f"{page['page_id']}: unknown label {label}")
        if label not in names:
            continue
        x, y, w, h = r["bbox"]
        if not (all(math.isfinite(v) for v in r["bbox"]) and
                0 <= x < x+w <= width and 0 <= y < y+h <= height):
            raise ValueError(f"{page['page_id']}: invalid box {r['bbox']}")
        coords = ((x+w/2)/width, (y+h/2)/height, w/width, h/height)
        lines.append(f"{names.index(label)} " + " ".join(f"{v:.8f}" for v in coords))
    if len(set(lines)) != len(lines):
        raise ValueError(f"{page['page_id']}: duplicate box")
    return "".join(line + "\n" for line in lines)


def task_pages(pages, task):
    return [p for p in pages if task == "regions" or p["has_lines"]]


def config(folder, names):
    return {"path": folder.resolve().as_posix(), "names": list(names),
            **{s: f"images/{s}" for s in SPLITS}}


def inventory(pages):
    return {
        "pages_sha256": digest(PAGES), "classes": list(CLASSES),
        "documents": len({p["document_id"] for p in pages}),
        "annotation_source_estimate": Counter(p["annotation_source"] for p in pages),
        "splits": {s: {"pages": len(group), "line_pages": sum(p["has_lines"] for p in group),
                       "boxes": Counter(r["label"] for p in group for r in p["regions"])}
                   for s in SPLITS if (group := [p for p in pages if p["split"] == s])},
    }


def export(pages, root):
    for task, names in TASKS.items():
        folder = root / task
        for kind in ("images", "labels"):
            for split in SPLITS:
                (folder / kind / split).mkdir(parents=True, exist_ok=True)
        for p in task_pages(pages, task):
            pid, split = p["page_id"], p["split"]
            src = Path(ROOT) / p["image"].replace("\\", "/")
            dst = folder / "images" / split / f"{pid}.png"
            if not dst.exists() or not dst.samefile(src):
                shutil.copyfile(src, dst)
            label = folder / "labels" / split / f"{pid}.txt"
            label.write_text(yolo_labels(p, names), encoding="ascii")
        # Ultralytics otherwise reuses cached labels when edited files keep the same size.
        for split in SPLITS:
            (folder / "labels" / f"{split}.cache").unlink(missing_ok=True)
        write_json(folder / "data.yaml", config(folder, names))  # JSON is valid YAML.
    write_json(root / "inventory.json", inventory(pages))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DATA)
    args = parser.parse_args()
    export(load_pages(), args.out)
    print(f"Exported to {args.out}; run validate_layout_dataset.py before training.")
