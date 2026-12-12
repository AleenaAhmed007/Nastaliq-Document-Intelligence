# Project Walkthrough: What We Did, In Order, and Why

Plain-language story of the project from the first commit (14 Nov 2026) to now. For exact numbers see
`PROJECT_DOCUMENTATION.md`; for scripts see [02_scripts_reference.md](02_scripts_reference.md); for terms and
decisions see [03_concepts_and_decisions.md](03_concepts_and_decisions.md).

## The goal

Take a photo or scan of an **Urdu Nastaliq notice** (e.g. an AJK Board press release) and automatically extract
four fields (**department, reference number, date, subject**) while showing *where* on the page each came from.
Four metrics judge the final system: Layout mAP@0.5, Field F1, OCR CER, OCR WER. So far we have built the
**dataset, verified OCR measurement, and a fine-tuned UTRNet line OCR**. The layout model and end-to-end
extractor are not built yet.

## Timeline

| Date | Phase | Result |
|---|---|---|
| 14–15 Nov | 1. Collect data | 691 AJK BISE files + 12 FBR PDFs |
| 15 Nov | 2. Triage and split | 789 page images, split by document into train / val / test / test_unseen |
| 15 Nov | 3. Gold annotation | 239 pages hand-annotated in Label Studio, 120 with every line transcribed |
| 15–16 Nov | 4. Annotate the rest | 550 pages annotated with Gemini Vision; previews drawn for all 789 |
| 18–19 Nov | 5. OCR baselines | UTRNet-Large, Tesseract, evaluation tool, postprocessing, hybrid |
| 19–20 Nov | 6. Verify val line text | 1,067 verified lines; original line text found ~80% wrong |
| 20 Nov | 7. Freeze and test | Hybrid frozen on verified val; run once on test and test_unseen |
| 20 Nov | 8. Prepare more verification | Sheets for test lines, val conflicts, val b4 re-review |
| 29 Nov | 9. Audit test annotations | Test data checked against Label Studio; 3 Gemini test pages corrected |
| Dec 2026 | 10. Verify test gold + fine-tune | Test/FBR lines verified; UTRNet FT run 1; recommended pipeline **8.2% CER / 28.7% WER** on test |

## Phase 1: Data collection
`download_ajkbise.py` scrapes ajkbise.net, hashes every file (SHA-256) and writes a manifest. 12 FBR SRO PDFs were
added as a deliberately different, digital-born issuer: an **unseen-issuer test** of generalisation.
Result: 703 documents, 789 pages.

## Phase 2: Triage and splitting
`triage.py` renders PDFs at 300 DPI, labels capture type (`photo`, `scan`, `digital`), finds near-duplicates and
flags possible personal data.
- **Split by document, never by page**: copies of the same notice in train and test would inflate scores.
- Newest AJK → test, next → val, older → train; FBR → test_unseen.
- Files named like "result", "slip", "NOC" were flagged; 11 pages left out.

| Split | Pages | Role |
|---|---|---|
| train | 675 | training, few-shot examples |
| val | 32 | choosing settings |
| test | 52 | final score (AJK) |
| test_unseen | 30 | final score (FBR) |

## Phase 3: Manual (gold) annotation
`make_tasks.py` built Label Studio tasks (239 pages). Annotators drew boxes with 9 labels (`header_department`,
`reference_no`, `date`, `subject`, `body`, `table`, `stamp_signature`, `distribution_list`, `text_line`) and typed
text for the four key fields. 120 pages also got "pass 2": every line boxed and transcribed (CER/WER ground truth).
`export_to_json.py` turns the export into per-page JSON and checks it.

**Detour:** we first tried **Surya** (auto layout + OCR). It mangled Nastaliq, so it was *not* used as ground truth:
scoring a model against another model measures agreement, not correctness.

## Phase 4: The other 550 pages
Geometric ink-density bands were too crude. **Gemini Vision** (`gemini_batch_annotate.py`) returned boxes and Urdu
text, with key rotation, model fallback, a resumable cache and conversion to Label Studio format.
`draw_annotations.py` drew colour-coded previews for all 789 pages.
**These 550 pages are machine-labelled, not human-verified.** End state: 789/789 pages annotated, 11,765 boxes,
5,407 text lines.

## Phase 5: OCR baselines
`export_to_json.py --crops` cut every `text_line` into its own image (`lines.tsv`). Only 601 lines are in train,
too few to fine-tune, so we **evaluate pretrained engines**: UTRNet-Large (width 400 and 800) and Tesseract 5, with
`eval_ocr.py` (CER, WER, breakdowns) and `test_eval_ocr.py` (self-checks).

Problems found and fixed:
1. **UTRNet was not repeatable** (random dropout at inference; two runs agreed on 10/30 lines). Fix:
   `--per-line-seed` (verified 30/30 identical).
