# Field extraction — val

Development score against `data/processed/pages/*.json`.
Page annotations are not independently verified field transcriptions.
Layout: yolo; OCR: utrnet+tesseract; UTRNet: pretrained; LLM: off.
Exact match uses the same Urdu normalisation as `eval_ocr.py`.
Relaxed match also accepts CER ≤ 25% or the same digits in any order for dates/references.
Linked recall requires both the table's text match and box IoU ≥ 0.5.

All four fields matched on 0/32 pages (exact) and 0/32 (relaxed), including matching absences.

## Exact match

| field | gold | P | R | F1 | linked recall |
|---|---:|---:|---:|---:|---:|
| department | 32 | 0.000 | 0.000 | 0.000 | 0.000 |
| reference_no | 23 | 0.000 | 0.000 | 0.000 | 0.000 |
| date | 30 | 0.143 | 0.133 | 0.138 | 0.033 |
| subject | 28 | 0.240 | 0.214 | 0.226 | 0.179 |
| micro |  | 0.087 | 0.088 | 0.088 |  |

## Relaxed match

| field | gold | P | R | F1 | linked recall |
|---|---:|---:|---:|---:|---:|
| department | 32 | 0.500 | 0.500 | 0.500 | 0.469 |
| reference_no | 23 | 0.033 | 0.043 | 0.038 | 0.000 |
| date | 30 | 0.250 | 0.233 | 0.241 | 0.067 |
| subject | 28 | 0.640 | 0.571 | 0.604 | 0.321 |
| micro |  | 0.348 | 0.354 | 0.351 |  |
