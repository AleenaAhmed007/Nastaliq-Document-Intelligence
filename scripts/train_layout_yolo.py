"""Fine-tune a small pretrained detector; use validation only for checkpoint selection."""
import argparse
import os
import platform
import shutil
from pathlib import Path

from export_layout_annotations import (
    DATA, ROOT, TASKS, config, digest, inventory, load_pages, write_json, yolo_labels,
)
from layout_field_review import training_corrections
from validate_layout_dataset import validate


def region_subset(pages, folder, run, source, corrections=None):
    """Use only the requested training source, leaving the full validation split untouched."""
    selected = [p for p in pages if p["split"] == "train" and p["annotation_source"] == source]
    if not selected:
        raise ValueError(f"No training pages from {source}")
    images = folder / "images/train"
    if corrections:
        # Isolate YOLO's adjacent label cache as well as all corrected training labels.
        images = run / "reviewed/images/train"
        labels = run / "reviewed/labels/train"
        images.mkdir(parents=True)
        labels.mkdir(parents=True)
        for p in selected:
            pid = p["page_id"]
            page = dict(p, regions=corrections.get(pid, p["regions"]))
            shutil.copyfile(folder / "images/train" / f"{pid}.png", images / f"{pid}.png")
            (labels / f"{pid}.txt").write_text(yolo_labels(page, TASKS["regions"]), encoding="ascii")
    paths = [(images / (p["page_id"] + ".png")).resolve().as_posix() for p in selected]
    listing = run / "train.txt"
    listing.write_text("\n".join(paths) + "\n", encoding="utf-8")
    data = config(folder, TASKS["regions"])
    data["train"] = listing.resolve().as_posix()
    write_json(run / "data.yaml", data)
    print(f"Using {len(paths)} {source} training pages and full validation", flush=True)
    return run / "data.yaml"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=TASKS)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--weights", default="yolov8n.pt")
    parser.add_argument("--name", help="New run name under models/layout/")
    parser.add_argument("--imgsz", type=int, default=1024)
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--patience", type=int, default=15)
    parser.add_argument("--batch", type=int, default=4)
    parser.add_argument("--nbs", type=int, help="Nominal batch for gradient accumulation")
    parser.add_argument("--region-source", choices=("label_studio", "gemini"),
                        help="Fine-tune regions on one training annotation source only")
    parser.add_argument("--train-reviews", type=Path,
                        help="Confirmed field reviews for --region-source label_studio only")
    parser.add_argument("--lr", type=float, help="Use AdamW with this initial learning rate")
    parser.add_argument("--rect", action="store_true", help="Group page aspect ratios to reduce padding")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", default=None)
    parser.add_argument("--cache", action="store_true", help="Cache resized pages in RAM")
    args = parser.parse_args()
    if args.region_source and args.task != "regions":
        parser.error("--region-source applies to regions only")
    if args.train_reviews and args.region_source != "label_studio":
        parser.error("--train-reviews requires --region-source label_studio")
    name = args.name or args.task
    if Path(name).name != name or name in (".", ".."):
        parser.error("Use a single directory name for --name")
    project = Path(ROOT) / "models/layout"
    run = project / name
    if run.exists():
        parser.error(f"Run already exists: {run}; choose another --name")
    pages = load_pages()
    corrections = training_corrections(pages, args.train_reviews) if args.train_reviews else {}
    validate(args.data, pages, [args.task])
    os.environ.setdefault("YOLO_CONFIG_DIR", str(Path(ROOT) / "build/yolo-config"))
    import torch
    import ultralytics

    model = ultralytics.YOLO(args.weights)
    if model.task != "detect":
        parser.error("Expected a pretrained YOLO detection checkpoint")
    data = args.data.resolve() / args.task / "data.yaml"
    run.mkdir(parents=True)
    if args.region_source:
        data = region_subset(pages, data.parent, run, args.region_source, corrections)
    write_json(run / "provenance.json", {
        "inventory": inventory(pages), "task": args.task, "pretrained": args.weights,
        "region_source": args.region_source, "data_sha256": digest(data),
        "review_sha256": digest(args.train_reviews) if args.train_reviews else None,
        "reviewed_train_pages": sorted(corrections),
        "weights_sha256": digest(Path(model.ckpt_path)), "python": platform.python_version(),
        "ultralytics": ultralytics.__version__, "torch": torch.__version__,
        "cpu": platform.processor(), "gpus": [
            torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())],
    })
    optimizer = {"optimizer": "AdamW", "lr0": args.lr} if args.lr is not None else {}
    model.train(data=str(data), project=str(project), name=name, exist_ok=True, rect=args.rect,
                imgsz=args.imgsz, batch=args.batch, epochs=args.epochs, patience=args.patience,
                # A nominal 64-image batch can span several epochs of the 10-page line set.
                nbs=args.nbs or (max(1, args.batch) if args.task == "lines" else 64),
                device=args.device, workers=0, seed=args.seed, deterministic=True,
                cache="ram" if args.cache else False, val=True, split="val",
                degrees=2.0, translate=0.03, scale=0.1, hsv_h=0.0, hsv_s=0.1, hsv_v=0.15,
                fliplr=0.0, flipud=0.0, mosaic=0.0, close_mosaic=0, mixup=0.0, plots=True,
                **optimizer)
    print(f"Best validation checkpoint: {model.trainer.best}")


if __name__ == "__main__":
    main()
