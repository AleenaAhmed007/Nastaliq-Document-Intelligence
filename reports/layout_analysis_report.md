# YOLO layout baseline — 19 December 2026

**Development results only.** The boxes have mixed annotation provenance. They are not
independently verified ground truth, and verified OCR text does not verify box geometry.
No layout checkpoint has been frozen or scored on `test` or `test_unseen`.

## Annotation audit

`data/annotations/export.json` and `data/processed/all_pages.jsonl` agree by page and class:
684 documents, 789 pages, **12,473 boxes**, not 11,765. The manifest's `annotate` flag
attributes 250 pages to the Label Studio route and 539 to Gemini. This estimates the
source, not the number reviewed. All image dimensions, source bytes, normalized label
round trips and pairings passed. No document ID, group, source file or identical page
image crossed splits. This does not rule out visually similar templates.

The canonical IDs are the order in `configs/labelstudio_config.xml`:
0 `header_department` (744), 1 `reference_no` (663), 2 `date` (616), 3 `subject` (703),
4 `body` (2,380), 5 `table` (361), 6 `stamp_signature` (898), 7 `distribution_list`
(701), 8 `text_line` (5,407). The example IDs in the guide are not the project's order.

The region detector uses all 675/32/52/30 pages in train/val/test/unseen. The line
detector uses only the 10/31/49/30 pass-2 pages, respectively. Its local class 0 maps
to canonical ID 8. Training on all pages jointly would treat unannotated lines on
665 training pages as negatives. Only **601 training line boxes** are available.
This is not word detection; see the [separate word plan](../docs/06_word_annotation_plan.md).

On validation photo `AJK_0063_p01`, the `date` rectangle appears blank and
`reference_no` spans a note. The [review queue](layout/field_review.json) flags
81 cases on 74 pages (64 train, 10 validation): 58 boxes with fewer than 0.2% of
pixels darker than 160/255 and 23 pairs of date/reference fields with IoU above 0.8.
These are **review candidates**, not confirmed errors. No labels were changed or
excluded. Review against originals, especially the handwritten fields, before freezing.

## Reproducing the CPU experiments

