"""Fine-tune a small pretrained detector; use validation only for checkpoint selection."""
import argparse
import os
import platform
from pathlib import Path

from export_layout_annotations import DATA, ROOT, TASKS, digest, inventory, load_pages, write_json
from validate_layout_dataset import validate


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
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", default=None)
    parser.add_argument("--cache", action="store_true", help="Cache resized pages in RAM")
    args = parser.parse_args()
    name = args.name or args.task
    if Path(name).name != name or name in (".", ".."):
        parser.error("Use a single directory name for --name")
    project = Path(ROOT) / "models/layout"
    run = project / name
    if run.exists():
        parser.error(f"Run already exists: {run}; choose another --name")
    pages = load_pages()
    validate(args.data, pages, [args.task])
    os.environ.setdefault("YOLO_CONFIG_DIR", str(Path(ROOT) / "build/yolo-config"))
    import torch
    import ultralytics

    model = ultralytics.YOLO(args.weights)
    if model.task != "detect":
        parser.error("Expected a pretrained YOLO detection checkpoint")
    data = args.data.resolve() / args.task / "data.yaml"
    run.mkdir(parents=True)
    write_json(run / "provenance.json", {
        "inventory": inventory(pages), "task": args.task, "pretrained": args.weights,
        "weights_sha256": digest(Path(model.ckpt_path)), "python": platform.python_version(),
        "ultralytics": ultralytics.__version__, "torch": torch.__version__,
        "cpu": platform.processor(), "gpus": [
            torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())],
    })
    model.train(data=str(data), project=str(project), name=name, exist_ok=True,
                imgsz=args.imgsz, batch=args.batch, epochs=args.epochs, patience=args.patience,
                # A nominal 64-image batch can span several epochs of the 10-page line set.
                nbs=args.nbs or (max(1, args.batch) if args.task == "lines" else 64),
                device=args.device, workers=0, seed=args.seed, deterministic=True,
                cache="ram" if args.cache else False, val=True, split="val",
                degrees=2.0, translate=0.03, scale=0.1, hsv_h=0.0, hsv_s=0.1, hsv_v=0.15,
                fliplr=0.0, flipud=0.0, mosaic=0.0, close_mosaic=0, mixup=0.0, plots=True)
    print(f"Best validation checkpoint: {model.trainer.best}")


if __name__ == "__main__":
    main()
