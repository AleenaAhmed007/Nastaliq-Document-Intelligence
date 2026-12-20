# Project evaluation

This report collects the Group 2 brief metrics: character error rate, word error
rate, layout mAP, field-level F1, LLM fixes versus new errors, and the stretch
comparison of clean scans, low-resolution pages and phone-camera photos.

Every number names its split, reference and system. `test` and `test_unseen`
were not used to tune the field extractor.

## OCR: CER and WER

System: fine-tuned UTRNet + Tesseract routing A+B + serial-dash rule
(`final_ft_c1s`). Reference: human-verified line text.

| split | lines | CER | WER | source |
|---|---:|---:|---:|---|
| `test` (AJK) | 2,495 | 8.2% | 28.7% | [`final_ft_c1s_test.report.md`](../results/ocr/final_ft_c1s_test.report.md) |
| `test_unseen` (FBR) | 818 | 12.3% | 30.1% | [`final_ft_c1s_test_unseen.report.md`](../results/ocr/final_ft_c1s_test_unseen.report.md) |

These frozen scores used the fine-tuned UTRNet checkpoint. The web app on this
machine currently loads pretrained UTRNet because `models/utrnet_ft_run1/best.pt`
is not present.

## Layout mAP

YOLO field preset on 32 validation pages, 1,887 boxes.
Source: [`reports/layout/fields/metrics/val.json`](layout/fields/metrics/val.json).
The layout checkpoint is not frozen, and held-out layout scoring has not been run.

| metric | value |
|---|---:|
| mAP@0.5 | 62.2% |
| mAP@0.5:0.95 | 37.0% |
| pooled F1 | 83.8% |
| `text_line` AP@0.5 | 91.6% |
| `header_department` AP@0.5 | 91.7% |
| `subject` AP@0.5 | 47.1% |
| `reference_no` AP@0.5 | 28.8% |
| `date` AP@0.5 | 10.3% |
| `stamp_signature` AP@0.5 | 30.7% |

The app uses the four trained checkpoints from `feature/layout-analysis` at
`8e39f7b`. All four file hashes and the inference settings match the validation
report. Dates and reference numbers remain the weakest layout classes.

## Field-level F1

Development score on 32 validation pages against `data/processed/pages/*.json`.
The manifest assigns all 32 to the Label Studio route (`annotate=1`), which
does not establish that the field strings have been independently verified.
Use a separate output directory to avoid reusing fallback predictions:

```bash
python scripts/eval_fields.py --split val --run --out results/fields/yolo_val
python scripts/eval_fields.py --split val --pred-dir results/fields/yolo_val/pages --out results/fields/val
```

Both runs used pretrained UTRNet and Tesseract with Gemini off, and the same
field extraction rules. Only the layout stage changed. The primary metric is
exact micro F1 after OCR normalisation. A wrong value counts as one extra
prediction and one missed target. The previous scorer missed the latter.
Recounting the original 102 fallback predictions against 113 target values
gives **7.4% exact F1** (8 matches) and **33.5% relaxed F1** (36 matches).

Relaxed matching allows CER ≤ 25%, or the same digits **in any order** for a
date or reference. This can accept incorrect identifiers and is a diagnostic,
not a measure of records ready for use. Relaxed linked recall also requires
IoU ≥ 0.5 between the predicted and annotated boxes.

**YOLO results:** 1,520 detected lines and 115 predicted field values. Of
these, 10 matched exactly and 40 under relaxed scoring. Every value had a
source box, but only 6 exact and 26 relaxed matches also met the IoU threshold.

| field | gold | exact F1 | relaxed F1 | relaxed linked recall |
|---|---:|---:|---:|---:|
| department | 32 | 0.000 | 0.500 | 0.469 |
| reference_no | 23 | 0.000 | 0.038 | 0.000 |
| date | 30 | 0.138 | 0.241 | 0.067 |
| subject | 28 | 0.226 | 0.604 | 0.321 |
| micro | 113 | 0.088 | 0.351 |  |

Full tables: [`results/fields/val/report.md`](../results/fields/val/report.md).

**Complete records:** no page matched all four fields exactly with either
layout method. Under relaxed scoring, complete matches fell from 2/32 with
fallback to 0/32 with YOLO, despite the increase in aggregate field F1.

For example, on `AJK_0150_p01` the detector assigned slightly higher confidence
to a reference box over the body than to the footer (0.291 vs 0.277). The
extractor returned `03-2025` from a date in the body instead of the annotated
`1255/2025`. Source boxes support review but do not guarantee correct values.

## LLM correction: errors fixed and introduced

Guarded Gemini `v2.1` on all 2,495 `test` lines. `test_unseen` was not processed.
Source: [`final_ft_c1s_test_llm_gemini_v2_1_audit.summary.json`](../results/ocr/final_ft_c1s_test_llm_gemini_v2_1_audit.summary.json).

| measure | baseline | guarded Gemini |
|---|---:|---:|
| CER | 8.2% | 7.8% |
| WER | 28.7% | 25.8% |
| characters fixed |  | 806 |
| characters introduced |  | 266 |
| words fixed |  | 842 |
| words introduced |  | 146 |
| lines made worse |  | 134 |

The guardrails reject edits that change digits, Latin tokens or identifiers.
Gemini stays optional in the web app and needs `GEMINI_API_KEY`.

## Capture comparison

Stretch goal. Frozen `final_ft_c1s` predictions on `test` + `test_unseen`,
scored against verified line text (3,313 lines). Command:
`python scripts/eval_capture.py`.

| group | lines | CER | WER | exact |
|---|---:|---:|---:|---:|
| clean digital (FBR `test_unseen`) | 818 | 12.3% | 30.1% | 44.3% |
| clean scan (AJK scans, not low-res) | 1,216 | 10.2% | 31.3% | 38.2% |
| scan | 1,407 | 9.8% | 31.3% | 37.0% |
| phone photo | 1,088 | 6.1% | 25.4% | 28.7% |
| low resolution | 574 | 6.5% | 28.6% | 27.5% |
| standard resolution | 2,739 | 9.5% | 29.1% | 37.8% |

Full table: [`results/ocr/capture_compare.report.md`](../results/ocr/capture_compare.report.md).

These groups are not a controlled degradation of the same pages. Clean digital
pages are the FBR issuer; scans and photos are AJK notices. Phone photos scoring
a lower CER than scans therefore mixes capture type with document content.

## What is still open

- Restore the fine-tuned UTRNet checkpoint and rescore fields with YOLO.
- Review date and reference labels, freeze layout, then score held-out splits once.
- Field F1 on `test` / `test_unseen` has not been run.