2. **Dates came out backwards** (`2021-12-10` for `10-12-2021`). Digit-group order is repaired by `utrnet_common.fix_ltr_line`.
   An earlier version that also moved list markers looked better only because it matched a flawed old convention,
   so it was withdrawn.
3. **Suspect references** (Japanese/Chinese characters, pure junk) are excluded from scoring and listed.

Preliminary val CER against *unverified* text: UTRNet w800 21.3%, w400 23.2%, Tesseract 70–90%, hybrid 20.4%.

## Phase 6: The gold text was bad, so we verified it
The reference text itself was wrong: the printed header misspelt (`بورذ`, `جمول`), 9 Japanese lines, 28 scanner
watermarks, i.e. mostly uncorrected machine OCR. Every CER so far mixed model errors with reference errors.

Fix (`make_review_sheet.py` → reviewers → `merge_review.py` → `eval_ocr.py --verified`):
- Excel sheets show crop, original gold and UTRNet prediction. **Every** line is reviewed, not only disagreements,
  otherwise the evaluation would favour UTRNet.
- 80 lines double-reviewed to measure agreement. Originals are never edited.

Outcome: **1,067 usable verified lines** (b1–b3). **Batch b4 rejected**: 316 of 358 "corrections" were UTRNet's output
pasted in unchecked. A Gemini-as-reviewer attempt was dropped (quota, and it accepted wrong text).

Verified val results: reviewers changed **80%** of lines (original gold = 16.2% CER vs verified);
**UTRNet-Large w800 = 15.2% CER** (10.4% Urdu-only); **final hybrid = 14.5%**; width 800 beats 400 on long lines.

## Phase 7: Freeze, then test once
Hybrid rules and settings were tuned **only on verified val**, written to `results/ocr/frozen_config.json`, then
`test` (2,546 lines) and `test_unseen` (823 lines) were run **once**.

| System (CER) | test, unverified (old) | test_unseen, unverified (old) | test, verified | test_unseen, verified |
|---|---|---|---|---|
| UTRNet w800 | 25.6% | 17.7% | 15.7% | 14.7% |
| Final hybrid | 23.1% | 16.4% | **13.8%** | **13.8%** |

The old columns were upper bounds (unverified gold). The verified columns re-score the same saved predictions against
the verified text, excluding 14 lines still awaiting a human check.

## Phase 8: Sheets prepared
`test_review_b1…b7.xlsx` (140 lines double-reviewed), `val_adjudication_b1.xlsx` (15 conflicts),
`val_rereview_b4_b1.xlsx` (343 lines). All still unfilled.

## Phase 9: Auditing the test annotations (page level, not lines)
- **Label Studio vs processed data:** compared `export.json` with `lines.tsv`, the per-page JSONs and the test
  review sheets. Test, test_unseen and val all matched exactly (e.g. 2,546 test lines, same text and boxes; `lines.tsv`
  hash equal to the manifest).
- **Visual audit:** 49 of 52 test pages are human gold; **3 (`AJK_0037_p01`, `AJK_0046_p01`, `AJK_0143_p01`)** were
  Gemini-made and had box errors (merged reference/date boxes, a fake "table", clipped distribution lists, clipped
  subject/department boxes) and two reversed digit groups in reference numbers.
- **Fix:** Gemini script gained `--pages`/`--force`, higher resolution (1536 px) and temperature 0; the three pages
  were corrected (boxes, text, printed digit order) and exports/previews regenerated. `lines.tsv` was not touched.
- **New review sheet:** `make_annotation_review_sheet.py` → `data/review/test_annotation_review.xlsx` (52 pages,
  previews, fields, reviewer columns; the three fixed pages are labelled "gemini, hand-corrected").
- **Still open:** a human has not yet verified any test page's boxes or fields.

## Phase 10: Fine-tune UTRNet (Dec 2026)

Test and FBR line text were verified; val conflicts resolved (1,081 usable val lines). UTRNet-Large was fine-tuned on
Kaggle (run 1). Official verified scores:

| System | test CER / WER | FBR CER / WER |
|---|---|---|
| Old pretrained hybrid | 13.8% / 49.6% | 13.8% / 35.2% |
| Fine-tuned alone | 9.5% / 30.3% | 12.9% / 30.1% |
| **FT + Tesseract + serial-dash (recommended)** | **8.2% / 28.7%** | **12.3% / 30.1%** |

Details: `05_progress_log.md`, `09_utrnet_finetuning_plan.md`, `10_architecture_and_history.md`.

## What is next
1. Re-review val batch b4 (343 lines); confirm FT routing on annotated `test_unseen_web` pages.
2. Train a layout model; build field extraction; compute Field F1 and mAP.
3. LLM correction (errors fixed vs introduced); optional TrOCR comparison (`08_trocr_finetuning_plan.md`).
