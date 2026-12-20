# YOLO layout validation — 20 December 2026

**Development results only.** The boxes have mixed annotation provenance. They are not
independently verified ground truth, and verified OCR text does not verify box geometry.
No layout checkpoint has been frozen or scored on `test` or `test_unseen`.

## Recommended field preset

On the same 32 validation pages, [the field preset](../configs/layout_fields.args)
raises nine-class **mAP50 from 60.9% to 62.2%** and mAP50:95 from 36.7% to 37.0%.
The target is 80% mAP50. Pooled F1 rises from 83.2% to 83.8% and is dominated by
lines. There are 10 more matches and 12 fewer false positives overall. These are
development gains on a small set used for model selection, not independent estimates.
See [full metrics](layout/fields/metrics/val.json), including per-class sweeps.

- Dates: 4 → 5 of 30 matched, false positives 8 → 12; AP50 9.8% → 10.3%.
- References: 6 → 8 of 23, false positives 17 → 11; AP50 28.0% → 28.8%.
- Stamps/signatures: 21 → 25 of 53, false positives 34 → 41; AP50 26.7% → 30.7%.
- Subjects: 9 → 15 of 28, false positives 8 → 16; AP50 42.8% → 47.1%.
- Body false positives fell from 99 to 74, at a cost of two matches. Headers
  lost one match. Line results were unchanged. Review field candidates visually;
  do not use them to fill official records automatically.

The 640 px fine-tune alone scored 53.4% **region-only** mAP50 versus 57.1% for
the previous 448/512 pair. Combining that pair with the new 640 and original
416 checkpoints reached 58.5% across the eight region classes. Each view has
one vote per cluster; region fusion uses IoU 0.50 and NMS stays at 0.55.
Line inference remains unchanged. This costs seven forward passes instead of five.
Using the validation F1 grid (`--select-confidence`), thresholds are 0.10 for
date and subject, 0.25 for reference, 0.15 for stamp/signature, 0.20 for other
regions and 0.40 for lines. These thresholds do not change ranked AP.

After the 448 px run below, train once with a fresh run name. Skip training
if the checkpoint already exists. The saved preset includes the selected thresholds.

```powershell
python scripts/train_layout_yolo.py regions --name regions_ls640 --region-source label_studio --weights models/layout/regions_ls448/weights/best.pt --imgsz 640 --batch 4 --nbs 8 --lr 0.00025 --rect --cache --device cpu --epochs 12 --patience 5
python scripts/evaluate_layout.py '@configs/layout_fields.args' --split val --out results/layout/fields_check
python scripts/predict_layout.py '@configs/layout_fields.args' data/interim/images/AJK_0150_p01.png --out results/layout/fields_demo
```

## Earlier multiscale run

On the same 32 validation pages, **nine-class mAP50 improved from 49.3% to 60.9%**.
The 80% mAP50 target is **not met**. mAP50:95 improved from 26.3% to 36.7%.
Pooled precision is 82.2%, recall 84.2% and F1 83.2% at IoU 0.5 (1,589 TP,
343 FP, 298 FN). These pooled metrics are dominated by text lines: 1,437 of the
1,887 annotated boxes. See the [full validation report](layout/multiscale/metrics/val.json)
and the [original baseline](layout/metrics/val.json).

- Fine-tuned the original 416 px region checkpoint at 448 px for 20 epochs using the
  136 training pages attributed to Label Studio. Body annotation density is 7.2 per
  page in this subset, 7.7 in validation, but only 1.4 on the 539 Gemini training
  pages. The latter were used in the original checkpoint, not in this extra pass.
  The fine-tuning filter applies to training only; no validation samples changed.
- Used weighted box fusion for 448/512 px region and 640/768/896 px line inference.
  Each resolution contributes at most one prediction per class and cluster. Coordinates
  are confidence-weighted in original pixels; missing resolutions contribute zero to
  the mean confidence. This requires five forward passes instead of two.
