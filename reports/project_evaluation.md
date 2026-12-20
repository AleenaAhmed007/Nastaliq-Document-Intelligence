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

Dates and reference numbers remain the weak layout classes. The web app on this
machine falls back to projection line detection because the YOLO checkpoints are
not present.

## Field-level F1

Development score on 32 validation pages against `data/processed/pages/*.json`.
Those field strings mix human and Gemini annotations. Command:

```bash
python scripts/eval_fields.py --split val --run --out results/fields/val
python scripts/eval_fields.py --split val --out results/fields/val
```

This run used fallback layout, pretrained UTRNet and Tesseract, with Gemini off.
Exact match uses the OCR normalisation. Relaxed match also accepts a date or
reference with the same digits, or CER ≤ 25%. Linked recall is the share of gold
fields whose predicted box has IoU ≥ 0.5 and a relaxed text match.

| field | gold | exact F1 | relaxed F1 | relaxed linked recall |
|---|---:|---:|---:|---:|
| department | 32 | 0.000 | 0.720 | 0.500 |
| reference_no | 23 | 0.000 | 0.062 | 0.043 |
| date | 30 | 0.125 | 0.182 | 0.033 |
| subject | 28 | 0.353 | 0.667 | 0.321 |
| micro |  | 0.124 | 0.459 |  |

Full tables: [`results/fields/val/report.md`](../results/fields/val/report.md).

Department and subject are usable under the relaxed match. Exact department
match is zero because OCR spacing and spelling differ from the gold string.
Date and reference extraction is weak: the fallback detector has no field boxes,
Tesseract digit reads are often wrong, and several gold date/reference strings
are themselves inconsistent (`YY-MM-DD` versus `DD-MM-YYYY`, and some reference
labels that repeat the date).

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

- Restore the fine-tuned UTRNet checkpoint and YOLO layout weights, then rescore
  field F1 with those engines.
- Review date and reference labels, freeze layout, then score held-out splits once.
- Field F1 on `test` / `test_unseen` has not been run.
