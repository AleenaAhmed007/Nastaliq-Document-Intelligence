# Scripts Reference

All scripts are in `scripts/` and run **from the repository root** (`python scripts/triage.py`). Paths are centralised
in `scripts/paths.py`.

## Pipeline order

```
download_ajkbise.py → triage.py → make_tasks.py → (Label Studio) → export_to_json.py
                                       ↘ gemini_batch_annotate.py (550 pages)
export_to_json.py --crops → lines.tsv + crops
   → ocr_utrnet.py / ocr_tesseract.py → postprocess_ocr.py → combine_ocr.py → eval_ocr.py
   → make_review_sheet.py → (human review) → merge_review.py → eval_ocr.py --verified
   → utrnet_ft.py (Kaggle notebooks 03–05) → serial_dash_rule.py / combine_ocr.py → eval_ocr.py --verified
export.json → make_annotation_review_sheet.py → (human review of boxes/fields)
```

## Data collection and preparation

| Script | Purpose | Input → Output |
|---|---|---|
| `paths.py` | Folder layout in one place | imported |
| `download_ajkbise.py` | Scrape ajkbise.net, hash files | → `data/raw/documents/`, `ajkbise_manifest.csv` |
| `triage.py` | Render PDFs (300 DPI), classify capture type, find duplicates, assign document-level splits, flag personal data | → `data/interim/images/`, `manifest.csv`, `review_personal_data.csv` |
| `make_tasks.py` | Build Label Studio tasks (test, test_unseen, val, train order); skips personal-data pages | → `data/annotations/tasks.json` |

## Annotation

| Script | Purpose |
|---|---|
| `configs/labelstudio_config.xml`, `docs/annotation_guide.md` | Interface (9 labels, text boxes, flags) and annotator rules |
| `gemini_batch_annotate.py` | Gemini Vision boxes + Urdu text; key rotation, model fallback, resumable cache, previews. **`--pages ID…` and `--force`** re-run chosen pages ignoring the cache; `--resolution` (default 1536). Keys come from env vars or the git-ignored `.gemini_keys`, sent in a header, never in git |
| `export_to_json.py` | Label Studio export → per-page JSON, `all_pages.jsonl`, `report.txt`. **`--crops`** also rewrites `lines.tsv` and all line crops; run without it to leave the line data alone (note it then writes `line crops: 0` in `report.txt`) |
| `draw_annotations.py` | Colour-coded boxes → `data/previews/` |

## OCR