Follow the [setup and export instructions](../README.md#yolo-layout-analysis).
Local environment: Python 3.14.7, Ultralytics 8.4.249, PyTorch 2.15.0+cpu, Intel
Core i7-1355U, seed 42. Checkpoints, full training logs, crops and page images remain
local. The pretrained source was `build/yolov8n.pt`; use `yolov8n.pt` for an automatic
download if unavailable. Ultralytics can introduce variation with RAM caching.

The region checkpoint `models/layout_yolov8n/best.pt` predates this branch.
Its bytes matched `build/layout_runs/yolov8n/weights/best.pt`. The corresponding
training log records YOLOv8n, 416 px, 20 epochs, batch 8, AdamW, initial LR 0.001.
All 707 train/val labels and memberships matched the current export. All historical
images matched PIL RGB thumbnails of the originals (416 px maximum side, Lanczos)
pixel for pixel. New training uses originals with YOLO letterboxing, so it is not
a byte-for-byte recreation of that older run.

```powershell
# Only run training for new runs. Existing directories are protected.
$train = @("--weights", "build/yolov8n.pt", "--imgsz", "640", "--epochs", "30", "--batch", "4", "--device", "cpu", "--cache")
python scripts/train_layout_yolo.py lines @train --nbs 64 --name lines
python scripts/train_layout_yolo.py lines @train --nbs 4 --name lines_batch4
```

The new trainer uses ±2° rotations, 3% translation, 10% scale variation and mild
color/value changes. Flips, mosaic and mixup are off. `models/layout/<name>/` contains
`args.yaml`, `provenance.json`, `results.csv`, plots, and validation-selected `weights/best.pt`.
`--nbs` controls gradient accumulation, not the physical batch size.

## Validation methodology

The evaluator scores the same clipped, outward-rounded original-pixel boxes as the
OCR interface. Predictions are matched greedily by descending confidence, one to one
within class and page at each IoU threshold. AP uses 101 recall levels at IoU 0.50,
0.55, …, 0.95 with a prediction floor of 0.001 and a maximum of 500 detections per
model per page. mAP averages classes with support; unsupported AP is null. Precision
and recall pool counts at IoU 0.50 and the specified confidence thresholds. These
numbers need not equal the trainer's interpolated, best-F1 metrics. A line on a page
without pass-2 annotation is neither a positive nor a negative.

Region-only mAP50 fell from 45.6% to 40.4% when increasing inference size from 416 to
640 px with NMS IoU 0.7. At 416 px and confidence 0.25 the model recovered 12/13 tables
but 0/30 dates. For the first line run, changing class-aware NMS IoU from 0.7 to 0.4
at confidence 0.25 reduced duplicate line predictions from 743 to 33 and improved
line precision from 16.4% to 33.1%, with recall falling from 50.0% to 43.7%.

## Selected development run

With NMS IoU 0.4 and otherwise matched training settings, reducing `--nbs` from 64 to
4 raised line AP50 from 29.4% to **82.6%**. With just three batches per epoch, the
default accumulation meant very few optimizer updates. Both runs used the same 31
line-annotated validation pages. The chosen line model has 85.3% precision and 84.3%
recall, but AP50:95 is only 31.6%: check crop tightness before trusting OCR.

The [machine-readable report](layout/metrics/val.json) includes counts, per-class
precision, recall, AP, false-positive categories, capture breakdowns, thresholds,
checkpoint hashes and an index of example overlays in `reports/layout/errors/val/`.
The selected thresholds maximize validation micro-F1 separately for regions (0.05)
and lines (0.40), breaking ties toward higher confidence. These are not test scores.

- **All nine classes:** 32 pages, 1,887 instances, 72.8% precision, 75.4% recall,
  49.3% mAP50 and 26.3% mAP50:95. Lines account for 1,437 instances; pooled precision
  and recall therefore say little about field detection.
- **Field errors:** 26/32 headers, 14/28 subjects, 10/23 references and only 3/30
  dates matched. There were 36 false-positive dates. `AJK_0150_p01` shows a false
  distribution list over blank space. Review field boxes and negative pages before
  using layout output to populate official records.
- **Capture:** mAP50 was 49.8% on 18 photos, 52.0% on 14 scans and 56.8% on the
  overlapping subset of 10 low-resolution pages. These are small, differently composed
  samples; no digital pages occur on validation.

```powershell
# Use the existing local CPU checkpoints from the repository root.
$models = @("--regions", "models/layout_yolov8n/best.pt", "--region-size", "416", "--lines", "models/layout/lines_batch4/weights/best.pt", "--line-size", "640", "--device", "cpu", "--iou", "0.4", "--conf", "0.05", "--line-conf", "0.4")
python scripts/evaluate_layout.py @models --split val --out results/layout/check
python scripts/predict_layout.py @models data/interim/images/AJK_0150_p01.png data/interim/images/AJK_0063_p01.png --out results/layout/selected
.venv-utrnet\Scripts\python scripts/ocr_image.py data/interim/images/AJK_0150_p01.png --layout results/layout/selected/predictions/AJK_0150_p01.json --out-dir results/layout/ocr_demo
```

## OCR and evidence

`predict_layout.py` accepts multiple paths with unique stems. `AJK_1234_p02.png` maps to
document `AJK_1234`, page 2; a stem without `_pNN` is treated as a single page.
Coordinates refer to the EXIF-oriented original image, with exclusive right/bottom
edges. Each page JSON contains the source hash, detector settings, region and line
IDs, crops and confidence. A line links to all regions covering at least half its area;
the best-covered, then smallest region wins. Blocks order top to bottom and right to
left when aligned, with the same rule for rows inside blocks. Complex columns, skew,
tables and mixed English still need visual review.

`ocr_image.py --layout` verifies the source and re-crops only detected lines. The
`*_evidence.json` file retains their provenance, raw OCR and optionally corrected
text. No line boxes means no OCR crops; using the existing projection-based detector
instead requires explicitly omitting `--layout`.

The two-page smoke test produced 14 and 38 crops respectively. All 52 matched the
original page pixels. Pretrained UTRNet processed all 14 lines on `AJK_0150_p01` and
retained their page, line, detection and region IDs and coordinates. This checks the
interface, not recognition accuracy. The fine-tuned OCR weights were not installed.

## Final evaluation gate

After annotation review and validation-only model selection, run validation with
`--freeze` in a fresh output directory. Only then score each held-out split once,
with identical weights, dataset, runtime and settings:

```powershell
# Future use only. $models must contain the approved model and inference arguments.
python scripts/evaluate_layout.py @models --out results/layout/final --split val --freeze
python scripts/evaluate_layout.py @models --out results/layout/final --split test
python scripts/evaluate_layout.py @models --out results/layout/final --split test_unseen
```

The last split is the FBR issuer generalization check. Never use it to select settings.
