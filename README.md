# Nastaliq Document Intelligence

Turn scanned Urdu notices (Nastaliq script) into structured records. For every page, the pipeline extracts
**date, department, subject and reference number**, and links each value to its exact region in the original
image so a human can verify it.

> Course Project, Group 2. Current stage: **UTRNet-Large fine-tuned (Kaggle run 1, epoch 5) and scored on verified test**. Recommended pipeline = fine-tuned UTRNet + frozen Tesseract routing (A+B) + serial-dash rule → **test 8.2% CER / 28.7% WER**, FBR `test_unseen` **12.3% / 30.1%** (old pretrained hybrid was 13.8% CER on both). See [Fine-tuned UTRNet results](#fine-tuned-utrnet-results).

---

## Pipeline Overview

```mermaid
flowchart TD
    A["Raw Documents<br/>FBR SROs + AJK BISE Notices (684 docs)"] --> B["1. Triage (triage.py)<br/>Render 789 PNGs, tag capture type, document-level splits"]
    B --> C["2. Preprocessing & Task Creation (make_tasks.py)<br/>Privacy filtering, pass2 line selection, tasks.json"]
    C --> D["3. Annotation<br/>• 250 Label Studio / human_gold source pages<br/>• 539 Gemini Vision source pages"]
    D --> E["4. Visual QA Previews (gemini_batch_annotate.py)<br/>Color-coded bounding boxes & Urdu text overlay for all 789 pages"]
    E --> F["5. Clean Dataset Export (export_to_json.py)<br/>789 structured JSON records, outcomes.json, all_pages.jsonl"]
    F --> H["6. YOLO layout baseline<br/>Regions and text lines"]
    F -->|Annotated line crops| G["7. Line OCR<br/>UTRNet fine-tune (Kaggle) + Tesseract routing"]
    H -->|Predicted line crops| I["Evidence-linked UTRNet OCR"]
    I --> J["Field extraction + optional Gemini correction"]
    J --> K["FastAPI backend + frontend"]
```

---

## Stages in Detail

| # | Stage | Input | Output | Tool / Status |
|---|---|---|---|---|
| 1 | **Triage & Rendering** | PDFs and images in `data/raw/documents` | `data/interim/images/*.png` (789 pages), `data/interim/manifest.csv` (capture type `digital / scan / photo`, `split`, `annotate`) | `scripts/triage.py` (done) |
| 2 | **Task Creation** | `data/interim/manifest.csv`, `data/interim/review_personal_data.csv` | `data/annotations/tasks.json` (239 evaluation tasks, 120 pass2 line transcription tasks) | `scripts/make_tasks.py` (done) |
| 3 | **Annotation Setup & Guidelines** | `configs/labelstudio_config.xml`, `docs/annotation_guide.md` | Label Studio UI with 9 classes (`header_department`, `reference_no`, `date`, `subject`, `body`, `table`, `stamp_signature`, `distribution_list`, `text_line`), per-box flags, page flags | Label Studio (done) |
| 4 | **Gold Ground-Truth Annotation** | `data/annotations/tasks.json`, page images | 239 ground-truth pages with 5,407 transcribed lines (the line text later proved unreliable: 80% of verified val lines needed correction, see stage 9) | Manual verification (done) |
| 5 | **Gemini Vision Annotation Engine** | Gemini-source pages, `data/interim/images/` | `data/annotations/gemini_cache/*.json`, high-precision bounding boxes & clean Nastaliq text for 539 pages | `scripts/gemini_batch_annotate.py` (Gemini Vision API, done) |
| 6 | **Visual QA Previews** | `export.json`, original page PNGs | `data/previews/*.png` (789 visual preview images with color-coded boxes and tag labels) | `scripts/gemini_batch_annotate.py` / `draw_annotations.py` (done) |
| 7 | **Dataset Export & Validation** | `data/annotations/export.json` (789 tasks) | `data/processed/pages/*.json` (789 pages), `all_pages.jsonl`, `outcomes.json`, `report.txt` (0 unannotated) | `scripts/export_to_json.py` (done, verified) |
| 8 | **Line OCR baselines** | `data/processed/lines.tsv` + 5,407 line crops | `results/ocr/*.tsv` (UTRNet-Large w400/w800, Tesseract, pretrained hybrid) | `ocr_utrnet.py`, `ocr_tesseract.py`, `combine_ocr.py`, `postprocess_ocr.py` (done) |
| 9 | **Line-text verification** | review sheets with crop + gold + prediction | `data/annotations/verified_lines.tsv` (val 1,081 usable; test + test_unseen ~3,313 usable) | `make_review_sheet.py`, `merge_review.py` (done; 343 val b4 lines still open) |
| 10 | **UTRNet fine-tuning** | verified val lines + synthetic + public Urdu sets | `models/utrnet_ft_run1/`, frozen FT test scores | `utrnet_ft.py`, notebooks 03–05 (Kaggle run 1 done) |
| 11 | **Layout detection** | original pages + region and line annotations | YOLO pixel boxes, overlays, crops and OCR evidence | [Validation baseline](reports/layout_analysis_report.md) |
| 12 | **Field Extraction** | pages + line text | extracted fields (`date`, `department`, `subject`, `reference_no`) linked to image boxes | web pipeline done; validation field F1 scored |
| 13 | **Evaluation** | records + ground truth | CER/WER, layout precision/recall and mAP, field F1 | [project evaluation](reports/project_evaluation.md): OCR frozen; layout validation only; field F1 on `val` |

---

## Output Record Format (One per Page)

```json
{
  "page_id": "AJK_0001_p01",
  "file": "azad Kashmir\\0001_541442IMG_0066.jpg",
  "image": "data/interim/images/AJK_0001_p01.png",
  "width": 2108,
  "height": 3197,
  "source": "AJK",
  "type": "photo",
  "split": "train",
  "low_res": 0,
  "page_flags": [],
  "fields": {
    "department": {
      "region_id": "reg_1",
      "text": "آزاد جموں وکشمیر انٹر میڈیٹ و ثانوی تعلیمی بورڈ میرپور",
      "bbox": [419.1, 110.0, 1284.0, 95.9],
      "flags": []
    },
    "reference_no": {
      "region_id": "reg_3",
      "text": "8389-8400 / 2026",
      "bbox": [1380.0, 2009.0, 510.0, 71.9],
      "flags": ["handwritten"]
    },
    "date": {
      "region_id": "reg_4",
      "text": "12-11-2026",
      "bbox": [937.0, 2006.1, 350.0, 68.1],
      "flags": ["handwritten"]
    },
    "subject": {
      "region_id": "reg_2",
      "text": "پریس ریلیز!",
      "bbox": [1621.1, 220.0, 298.1, 117.0],
      "flags": ["implicit_subject"]
    }
  },
  "regions": [ ... ]
}
```

---

## Dataset Splits & Sources

The raw documents are stored in `data/raw/documents/`:

| Folder | Content | Count | Type |
|---|---|---|---|
| `data/raw/documents/azad Kashmir` | Notices & press releases of AJK BISE Mirpur (2010–2026) | 672 files (759 pages) | Scans, phone photos, CamScanner, WhatsApp images |
| `data/raw/documents/FBR` | Official Urdu SROs of the Federal Board of Revenue | 12 files (30 pages) | Clean digital-born PDFs |

### Split Breakdown (Assigned at Document Level)

| Split | Pages | Content | Purpose |
|---|---|---|---|
| `train` | 675 | Older AJK BISE documents | Layout detection and OCR model training |
| `test` | 52 | Newest AJK BISE documents (all capture types represented) | Final benchmark evaluation |
| `val` | 32 | Mid-era AJK BISE documents | Hyperparameter tuning and validation |
| `test_unseen` | 30 | FBR SRO documents | Generalization test on an unseen authority |
| **Total** | **789** | Complete combined dataset | **100% Annotated** |

---

## Annotation Statistics (All 789 Pages)

From official validation report (`data/processed/report.txt`):

- **Total Annotated Pages:** 789 / 789 (100%)
- **Pages Not Annotated Yet:** 0
- **Total Annotated Region Boxes:** 12,473 boxes
  - `header_department`: 744 boxes
  - `subject`: 703 boxes
  - `reference_no`: 663 boxes
  - `date`: 616 boxes
  - `table`: 361 boxes
  - `stamp_signature`: 898 boxes
  - `distribution_list`: 701 boxes
  - `body`: 2,380 boxes
  - `text_line`: 5,407 lines

## Exploratory Data Analysis

The current dataset summary and 14 charts are in [`data/eda/`](data/eda/). The full numeric report is [`eda_summary.txt`](data/eda/eda_summary.txt).

| EDA measure | Result |
|---|---|
| Documents / rendered pages | 684 documents / 789 pages |
| Annotation boxes (current processed export) | 12,473 |
| Source pages | AJK: 759; FBR: 30 |
| Split | Train: 675; validation: 32; test: 52; unseen test: 30 |
| Capture type | Photo: 409; scan: 350; digital: 30 |
| Low-resolution pages | 202 (25.6%) |
| Field presence | Date: 611 (77.4%); department: 737 (93.4%); subject: 693 (87.8%); reference number: 654 (82.9%) |
| Annotation source | Human/Label Studio: 250; Gemini Vision: 539 |
| Files flagged for personal-data review | 44 of 684 (6.4%), based on filenames; not confirmed personal data |

The 239-page figure elsewhere in this README is the verified gold-task count; 250 is the EDA's human/Label Studio source attribution.

Charts: [split](data/eda/01_split_distribution.png), [capture type](data/eda/02_capture_type.png), [low resolution](data/eda/04_low_res.png), [field presence](data/eda/06_field_presence.png), [label distribution](data/eda/08_label_distribution.png), [boxes per page](data/eda/09_boxes_per_page.png), [annotation source](data/eda/13_annotation_source.png), [personal-data review candidates](data/eda/14_personal_data_review.png).

### Visual Preview Color-Coding
All 789 preview images in `data/previews/` follow standardized color coding:
- 🔵 **DEPT** (`header_department`): Blue
- 🔴 **REF#** (`reference_no`): Red
- 🟢 **DATE** (`date`): Green
- 🟠 **SUBJ** (`subject`): Orange
- 🟣 **TABLE** (`table`): Purple
- 🩵 **STAMP** (`stamp_signature`): Teal
- 🩷 **DIST** (`distribution_list`): Mauve
- ⬜ **BODY** (`body`): Gray
- 🟦 **LINE** (`text_line`): Slate Blue

---

## Repository Layout

```
.
├── .gitignore
├── README.md
├── PROJECT_DOCUMENTATION.md          # Comprehensive technical report
├── requirements.txt                  # Python dependencies
├── configs/
│   └── labelstudio_config.xml        # Label Studio UI (9 classes, per-box & page flags)
├── docs/                             # Walkthrough, scripts ref, plans, progress log, architecture
│   ├── 01_project_walkthrough.md … 10_architecture_and_history.md
│   ├── 05_progress_log.md            # Rules, phase table, dated log (source of truth for status)
│   ├── 09_utrnet_finetuning_plan.md   # Fine-tune settings, data mix, how to run
│   └── annotation_guide.md           # Team annotation guidelines (Urdu / Roman Urdu)
├── notebooks/                        # 01 aligner, 02 TrOCR, 03–05 UTRNet Colab/Kaggle/final test
├── pipeline/                         # Attached layout → OCR → LLM → field extraction
├── backend/                          # FastAPI app that serves /api and the frontend
├── frontend/                         # Browser UI for upload, overlay and extracted fields
├── scripts/                          # Pipeline code, run from the repo root
│   ├── paths.py                      # Single source of truth for all data paths
│   ├── download_ajkbise.py           # 0. Scrape AJK BISE notices
│   ├── triage.py                     # 1. Render pages, tag capture type, split by document
│   ├── make_tasks.py                 # 2. manifest -> Label Studio tasks.json
│   ├── gemini_batch_annotate.py      # 3. Gemini Vision API batch annotation & preview engine
│   ├── draw_annotations.py           # Visual QA preview generator
│   ├── export_to_json.py             # 4. Validate export -> clean per-page JSON dataset (+ --crops line crops)
│   ├── ocr_utrnet.py                 # 5. Pretrained UTRNet-Large line OCR (--per-line-seed, --resume)
│   ├── ocr_tesseract.py              # 5. Tesseract 5 line OCR (urd+eng / eng)
│   ├── postprocess_ocr.py            # 5. Fix reversed digit groups in UTRNet date / number lines
│   ├── combine_ocr.py                # 5. Hybrid: Tesseract for lines where UTRNet reads no Urdu
│   ├── utrnet_ft.py                  # 5b. Fine-tune UTRNet-Large (own + synth + public mix)
│   ├── serial_dash_rule.py           # 5b. Map leading N- → N۔ (val label convention)
│   ├── route_ft_tesseract.py         # 5b. Optional English-only routing for FT predictions
│   ├── ocr_image.py                  # 5b. One-page OCR demo (FT weights by default)
│   ├── run_pipeline.py               # Attached layout → OCR → LLM → fields CLI
│   ├── run_app.py                    # FastAPI backend + frontend
│   ├── test_pipeline_app.py          # Field extraction, API and evaluation checks
│   ├── eval_fields.py                # Validation field F1 against processed page records
│   ├── eval_capture.py               # Frozen OCR CER/WER by capture type and resolution
│   ├── eval_ocr.py                   # 6. CER / WER / NED with breakdowns, suspect-reference filter
│   ├── test_eval_ocr.py              # 6. 15 checks of the metrics and rules
│   ├── make_review_sheet.py          # 7. Excel sheets for human verification of line text
│   └── merge_review.py               # 7. Merge reviews -> verified_lines.tsv + reviewer agreement
├── models/utrnet_ft_run1/            # Fine-tune history/plot (best.pt git-ignored)
├── results/ocr/                      # Predictions (*.tsv), run summaries (*.json), reports (*.report.md)
├── third_party/                      # Git-ignored: UTRNet code + weights, Tesseract tessdata
├── data/
│   ├── raw/                          # Immutable source data
│   │   ├── documents/
│   │   │   ├── azad Kashmir/         # 672 AJK BISE notices
│   │   │   └── FBR/                  # 12 FBR Urdu SROs
│   │   ├── ajkbise_manifest.csv      # Source URLs and dates
│   │   └── scrape_failed.csv         # Scraper failure log
│   ├── interim/                      # Triage output
│   │   ├── images/                   # 789 rendered page PNGs
│   │   ├── manifest.csv              # Splits, capture types, resolution
│   │   └── review_personal_data.csv  # Student privacy review list
│   ├── annotations/
│   │   ├── tasks.json                # 239 Label Studio import tasks
│   │   ├── export.json               # 789 tasks (Gold + Gemini Vision)
│   │   ├── export_full.json          # Complete 789-task archive
│   │   ├── verified_lines.tsv        # Human-verified val line text (status, reviewer, provenance)
│   │   ├── review_agreement.json     # Inter-reviewer agreement on double-reviewed lines
│   │   ├── review_conflicts.tsv      # Double-reviewed lines where reviewers disagree
│   │   └── gemini_cache/             # Generated Gemini Vision response cache (ignored)
│   ├── processed/                    # Clean, model-ready dataset
│   │   ├── pages/                    # 789 per-page JSON records
│   │   ├── all_pages.jsonl           # 789 records, one per line
│   │   ├── outcomes.json             # 789 records as one JSON array
│   │   ├── report.txt                # Validation summary (0 unannotated)
│   │   ├── lines.tsv                 # 5,407 text lines: crop, split, type, region_id, bbox, text
│   │   └── lines/                    # Git-ignored line crops (rebuild with export_to_json.py --crops)
│   ├── review/                       # Reviewed val sheets b1–b3 (.xlsx) + manifest
│   └── previews/                     # 789 annotation overlay PNGs for visual QA
└── build/                            # Optional, git-ignored packaging output
```

---

## Setup & Running

```powershell
# 1. Clone & create virtual environment
git clone https://github.com/AleenaAhmed007/Nastaliq-Document-Intelligence.git
cd Nastaliq-Document-Intelligence
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Triage raw documents into page images
python scripts/triage.py

# 3. Run Gemini Vision Batch Annotation & Preview Pipeline
$env:GEMINI_API_KEY="your_api_key_here"
python scripts/gemini_batch_annotate.py

# 4. Export & validate final dataset
python scripts/export_to_json.py --export data/annotations/export.json --out data/processed --doc-root .

# 5. Check validation report
Get-Content data/processed/report.txt
```

---

## Web app: full pipeline, API and frontend

The attached pipeline runs layout, line OCR, optional Gemini correction and field
extraction on one page, then serves the result through a FastAPI backend and a
browser UI.

### Windows setup

The web app is on `cursor/nastaliq-website-7787`. The fine-tuned UTRNet-Large
checkpoint is stored with Git LFS on `cleanup-archive-old-utrnet`; it is not
part of the app branch.

From a new clone, install Git LFS and the two branches, then copy the downloaded
checkpoint into the app branch:

```powershell
git clone https://github.com/AleenaAhmed007/Nastaliq-Document-Intelligence.git
cd Nastaliq-Document-Intelligence

git lfs install
git fetch origin cleanup-archive-old-utrnet cursor/nastaliq-website-7787

# Download the actual 181 MB checkpoint (not just a Git LFS pointer).
git switch cleanup-archive-old-utrnet
git lfs pull
Copy-Item models\utrnet_ft_run1\best.pt ..\nastaliq-ft-best.pt

# Switch back to the web app and put the checkpoint in its expected location.
git switch cursor/nastaliq-website-7787
New-Item -ItemType Directory -Force models\utrnet_ft_run1 | Out-Null
Copy-Item ..\nastaliq-ft-best.pt models\utrnet_ft_run1\best.pt
Remove-Item ..\nastaliq-ft-best.pt
```

If Git switches to the remote branches correctly, `git switch cleanup-archive-old-utrnet`
should report that it is tracking `origin/cleanup-archive-old-utrnet`. If Git
does not create the local branch, use
`git switch -c cleanup-archive-old-utrnet --track origin/cleanup-archive-old-utrnet`
and the equivalent command for the app branch.

Install Tesseract and make it visible to the app:

```powershell
winget install -e --id UB-Mannheim.TesseractOCR
```

Close and reopen PowerShell/VS Code, then find the executable. It is commonly
under `C:\Program Files\Tesseract-OCR`, but an installer or winget configuration
may place it elsewhere:

```powershell
Get-Command tesseract
tesseract --version
tesseract --list-langs
```

If `tesseract` is not found, add the directory containing `tesseract.exe` to
the user `PATH`, restart the terminal, and verify again. The app detects
Tesseract through `PATH`, and all OCR scripts need the command to be visible.
The Urdu model may not be included by the installer. Download `eng` and `urd`
into the installed `tessdata` directory (overwriting `eng` if present), then set
`TESSDATA_PREFIX` to that directory:

```powershell
$tessDir = Split-Path (Get-Command tesseract).Source
$tessData = Join-Path $tessDir "tessdata"

curl.exe -L --fail `
  "https://github.com/tesseract-ocr/tessdata_best/raw/4.1.0/eng.traineddata" `
  -o (Join-Path $tessData "eng.traineddata")
curl.exe -L --fail `
  "https://github.com/tesseract-ocr/tessdata_best/raw/4.1.0/urd.traineddata" `
  -o (Join-Path $tessData "urd.traineddata")

[Environment]::SetEnvironmentVariable("TESSDATA_PREFIX", $tessData, "User")
$env:TESSDATA_PREFIX = $tessData
tesseract --list-langs
```

The language list must contain both `eng` and `urd`.

Restore the UTRNet source code and charset (the fine-tuned checkpoint is loaded
by the app; a separate pretrained UTRNet weight is not required):

```powershell
git clone --depth 1 `
  https://github.com/abdur75648/UTRNet-High-Resolution-Urdu-Text-Recognition.git `
  third_party\UTRNet

Test-Path third_party\UTRNet\UrduGlyphs.txt
Test-Path third_party\UTRNet\model.py
```

Create the app environment and install dependencies:

```powershell
py -m venv .venv-app
& .\.venv-app\Scripts\python.exe -m pip install --upgrade pip
& .\.venv-app\Scripts\python.exe -m pip install -r requirements-app.txt
```

Start the app:

```powershell
$tessDir = Split-Path (Get-Command tesseract).Source
$env:Path = $tessDir + ";" + $env:Path
$env:TESSDATA_PREFIX = Join-Path $tessDir "tessdata"
& .\.venv-app\Scripts\python.exe scripts\run_app.py --host 127.0.0.1 --port 8002
```

Open `http://127.0.0.1:8002` and check
`http://127.0.0.1:8002/api/health`. A working fine-tuned OCR setup reports
`ocr: "utrnet+tesseract"`, `utrnet_weights: "fine-tuned"`, and
`tesseract: true`. `ocr: "unavailable"` means Tesseract or the UTRNet assets
are missing or not visible to the process.

Open `http://127.0.0.1:8002`. Home, Services, How it works and About are public.
Log in at `/login` and create an account at `/signup`.
**View sample** opens the saved YOLO/pretrained UTRNet result for the public
`AJK_0150_p01` notice. The illustrated letter on the home page is not a prediction.
About → View project evaluation shows the [research benchmarks](reports/project_evaluation.md).

1. Choose **Get started** to create a local account (name, email, password of
   at least eight characters), or **Log in**. No third-party sign-in is needed.
2. Upload a **public** image or PDF (20 MiB maximum, first page only, up to
   25 megapixels and 16,000 pixels per side after rendering), or select a
   sample to run again. Never upload private identity documents. Enabling the
   optional correction sends OCR text to Gemini.
3. Choose **Analyze document**. Reopen a job from **Recent documents**.
   Inspect the original or layout overlay, select fields or lines to highlight
   their source, and check the readings before using them. **Full text** lets
   you edit a local copy and export TXT. JSON preserves the model output,
   including source boxes. Text edits are not saved on the server.

Run one server process. Accounts, session digests and job ownership are stored
in `results/app/app.sqlite3`; files and results persist under `results/app/`
until removed by the operator. Keep this ignored directory private. Sessions
expire after seven days or on logout. Completed jobs survive a restart;
interrupted jobs must be submitted again. Legacy anonymous jobs are not
assigned to any account. Use HTTPS for any non-local access.

The same run is available from the command line:

```powershell
python scripts/run_pipeline.py data/interim/images/AJK_0150_p01.png --out results/app/demo
python -m pytest -q scripts/test_pipeline_app.py scripts/test_accounts.py scripts/test_layout.py
```

The four YOLO checkpoints for the [field preset](configs/layout_fields.args)
are included. Restart the app after updating weights and check that
`/api/health` reports `engines.layout` as `yolo`. If the checkpoints are
missing, the app falls back to line projection and OCR heuristics.
UTRNet is used when `models/utrnet_ft_run1/best.pt` or the pretrained
`third_party/UTRNet` weights are present; otherwise Tesseract `urd+eng` reads
the lines. Gemini correction stays optional and needs `GEMINI_API_KEY`.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login` | JSON credentials; sets an HTTP-only session cookie |
| GET | `/api/auth/me` | Current user or `null` in the `user` property |
| POST | `/api/auth/logout` | Revoke this session |
| GET | `/api/health` | Which layout, OCR and LLM engines are loaded |
| GET | `/api/samples` | Validation demo pages |
| POST | `/api/analyze` | Upload a page or `sample_id`; optional `use_llm` |
| GET | `/api/jobs` | Latest 50 jobs for the signed-in user |
| GET | `/api/jobs/{id}` | Job progress and, when finished, the structured record |
| GET | `/api/jobs/{id}/page`, `/api/jobs/{id}/result` | Rendered page and structured JSON |
| GET | `/api/jobs/{id}/overlay` | Page image with detected boxes |
| GET | `/api/evaluation` | CER/WER, layout mAP, field F1, LLM fix/introduce counts, capture comparison |

All analysis and job routes require the session cookie. The UI only requests
data from the same origin. Fonts and icons are served locally; licenses for
DM Sans, Newsreader, Noto Nastaliq Urdu and Lucide are in `frontend/assets/`.

Reproduce the brief metrics:

```powershell
python scripts/eval_fields.py --split val --run --out results/fields/yolo_val
python scripts/eval_fields.py --split val --pred-dir results/fields/yolo_val/pages --out results/fields/val
python scripts/eval_capture.py
```

Use a fresh run directory after changing weights. The second command scores
saved predictions without rerunning OCR and updates the API's validation report.
The combined report is [`reports/project_evaluation.md`](reports/project_evaluation.md).

## YOLO layout analysis


The [field preset](configs/layout_fields.args) reaches **62.2% mAP50** and
**83.8% pooled F1** on 32 validation pages. Text lines dominate pooled F1.
The target of 80% mAP50 across nine classes is still open. The faster
[multiscale preset](configs/layout_multiscale.args) reaches 60.9% mAP50.

With the layout environment and four included checkpoints
([training and validation details](reports/layout_analysis_report.md)):

```powershell
python scripts/predict_layout.py '@configs/layout_fields.args' data/interim/images/AJK_0150_p01.png
python scripts/evaluate_layout.py '@configs/layout_fields.args' --split val --out results/layout/fields_check
```

Dates, reference numbers and signatures still require human review. Run
`python scripts/layout_field_review.py` to prepare local Label Studio tasks.
Follow the [field correction workflow](reports/layout_analysis_report.md#correcting-field-boxes)
to train on reviewed copies without changing validation labels.

### Setup and training from scratch

Run from the repository root in an isolated Python 3.11+ environment. The eight semantic
classes use every page. Only 10 training pages have `text_line` boxes, so a second detector
uses just the line-annotated subset. Neither checkpoint detects words.

```powershell
python -m venv build/layout-env
.\build\layout-env\Scripts\Activate.ps1
python -m pip install -r requirements-layout.txt
python scripts/export_layout_annotations.py
python scripts/validate_layout_dataset.py --overlays results/layout/annotations --review results/layout/field_review.json
python scripts/test_layout.py

# Train from pretrained YOLOv8n (downloaded on first use). Adjust batch/size to fit memory.
python scripts/train_layout_yolo.py regions
python scripts/train_layout_yolo.py lines
$models = @("--regions", "models/layout/regions/weights/best.pt", "--lines", "models/layout/lines/weights/best.pt")
python scripts/evaluate_layout.py @models --split val --select-confidence
$settings = (Get-Content results/layout/metrics/val.json -Raw | ConvertFrom-Json).settings
python scripts/predict_layout.py @models --conf $settings.conf --line-conf $settings.line_conf data/interim/images/AJK_0150_p01.png
```

Omit `--lines` for region-only inference. JSON, crops and previews go under `results/layout/`.
To recognize detected lines, use the UTRNet environment described below:

```powershell
.venv-utrnet\Scripts\python scripts/ocr_image.py data/interim/images/AJK_0150_p01.png --layout results/layout/predictions/AJK_0150_p01.json --out-dir results/layout/ocr_demo
```

See the [layout report](reports/layout_analysis_report.md) for the **local CPU checkpoint paths**,
validation results, label issues, and the required freeze before held-out evaluation.

## OCR baseline: UTRNet

[UTRNet](https://github.com/abdur75648/UTRNet-High-Resolution-Urdu-Text-Recognition) (ICDAR 2023, HRNet + DBiLSTM + CTC)
runs in its own venv so its dependencies stay out of the main environment. Code and weights are CC BY-NC-SA 4.0
(non-commercial research use only). `third_party/` and `.venv-utrnet/` are git-ignored.

```powershell
# one-time setup (CPU is enough for inference)
git clone --depth 1 https://github.com/abdur75648/UTRNet-High-Resolution-Urdu-Text-Recognition.git third_party/UTRNet
py -3.13 -m venv .venv-utrnet
.venv-utrnet\Scripts\python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv-utrnet\Scripts\python -m pip install numpy pillow gdown opencv-python
.venv-utrnet\Scripts\python -m gdown 1xXG7vsSePBw4vtapIEdPWEZ-qrbR9Q9K -O third_party/UTRNet/saved_models/UTRNet-Large/best_norm_ED.pth

# line crops -> data/processed/lines.tsv + lines/*.png
python scripts/export_to_json.py --export data/annotations/export.json --out data/processed --doc-root . --crops

# predict (writes results/ocr/<name>.tsv), then score against the text_line transcriptions
.venv-utrnet\Scripts\python scripts/ocr_utrnet.py --split val --sample 30
python scripts/eval_ocr.py results/ocr/utrnet_large_w400_val_n30.tsv
```

Setup notes: `.venv-utrnet` only works on the machine that created it. Rebuild it on another PC with the commands
above (Python 3.14 + `torch==2.15.0` CPU works too). If the Google Drive download stops part-way, rerun gdown
with `--continue`. The weights file is 189,581,533 bytes. If a crop in `data/processed/lines/` will not open
(seen once: 208 files of random bytes on one disk), rebuild the crops into a temporary folder with
`export_to_json.py --crops --out <tmp>`, check that the readable crops are byte-identical, then copy over only
the broken ones.

**UTRNet's predictions are random.** At test time it averages 5 passes with random "temporal dropout" masks
drawn from `np.random`, one mask per batch. A line's prediction therefore depends on its batch, the run order
and `--resume`. Two width-400 runs agreed on only 10 of 30 lines (differences of 1–2 characters). Comparing
settings line by line, e.g. width 400 vs 800, needs `--per-line-seed`. It runs with batch 1 at the same speed
on CPU and reseeds from the crop name before each line, so a prediction depends only on (crop, seed, width).
Resume, rerun and batch size give identical output (checked 30/30). These runs are written as `..._det.tsv`:

```powershell
.venv-utrnet\Scripts\python scripts/ocr_utrnet.py --split val --imgW 400 --per-line-seed --resume
.venv-utrnet\Scripts\python scripts/ocr_utrnet.py --split val --imgW 800 --per-line-seed --resume
python scripts/eval_ocr.py results/ocr/utrnet_large_w400_val_det.tsv results/ocr/utrnet_large_w800_val_det.tsv --out results/ocr/compare_w400_w800_val_det.report.md
```

### Second OCR system: Tesseract

Tesseract 5 runs on the same crops (`--psm 7`, a single text line) and writes the same TSV format, so
`eval_ocr.py` compares it with UTRNet line for line. It is deterministic. The Urdu and English models come
from `tessdata_best` 4.1.0 and are kept in git-ignored `third_party/tessdata`:

```powershell
winget install UB-Mannheim.TesseractOCR
mkdir third_party\tessdata
curl.exe -L -o third_party/tessdata/urd.traineddata https://github.com/tesseract-ocr/tessdata_best/raw/4.1.0/urd.traineddata
curl.exe -L -o third_party/tessdata/eng.traineddata https://github.com/tesseract-ocr/tessdata_best/raw/4.1.0/eng.traineddata
python scripts/ocr_tesseract.py --split val --lang urd+eng --tessdata third_party/tessdata
python scripts/ocr_tesseract.py --split val --lang eng --tessdata third_party/tessdata
```

The two engines complement each other. UTRNet wins on Urdu, Tesseract `eng` on digits and English.
`combine_ocr.py` sends a line to Tesseract `eng` when (A) UTRNet's prediction has no Urdu letter, or (B)
Tesseract's mean word confidence is at least 70 and it read a Latin letter or digit. The rule uses only the
predictions, never the reference text, and records the choice in the `source` and `why` columns. `ocr_tesseract.py`
writes the confidence in a `conf` column. Rule B was added and frozen after tuning on verified val only. Rule A alone
missed English list markers like `(iii)`, which UTRNet reads as Urdu letters (`(تتن)`). The frozen configuration
is in [`results/ocr/frozen_config.json`](results/ocr/frozen_config.json).

```powershell
cd scripts
python combine_ocr.py ../results/ocr/utrnet_large_w800_val_det.tsv ../results/ocr/tesseract_eng_val.tsv --out ../results/ocr/hybrid_final_val.tsv
```

The older `hybrid_utrnet_w{400,800}_tesseract_eng_val.tsv` files are rule-A-only outputs, kept for comparison.

Ordering caveat: on lines without Urdu, Tesseract writes left-to-right visual order (`-5`), while the review
rules ask for right-to-left reading order (`5-`). Until verified text exists, compare engines on dates and
numbers by digit content, not by where the marks sit.

`eval_ocr.py` reports CER, CER without spaces, WER, NED and exact match, broken down by split, capture type,
line category (`urdu` / `num_latin` / `hw_field`), content and aspect ratio. It also lists the top character confusions and
the worst lines. Any other OCR system can be compared by writing a TSV with `crop` and `pred` columns.

Lines whose reference cannot be a real transcription (Japanese / Chinese characters hallucinated by the
annotation model, or a long row of punctuation given for a full sentence) are left out of scoring and listed
at the end of the report for reviewers to fix. Pass `--keep-suspect` to score them anyway.

UTRNet reads right to left, so on lines with only digits and punctuation it emits a date's digit groups in
reverse (`10-12-2021` comes out as `2021-12-10`). `postprocess_ocr.py` puts them back in logical order,
deciding from the prediction only, and keeps the raw file. It leaves list markers as UTRNet emits them
(`5-` for a printed `-5`), because that is the reading order the review rules ask for:

```powershell
python scripts/postprocess_ocr.py results/ocr/utrnet_large_w400_val.tsv --out results/ocr/utrnet_large_w400_val_pp.tsv
python scripts/eval_ocr.py results/ocr/utrnet_large_w400_val.tsv results/ocr/utrnet_large_w400_val_pp.tsv --out results/ocr/utrnet_large_w400_val_pp.report.md
python scripts/test_eval_ocr.py      # needs only requirements.txt (openpyxl, pillow); not the UTRNet venv
```

On val, postprocessing changes 12 predictions: 9 lines get better and 3 get worse against the original gold
(dates that were already misread), and overall CER is unchanged (23.2%). An earlier version (commit
`b93a362`) also moved list markers to the front (`5-` → `-5`) and seemed to cut digit-only CER from 76% to
62%. Almost all of that came from matching the original gold's marker order, which the review treats as wrong,
so it was withdrawn. Marker order can only be scored fairly against verified text. Postprocessing fixes
output order only, not UTRNet's recognition. Both reports are kept: `utrnet_large_w400_val.report.md` (raw) and `..._pp.report.md`.
The reordering is not always right (the 3 worse lines), and it was only tested on lines with no letters.
Don't extend it to mixed Urdu / English / digit lines without separate evidence.

When reporting, keep three numbers apart: raw UTRNet (the pretrained model as it is), UTRNet + postprocessing
(plus fixed rule-based order corrections), and the `--verified` evaluation (against human-checked text).

### Results before verification (val, preliminary)

These were the first numbers, kept for comparison. They are superseded by
[Results on human-verified val](#results-on-human-verified-val). All 1,437 val lines, scored against the
**original, unverified** line text. 5 lines with a clearly invalid
reference are excluded, so 1,432 lines are scored. Full tables: `results/ocr/compare_engines_val.report.md` and
`results/ocr/compare_w400_w800_val_det.report.md`.

| System | Overall CER | Printed Urdu (960) | Numbers / English (367) |
|---|---|---|---|
| UTRNet-Large, width 400 | 23.2% | 21.6% | 77.8% |
| UTRNet-Large, width 800 | 21.3% | 19.7% | 78.0% |
| Tesseract `urd+eng` | 70.7% | 72.5% | 36.4% |
| Tesseract `eng` | 89.5% | 91.8% | 26.7% |
| **Hybrid: UTRNet w800 + Tesseract `eng`** | **20.4%** | **19.7%** | **45.4%** |

- **Width 800 helps only lines that width 400 squeezes.** On printed Urdu lines with width/height > 25, CER
  falls by 4.6 points (95% CI −5.1 to −4.1, page-level bootstrap; 97 of 102 lines better, 3 worse); for 12.5–25
  it falls by 1.7. Lines that fit in 400 px are unchanged (−0.04, CI includes 0). Both widths were run with
  `--per-line-seed`, so the comparison is on identical lines with identical random masks.
- **The engines complement each other.** UTRNet is far better on Nastaliq; Tesseract `eng` is far better on
  digits and English, where UTRNet often turns Latin text into Urdu-like shapes.
- **Why UTRNet fails on numbers/English lines:** wrong reference text (20% of that category's errors before
  the suspect filter), right-to-left ordering of marks and digit groups, and real misreading of English and
  small printed dates. Digits inside Urdu lines are also only about 53% correct.
- **The reference text is unreliable.** The printed header is misspelled in the gold, 9 lines contain Japanese
  text for Urdu images, and list markers are typed in the wrong order. These numbers are therefore not yet true
  accuracy. The human review comes next.

### Verifying the line gold (do this before reporting CER)

The existing `text_line` transcriptions contain many machine-OCR errors. For example, the fixed printed
header is transcribed as `بورذ`, `میذینث`, `جمول` and `وٹانوی`, and `تشمیر` appears 94 times. CER against them
mixes model errors with gold errors. The original gold and raw predictions are never edited. Verified text is
stored separately:

```powershell
# 1. one Excel file per reviewer (crop image + original gold + UTRNet prediction + columns to fill);
#    80 random lines go to two reviewers each, to measure inter-reviewer agreement
python scripts/make_review_sheet.py --pred results/ocr/utrnet_large_w400_val.tsv --split val --batches 4 --overlap 80
#    -> data/review/val_review_b1.xlsx ... b4.xlsx + val_review_manifest.json (dataset version, file assignment)

# 2. reviewers set status (gold_ok / utrnet_ok / corrected / exclude / illegible), verified_text, reviewer

# 3. collect all sheets (safe to rerun at any time; shows progress per file)
python scripts/merge_review.py
#    -> data/annotations/verified_lines.tsv    final text + status, reviewers, sheet date, lines.tsv version
#    -> data/annotations/review_agreement.json agreement %, keep/drop kappa, inter-reviewer CER
#    -> data/annotations/review_conflicts.tsv  double-reviewed lines where reviewers disagree

# 3b. adjudicate conflicts: a third person fills this sheet; files named *adjudication* override
python scripts/make_review_sheet.py --pred results/ocr/utrnet_large_w400_val.tsv --split val --only data/annotations/review_conflicts.tsv --name val_adjudication --batches 1

# 4. score against verified text only
python scripts/eval_ocr.py results/ocr/utrnet_large_w400_val.tsv --verified data/annotations/verified_lines.tsv
```

With `--verified`, the report has two parts:
- **A review coverage table.** It counts every line of the split as one of: verified (`gold_ok` / `utrnet_ok` /
  `corrected`), excluded, illegible, conflict or unreviewed. Hard lines therefore can't disappear silently.
- **An `original_gold` row next to each OCR system.** This is the original annotation scored against the verified
  text (Evaluation A, annotation error rate). The other rows are OCR error rates (Evaluation B).

All systems are scored on exactly the same lines, and the line count is printed.

Every line in the evaluation set must be reviewed, not only the high-disagreement ones. Verifying only the lines
where UTRNet disagrees with the gold would bias the comparison in UTRNet's favour against the other OCR systems.
Keep `test` and `test_unseen` locked: do not run or inspect models on them until preprocessing, input width and
model choices are final on `val`.

#### Review outcome (val)

| Batch | Lines | Used | Notes |
|---|---|---|---|
| b1, b2 | 372 + 381 | yes | reviewer: toqir dar |
| b3 | 379 | yes | reviewer recorded only as "Reviewer" |
| b4 | 385 | **no** | 316 of 358 "corrected" rows were UTRNet's output copied unchecked (e.g. `۹۹۔` for `11۔`, `(6660)` for `(IBCC)`); kept out of the repo |

Result (`data/annotations/verified_lines.tsv`): **1,067 usable verified lines** (172 `gold_ok`, 74 `utrnet_ok`,
821 `corrected`), 12 excluded / illegible, **15 unresolved conflicts** (not scored) and 343 unreviewed b4 lines.
Of the 38 lines reviewed by two people, 60.5% match exactly and the inter-reviewer CER is 2.3%.

### Results on human-verified val

1,067 human-verified val lines; every system is scored on exactly the same lines. Full report:
[`results/ocr/final_val_verified.report.md`](results/ocr/final_val_verified.report.md).

```powershell
python scripts/eval_ocr.py results/ocr/utrnet_large_w400_val_det.tsv results/ocr/utrnet_large_w800_val_det.tsv results/ocr/tesseract_urd-eng_val.tsv results/ocr/tesseract_eng_val.tsv results/ocr/hybrid_utrnet_w400_tesseract_eng_val.tsv results/ocr/hybrid_utrnet_w800_tesseract_eng_val.tsv results/ocr/hybrid_final_val.tsv --verified data/annotations/verified_lines.tsv --out results/ocr/final_val_verified.report.md
```

| System | CER | WER | Exact lines |
|---|---|---|---|
| UTRNet-Large, width 400 | 17.7% | 64.5% | 13.7% |
| UTRNet-Large, width 800 | 15.2% | 54.5% | 13.6% |
| Tesseract `urd+eng` | 70.6% | 95.6% | 7.8% |
| Tesseract `eng` | 89.9% | 100.0% | 8.0% |
| Hybrid w800, rule A only | 14.8% | 54.1% | 17.4% |
| **Final hybrid (frozen): UTRNet w800 + Tesseract `eng`, rules A + B** | **14.5%** | **53.8%** | **18.1%** |
| *Original gold (annotation error rate)* | *16.2%* | *52.4%* | *19.6%* |

CER by line content:

| Content | Lines | UTRNet w800 | Hybrid rule A | **Final hybrid** | Tesseract `eng` | Original gold |
|---|---|---|---|---|---|---|
| Urdu only | 430 | **10.4%** | 10.4% | 10.4% | 93.7% | 15.6% |
| Urdu + digits | 267 | 14.7% | 14.5% | 14.5% | 90.1% | 17.2% |
| Urdu + English | 100 | 19.7% | 19.7% | 19.7% | 88.9% | 15.2% |
| Digits only | 218 | 59.9% | 40.0% | 40.0% | **37.5%** | 30.6% |
| English only | 51 | 80.6% | 70.1% | 42.3% | **22.9%** | 2.5% |

UTRNet-Large CER by line width/height (all verified lines):

| Width / height | Lines | Width 400 | Width 800 |
|---|---|---|---|
| ≤ 12.5 (fits 400 px) | 712 | 21.6% | 21.4% |
| 12.5–25 | 276 | 16.2% | 13.7% |
| > 25 | 79 | 16.3% | **10.9%** |

Findings:
- **The original line annotation was unreliable.** Reviewers changed the text of 858 of 1,067 lines (80%); the
  original gold has 16.2% CER against the verified text and is exactly right on only 19.6% of lines.
- **UTRNet-Large reads printed Nastaliq well:** 10.4% CER on Urdu-only lines and 15.2% overall at width 800.
  Measured against the unverified gold, the same model seemed to have 21.3%; most of the difference was gold error.
- **Width 800 is the better setting.** It removes the squeezing of long lines (16.3% → 10.9% on lines wider than
  25:1) and leaves lines that fit in 400 px unchanged.
- **Digits and English need Tesseract.** UTRNet scores 60–81% CER on digit-only and English-only lines, Tesseract
  `eng` 23–38%. Routing on UTRNet's output alone (rule A) still sent most English-only lines to UTRNet (70.1%).
  Adding Tesseract's confidence (rule B) brings English-only lines to 42.3% and leaves every Urdu group unchanged,
  so the final hybrid is the best system (14.5%). The remaining gap to Tesseract alone on English (22.9%) comes
  from short lines where Tesseract's confidence is below 70.
- **Photos vs scans:** almost no difference (UTRNet w800 14.8% on 711 photo lines, 16.1% on 356 scan lines).

Limitations:
- 343 val lines (batch b4) are unverified and 15 conflicts are unresolved; neither is scored.
- Inter-reviewer agreement rests on only 38 double-reviewed lines.
- Reviewers saw UTRNet's (width 400) output while reviewing, so UTRNet's scores may be slightly optimistic;
  Tesseract had no such advantage.
- These are val results. For the frozen test run, see the next section.

### Results on test / test_unseen (frozen configuration, single run, UNVERIFIED reference)

The configuration in [`results/ocr/frozen_config.json`](results/ocr/frozen_config.json) was frozen on verified val
and then run once on `test` (2,546 lines, AJK BISE) and `test_unseen` (823 lines, FBR, an issuer never seen in
val). Nothing was changed after these runs. **The line text of these splits has not been human-verified yet**,
so the scores below are measured against the original annotation. On val, that annotation was 80% wrong at the
line level: the same reference made UTRNet w800 look about 21% CER where the verified text gave 15.2%. Read
these numbers as upper bounds and for comparing systems, not as final accuracy.

```powershell
.venv-utrnet\Scripts\python scripts/ocr_utrnet.py --split test --imgW 800 --per-line-seed --resume
.venv-utrnet\Scripts\python scripts/ocr_utrnet.py --split test_unseen --imgW 800 --per-line-seed --resume
python scripts/ocr_tesseract.py --split test --lang eng --tessdata third_party/tessdata     # and test_unseen, urd+eng
cd scripts; python combine_ocr.py ../results/ocr/utrnet_large_w800_test_det.tsv ../results/ocr/tesseract_eng_test.tsv --out ../results/ocr/hybrid_final_test.tsv; cd ..
python scripts/eval_ocr.py results/ocr/utrnet_large_w800_test_det.tsv results/ocr/tesseract_urd-eng_test.tsv results/ocr/tesseract_eng_test.tsv results/ocr/hybrid_final_test.tsv --out results/ocr/final_test_unverified.report.md
```

Superseded first scoring (original, unverified text): [`final_test_unverified.report.md`](results/ocr/final_test_unverified.report.md),
[`final_test_unseen_unverified.report.md`](results/ocr/final_test_unseen_unverified.report.md) (hybrid 23.1% / 16.4%).

**Verified re-scoring** (same frozen predictions, no retraining, tuning, re-routing or post-processing; scored against
`data/annotations/verified_lines.tsv`, minus the 14 lines in `data/annotations/gt_audit/needs_human_check.tsv`, see
`results/ocr/verified_lines_excl_pending14.tsv`):

```powershell
python scripts/eval_ocr.py results/ocr/utrnet_large_w800_test_det.tsv results/ocr/tesseract_urd-eng_test.tsv results/ocr/tesseract_eng_test.tsv results/ocr/hybrid_final_test.tsv --verified results/ocr/verified_lines_excl_pending14.tsv --out results/ocr/final_test_verified.report.md
python scripts/eval_ocr.py results/ocr/utrnet_large_w800_test_unseen_det.tsv results/ocr/tesseract_urd-eng_test_unseen.tsv results/ocr/tesseract_eng_test_unseen.tsv results/ocr/hybrid_final_test_unseen.tsv --verified results/ocr/verified_lines_excl_pending14.tsv --out results/ocr/final_test_unseen_verified.report.md
```

Reports: [`final_test_verified.report.md`](results/ocr/final_test_verified.report.md),
[`final_test_unseen_verified.report.md`](results/ocr/final_test_unseen_verified.report.md).

| System (verified reference) | test CER / WER / exact (2,493 lines*) | test_unseen CER / WER / exact (823) |
|---|---|---|
| UTRNet-Large, width 800 | 15.7% / 51.3% / 19.9% | 14.7% / 35.5% / 39.0% |
| Tesseract `urd+eng` | 69.6% / 96.2% / 12.4% | 66.1% / 91.1% / 9.8% |
| Tesseract `eng` | 88.4% / 99.1% / 13.0% | 88.5% / 97.8% / 9.8% |
| **Final hybrid (frozen)** | **13.8% / 49.6% / 28.8%** | **13.8% / 35.2% / 41.3%** |
| Original annotation (for reference) | 18.0% / 57.0% / 28.0% | 9.5% / 28.8% / 42.2% |

\* 2,546 test lines minus 31 excluded, 8 illegible and the 14 pending-confirmation lines.

| Content (final hybrid, verified) | test lines | test CER | test_unseen lines | test_unseen CER |
|---|---|---|---|---|
| Urdu only | 894 | 6.9% | 467 | 4.3% |
| Urdu + digits | 722 | 14.6% | 67 | 14.6% |
| Urdu + English | 285 | 20.8% | 176 | 26.2% |
| Digits only | 490 | 20.0% (Tesseract alone 19.0%) | 99 | 14.4% (Tesseract alone 14.4%) |
| English only | 102 | 19.2% (Tesseract alone 15.9%) | 13 | 3.8% (Tesseract alone 4.2%) |

Findings (on verified text; test and test_unseen answer keys were reviewed and audited, see
`docs/04_test_ground_truth_verification.md`; 14 lines still await a human check and are excluded):
- **The frozen hybrid is the best system on both held-out splits**, as on val. The routing changed no Urdu group's
  score; on digit and English lines it cuts UTRNet's 62–89% CER to 20–26%.
- **It generalises to the unseen FBR issuer.** test_unseen is born-digital, and Urdu-only lines reach 7.4% CER.
- **Routing still misses some digit / English lines.** Tesseract alone beats the hybrid there by 3–11 points:
  UTRNet writes a few Urdu letters on such lines, and Tesseract's confidence stays below 70. This is a known gap,
  not something to tune on test.
- Verified scoring lowered the test CER (hybrid 23.1% to 13.8%): most of the old gap was reference error, not OCR error.
  test (13.8%) and val (14.5%) are now close.
- On `test_unseen` (clean FBR PDFs) the original annotation (9.5% CER) is closer to the verified text than the OCR
  (13.8%), so there the OCR does not beat the machine-written text. Digit and English lines are where the OCR is weakest
  (Urdu + English 26.2%).

Verification sheets for `test` were filled and merged; see `docs/04_test_ground_truth_verification.md`. Val conflicts
were adjudicated (usable val lines **1,081**). **343 val batch-b4 lines** still need a clean re-review
(`val_rereview_b4_b1.xlsx`).

---

## Fine-tuned UTRNet results

UTRNet-Large was fine-tuned on Kaggle (run 1, T4, 9.3 GPU hours; epoch-5 checkpoint) on a mix of own verified val
lines (80% of pages), synthetic Nastaliq lines, and public Urdu sets (UTRSet-Real, UPTI). Settings and leakage
guards are in [`docs/09_utrnet_finetuning_plan.md`](docs/09_utrnet_finetuning_plan.md); the dated record is in
[`docs/05_progress_log.md`](docs/05_progress_log.md).

| System (verified reference) | test CER / WER / exact | test_unseen (FBR) CER / WER / exact |
|---|---|---|
| UTRNet-Large w800, pretrained | 15.7% / 51.3% / 19.9% | 14.8% / 35.8% / 39.0% |
| Fine-tuned alone (run 1, epoch 5) | 9.5% / 30.3% / 26.7% | 12.9% / 30.1% / 42.7% |
| **Recommended: FT + Tesseract A+B + serial-dash** | **8.2% / 28.7% / 33.3%** | **12.3% / 30.1% / 44.3%** |
| Old frozen hybrid (pretrained + Tesseract) | 13.8% / 49.6% / 28.8% | 13.8% / 35.2% / 41.3% |

Reports: [`final_ft_test_verified.report.md`](results/ocr/final_ft_test_verified.report.md),
[`final_ft_test_unseen_verified.report.md`](results/ocr/final_ft_test_unseen_verified.report.md),
[`final_ft_c1s_test.report.md`](results/ocr/final_ft_c1s_test.report.md) (recommended pipeline).

Monitor set (257 held-out val lines, also used to pick the checkpoint): WER **61.2% → 32.1%**. Part of the AJK test
gain is issuer familiarity; FBR is the fair generalisation check. Confirm the recommended routing on fresh held-out
pages (`test_unseen_web`) once they are annotated. Overview: [`docs/10_architecture_and_history.md`](docs/10_architecture_and_history.md).

```powershell
# Fine-tune on Colab / Kaggle (see notebooks/03–04); score frozen predictions:
python scripts/eval_ocr.py results/ocr/final_pretrained_test.tsv results/ocr/final_finetuned_test.tsv --verified data/annotations/verified_lines.tsv
python scripts/serial_dash_rule.py results/ocr/final_finetuned_test.tsv --out results/ocr/final_finetuned_test_serialrule.tsv
# One-page demo (uses models/utrnet_ft_run1/best.pt when present):
python scripts/ocr_image.py data/interim/images/AJK_0075_p01.png --out-dir results/single/demo
```

---

## Status

- [x] Data collection (FBR Urdu SROs, AJK BISE notices)
- [x] Triage and document-level split (789 pages)
- [x] Label Studio XML configuration and team annotation guidelines
- [x] Ground-truth manual annotation of 239 evaluation pages (5,407 lines)
- [x] Gemini Vision API layout detection for 539 source-attributed pages
- [x] Visual QA preview rendering for all 789 pages (`data/previews/`)
- [x] Export to clean structured dataset (`data/processed/pages/`, `data/processed/all_pages.jsonl`, `outcomes.json`) with 0 unannotated pages
- [x] Line crops generation (`scripts/export_to_json.py --crops`, 5,407 crops)
- [x] UTRNet-Large baseline on all val lines at width 400 and 800, deterministic (`--per-line-seed`)
- [x] OCR evaluation with breakdowns, suspect-reference filter and 15 metric checks (`eval_ocr.py`, `test_eval_ocr.py`)
- [x] Tesseract 5 baseline and UTRNet + Tesseract hybrid (`ocr_tesseract.py`, `combine_ocr.py`)
- [x] Human review of val line text (1,081 usable after conflict adjudication; 343 b4 lines still open)
- [x] Hybrid frozen on verified val; single run on `test` / `test_unseen`; rescored on verified text (hybrid 13.8% CER)
- [x] Test / test_unseen line-text verification and V1 fixes (`docs/04_test_ground_truth_verification.md`)
- [x] UTRNet-Large fine-tune run 1 on Kaggle; frozen FT test scored on verified text (test 9.5% CER / 30.3% WER alone)
- [x] Recommended FT pipeline: Tesseract routing A+B + serial-dash rule (test **8.2% / 28.7%**, FBR **12.3% / 30.1%**)
- [ ] Re-review val batch b4 (343 lines)
- [ ] Confirm recommended routing on annotated `test_unseen_web` pages
- [x] YOLO layout baseline, validation metrics, overlays and OCR evidence interface
- [ ] Review layout labels and errors, freeze configuration, then score held-out splits once
- [x] Field extraction linked to image regions, served by the web pipeline
- [x] LLM correction wired as an optional stage in the web pipeline
- [x] Field F1 on validation and combined brief evaluation (`reports/project_evaluation.md`)
- [ ] Freeze layout, restore fine-tuned UTRNet, then score held-out field F1 once

---

## Team

- Aleena Ahmed
- Seerat Fatima
- Muhammad Adil
- Muhammad Omer