- At 768 px, the median ratio of annotated to predicted height for matched training
  lines was 0.861. Reducing line heights about their centers to 86% improved fused
  line AP50 from 89.6% to 91.1% at NMS IoU 0.4. Changing IoU to 0.55 brought line
  AP50 to 91.6% and overall mAP50 from 60.3% to 60.9%, with slightly lower pooled
  F1 (83.7% to 83.2%). We selected the higher mAP50. Confidence thresholds are
  0.20 for regions and 0.40 for lines, selected on validation.
- Dates remain weak (4/30 matched), as do references (6/23) and stamps/signatures
  (21/53). Compare the original before using these fields: reference and subject
  recall declined at this operating point. Ten validation date boxes and four
  reference boxes have exactly the same coordinates as a body annotation.
  Review these boxes and the existing queue with a human before more training.
  This run changed neither the source annotations nor the scoring rules.

From the repository root, with the layout environment active and the local checkpoints
present, quote the `@` argument in PowerShell:

```powershell
python scripts/predict_layout.py '@configs/layout_multiscale.args' data/interim/images/AJK_0150_p01.png --out results/layout/multiscale_demo
python scripts/evaluate_layout.py '@configs/layout_multiscale.args' --split val --out results/layout/multiscale_check
```

To reproduce the additional fine-tuning from the baseline below after dataset export:

```powershell
python scripts/train_layout_yolo.py regions --name regions_ls448 --region-source label_studio --weights models/layout_yolov8n/best.pt --imgsz 448 --batch 8 --nbs 8 --lr 0.0007 --rect --cache --device cpu --epochs 20 --patience 7
```

The [preset](../configs/layout_multiscale.args) uses local `regions_ls448` and
`lines_batch4` best checkpoints. Their hashes are in the validation report.
It is a development preset, not a test freeze. The baseline commands below remain
available for comparison. These scores measure box detection, not OCR text accuracy.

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

## Correcting field boxes

On validation, 15 of 30 dates and 10 of 23 references exactly coincide with another
semantic box, including body, table and other field boxes. Text lines are excluded
from this comparison because they legitimately nest. Scoring remains against the
original labels. Corrected validation annotations would constitute a **new benchmark**.

Run `python scripts/layout_field_review.py` from the repository root. It prepares
two local queues, ordered by number of distinct warnings, for the Label Studio
subset only. In addition to low ink and overlap, it flags duplicate semantic boxes,
multiple dates/references and more than three stamps/signatures. These checks
prioritize inspection; they do not decide which labels are wrong.

- `build/layout_review/train.json`: 136 tasks, 91 flagged, including 64 pages with
  coincident boxes.
- `build/layout_review/val.json`: 32 tasks, 21 flagged, including 17 with coincident
  boxes. Keep these in a separate review project. Never use them for training.

Use a new local Label Studio project with the repository root configured for local
file serving and [the field interface](../configs/layout_field_review.xml). Import
`train.json` and enable pre-labeling from `original-boxes`. The suggestions are
not submitted annotations. Check **all three** types against the original page,
following the [annotation guide](../docs/annotation_guide.md). Draw tight boxes for
the issue date and reference number only, remove printed titles mistaken for stamps,
and mark each missing type explicitly. Confirm `checked_all_three` only after review.
Personal data or unreadable pages require source adjudication before retraining.

Export standard **JSON** (not JSON-MIN) to `build/layout_review/human.json`.
Check it, then start a fresh run after the usual dataset export:

```powershell
python scripts/layout_field_review.py --check build/layout_review/human.json
python scripts/train_layout_yolo.py regions --region-source label_studio --train-reviews build/layout_review/human.json --name regions_reviewed --weights models/layout/regions_ls448/weights/best.pt --imgsz 640 --batch 4 --nbs 8 --lr 0.00025 --rect --device cpu --epochs 12 --patience 5
```

Only confirmed training pages replace the three field labels. Unreviewed pages
retain their labels. The trainer validates the original dataset first, writes
an isolated training copy under the new run, and records the review file hash and
accepted page IDs. No validation or held-out labels are replaced. Keep review
files and training copies local. No human corrections were used in the reported runs.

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

## Original single-scale baseline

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
