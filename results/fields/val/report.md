# Field extraction — val

Development score against `data/processed/pages/*.json`.
Those field strings mix human and Gemini annotations.
This run used fallback layout, pretrained UTRNet and Tesseract, with Gemini off.
Exact match uses the same Urdu normalisation as `eval_ocr.py`.
Relaxed match also accepts date/reference values with the same digits, or CER ≤ 25%.
Linked recall is the share of gold fields whose predicted box has IoU ≥ 0.5 and a relaxed text match.

Pages: 32

## Exact match

| field | gold | P | R | F1 | linked recall |
|---|---:|---:|---:|---:|---:|
| department | 32 | 0.000 | 0.000 | 0.000 | 0.000 |
| reference_no | 23 | 0.000 | 0.000 | 0.000 | 0.000 |
| date | 30 | 0.087 | 0.222 | 0.125 | 0.000 |
| subject | 28 | 0.316 | 0.400 | 0.353 | 0.179 |
| micro |  | 0.078 | 0.296 | 0.124 |  |

## Relaxed match

| field | gold | P | R | F1 | linked recall |
|---|---:|---:|---:|---:|---:|
| department | 32 | 0.562 | 1.000 | 0.720 | 0.500 |
| reference_no | 23 | 0.036 | 0.250 | 0.062 | 0.043 |
| date | 30 | 0.130 | 0.300 | 0.182 | 0.033 |
| subject | 28 | 0.737 | 0.609 | 0.667 | 0.321 |
| micro |  | 0.353 | 0.655 | 0.459 |  |