| Script | Purpose | Key options |
|---|---|---|
| `ocr_utrnet.py` | Pretrained UTRNet-Large on line crops (own venv, code under git-ignored `third_party/`) | `--imgW 400/800`, `--per-line-seed`, `--resume` |
| `ocr_tesseract.py` | Tesseract 5 single-line mode, outputs word confidence | `--lang urd+eng`/`eng`, `--tessdata` |
| `postprocess_ocr.py` | Restore digit-group order in dates | `--out` |
| `combine_ocr.py` | Hybrid: Tesseract `eng` if UTRNet has no Urdu letter (A) or Tesseract confidence ≥ 70 with a Latin letter/digit (B); decided from predictions only | `--min-conf 70` |
| `utrnet_ft.py` | Fine-tune UTRNet-Large (own + synthetic + public mix, monitor WER, early stop) | used by notebooks 03–04 |
| `make_colab_pack.py` | Build Colab/Kaggle upload pack | → `pack/` |
| `predict_ft_monitor.py` | Fine-tuned predictions for the 257 monitor lines | → `results/ocr/ft_run1_monitor.tsv` |
| `serial_dash_rule.py` | Map leading `N-` → `N۔` (val label convention V6) | `--out` |
| `route_ft_tesseract.py` | Optional English-only routing for FT preds (rule A') | informational; not the recommended path |
| `ocr_image.py` | One-page OCR demo (projection-profile lines; FT weights by default) | `--weights`, `--no-serial-rule` |
| `ocr_trocr.py` | TrOCR fine-tune helper (later comparison; see doc 08) | Colab notebook 02 |
| `synth_corpus.py` / `synth_render.py` | Synthetic Nastaliq lines + degradation | training data for FT |
| `bidi_visual.py` | Printed-convention bidi for mixed Urdu/digit lines | used by synth / checks |
| `download_candidates.py` / `triage_new.py` | Extra public documents → `data/interim_web/` | new issuers, unannotated |

All write the same TSV (`crop, page_id, split, type, pred`) so `eval_ocr.py` can compare any systems on identical lines.

## Evaluation

| Script | Purpose |
|---|---|
| `eval_ocr.py` | CER, CER without spaces, WER, NED, exact match, sub/del/ins split; breakdowns by split, capture type, content, line shape; suspect references excluded and listed; `--verified` scores against human text and reports annotation error rate |
| `test_eval_ocr.py` | Self-checks of metrics and rules (currently 15/15 pass) |

Normalisation: Arabic yeh/kaf/heh → Urdu, Urdu/Arabic digits → ASCII, diacritics and tatweel removed.

## Human verification

| Script | Purpose |
|---|---|
| `make_review_sheet.py` | Excel sheets for **text lines** (crop, gold, UTRNet prediction, reviewer columns); `--batches`, `--overlap`, `--only` |
| `merge_review.py` | Filled sheets → `verified_lines.tsv`, `review_agreement.json`, `review_conflicts.tsv`; original text always comes from `lines.tsv`. Keeps rows of splits not in the given sheets (`--replace-all` to drop them) |
| `make_gt_check_sheets.py` | Numbered contact sheets of line crops + index of current verified text, for checking ground truth against images (`--split`, `--sample`, `--crops`) |
| `apply_gt_fixes.py` | Applies JSON fix files (`data/review/gt_fixes/`) to every review sheet containing the crop; `--dry-run`. See `docs/04_test_ground_truth_verification.md` |
| `make_annotation_review_sheet.py` | Excel sheet for **page-level annotations**: preview image, annotator (gold / gemini / "gemini, hand-corrected"), department / reference / date / subject, box counts, reviewer columns. `--split test` (default) or `test_unseen`. Edit its `HAND_CORRECTED` set when more Gemini pages are fixed by hand |

Line statuses: `gold_ok`, `utrnet_ok`, `corrected`, `exclude`, `illegible`.

## Key files

| File | What it is |
|---|---|
| `data/annotations/export.json` / `export_full.json` | Label Studio-format annotations, all 789 pages |
| `data/processed/pages/*.json`, `all_pages.jsonl`, `outcomes.json` | Clean per-page records |
| `data/processed/lines.tsv` | 5,407 lines (crop path, bbox, original gold text); hash recorded in review manifests |
| `data/annotations/verified_lines.tsv` | Human-verified line text: val 1,081 usable; test + test_unseen ~3,313 usable |
| `data/annotations/gt_audit/` | Ground-truth audit samples and the 14-line human-check list |
| `data/review/gt_fixes/` | JSON record of every test ground-truth correction |
| `results/ocr/*.tsv`, `*.report.md` | Predictions and reports (`final_*` pretrained hybrid; `final_ft_*` fine-tuned) |
| `results/ocr/frozen_config.json` | Frozen pretrained-hybrid OCR configuration |
| `models/utrnet_ft_run1/` | Fine-tune history/plot (`best.pt` git-ignored) |
| `data/review/*.xlsx` | Review sheets and manifests (lines and pages) |

## Reproducing the OCR numbers
1. `export_to_json.py … --crops`
2. `ocr_utrnet.py --split val --imgW 800 --per-line-seed`; `ocr_tesseract.py --split val --lang eng`
3. `combine_ocr.py <utrnet.tsv> <tesseract.tsv> --out hybrid.tsv`
4. `eval_ocr.py hybrid.tsv --verified`

The UTRNet venv is machine-specific and must be rebuilt per PC (see README).
