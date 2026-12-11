# OCR evaluation

Systems: utrnet_large_w400_val_det, utrnet_large_w800_val_det, tesseract_urd-eng_val, tesseract_eng_val, hybrid_utrnet_w400_tesseract_eng_val, hybrid_utrnet_w800_tesseract_eng_val, hybrid_final_val, original_gold  
Reference: human-verified text (data/annotations/verified_lines.tsv): 4399 usable lines, 64 excluded/illegible  
Lines scored: 1081 (crops present in every prediction file, minus 0 with an empty reference)  
Line accounting: 1081 lines in every prediction file = 1081 scored + 0 empty reference + 0 suspect reference (excluded by heuristic, awaiting human correction)  
CER / WER = total edits (S+D+I) / total reference characters / words over all lines (micro); NED = mean of per-line edit / max(len(ref), len(pred)); can exceed 100% when the OCR inserts text  
Normalisation: full (see eval_ocr.py docstring)

### Review coverage (every line of the split is accounted for)

| split | lines | gold_ok | utrnet_ok | corrected | exclude | illegible | conflict | unreviewed | scored here |
|---|---|---|---|---|---|---|---|---|---|
| val | 1437 | 171 | 75 | 835 | 7 | 6 | 0 | 343 | 1081 |

`original_gold` row = the original annotation scored against the verified text (annotation error rate, Evaluation A). Other rows = OCR error rate (Evaluation B).

### Overall

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| all | utrnet_large_w400_val_det | 1081 | 17.8 | 13.5 | 64.6 | 0.241 | 13.6 |
| all | utrnet_large_w800_val_det | 1081 | 15.3 | 11.9 | 54.5 | 0.232 | 13.5 |
| all | tesseract_urd-eng_val | 1081 | 70.7 | 73.4 | 95.6 | 0.666 | 7.8 |
| all | tesseract_eng_val | 1081 | 90.0 | 95.7 | 100.0 | 0.807 | 7.9 |
| all | hybrid_utrnet_w400_tesseract_eng_val | 1081 | 17.4 | 13.0 | 64.3 | 0.246 | 17.2 |
| all | hybrid_utrnet_w800_tesseract_eng_val | 1081 | 14.8 | 11.4 | 54.1 | 0.235 | 17.2 |
| all | hybrid_final_val | 1081 | 14.6 | 11.1 | 53.9 | 0.230 | 17.9 |
| all | original_gold | 1081 | 16.1 | 13.8 | 52.4 | 0.245 | 19.3 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val | utrnet_large_w400_val_det | 1081 | 17.8 | 13.5 | 64.6 | 0.241 | 13.6 |
| val | utrnet_large_w800_val_det | 1081 | 15.3 | 11.9 | 54.5 | 0.232 | 13.5 |
| val | tesseract_urd-eng_val | 1081 | 70.7 | 73.4 | 95.6 | 0.666 | 7.8 |
| val | tesseract_eng_val | 1081 | 90.0 | 95.7 | 100.0 | 0.807 | 7.9 |
| val | hybrid_utrnet_w400_tesseract_eng_val | 1081 | 17.4 | 13.0 | 64.3 | 0.246 | 17.2 |
| val | hybrid_utrnet_w800_tesseract_eng_val | 1081 | 14.8 | 11.4 | 54.1 | 0.235 | 17.2 |
| val | hybrid_final_val | 1081 | 14.6 | 11.1 | 53.9 | 0.230 | 17.9 |
| val | original_gold | 1081 | 16.1 | 13.8 | 52.4 | 0.245 | 19.3 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / photo | utrnet_large_w400_val_det | 721 | 17.4 | 12.9 | 65.9 | 0.228 | 14.3 |
| val / photo | utrnet_large_w800_val_det | 721 | 14.7 | 11.0 | 55.1 | 0.217 | 14.4 |
| val / photo | tesseract_urd-eng_val | 721 | 69.6 | 72.4 | 95.1 | 0.653 | 9.4 |
| val / photo | tesseract_eng_val | 721 | 89.6 | 95.5 | 99.6 | 0.796 | 9.4 |
| val / photo | hybrid_utrnet_w400_tesseract_eng_val | 721 | 17.0 | 12.4 | 65.5 | 0.222 | 19.6 |
| val / photo | hybrid_utrnet_w800_tesseract_eng_val | 721 | 14.2 | 10.5 | 54.6 | 0.209 | 19.7 |
| val / photo | hybrid_final_val | 721 | 13.9 | 10.1 | 54.3 | 0.204 | 20.2 |
| val / photo | original_gold | 721 | 15.8 | 13.5 | 51.6 | 0.223 | 21.1 |
| val / scan | utrnet_large_w400_val_det | 360 | 18.6 | 15.1 | 61.7 | 0.268 | 12.2 |
| val / scan | utrnet_large_w800_val_det | 360 | 16.6 | 13.9 | 53.1 | 0.261 | 11.7 |
| val / scan | tesseract_urd-eng_val | 360 | 73.3 | 75.7 | 96.7 | 0.691 | 4.4 |
| val / scan | tesseract_eng_val | 360 | 90.8 | 96.1 | 100.7 | 0.828 | 4.7 |
| val / scan | hybrid_utrnet_w400_tesseract_eng_val | 360 | 18.3 | 14.6 | 61.8 | 0.295 | 12.5 |
| val / scan | hybrid_utrnet_w800_tesseract_eng_val | 360 | 16.2 | 13.4 | 53.1 | 0.287 | 12.2 |
| val / scan | hybrid_final_val | 360 | 16.1 | 13.2 | 52.9 | 0.281 | 13.1 |
| val / scan | original_gold | 360 | 16.9 | 14.6 | 54.0 | 0.289 | 15.8 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field | utrnet_large_w400_val_det | 68 | 18.4 | 14.8 | 63.7 | 0.258 | 5.9 |
| val / hw_field | utrnet_large_w800_val_det | 68 | 16.0 | 13.0 | 53.1 | 0.243 | 5.9 |
| val / hw_field | tesseract_urd-eng_val | 68 | 60.5 | 62.9 | 93.5 | 0.618 | 2.9 |
| val / hw_field | tesseract_eng_val | 68 | 86.3 | 91.7 | 99.2 | 0.814 | 4.4 |
| val / hw_field | hybrid_utrnet_w400_tesseract_eng_val | 68 | 18.0 | 14.4 | 63.5 | 0.247 | 8.8 |
| val / hw_field | hybrid_utrnet_w800_tesseract_eng_val | 68 | 15.6 | 12.6 | 52.9 | 0.231 | 8.8 |
| val / hw_field | hybrid_final_val | 68 | 15.6 | 12.6 | 52.9 | 0.231 | 8.8 |
| val / hw_field | original_gold | 68 | 11.7 | 10.3 | 39.6 | 0.155 | 16.2 |
| val / num_latin | utrnet_large_w400_val_det | 262 | 65.8 | 65.2 | 97.9 | 0.499 | 12.6 |
| val / num_latin | utrnet_large_w800_val_det | 262 | 65.8 | 65.2 | 97.2 | 0.498 | 12.6 |
| val / num_latin | tesseract_urd-eng_val | 262 | 38.5 | 38.6 | 69.0 | 0.502 | 29.8 |
| val / num_latin | tesseract_eng_val | 262 | 32.6 | 32.2 | 68.6 | 0.482 | 31.3 |
| val / num_latin | hybrid_utrnet_w400_tesseract_eng_val | 262 | 51.3 | 49.9 | 86.6 | 0.526 | 26.7 |
| val / num_latin | hybrid_utrnet_w800_tesseract_eng_val | 262 | 49.6 | 48.3 | 84.1 | 0.520 | 27.1 |
| val / num_latin | hybrid_final_val | 262 | 39.6 | 38.7 | 74.1 | 0.497 | 30.2 |
| val / num_latin | original_gold | 262 | 22.3 | 22.3 | 50.0 | 0.451 | 48.1 |
| val / urdu | utrnet_large_w400_val_det | 751 | 16.5 | 11.9 | 63.8 | 0.150 | 14.6 |
| val / urdu | utrnet_large_w800_val_det | 751 | 13.9 | 10.2 | 53.4 | 0.138 | 14.5 |
| val / urdu | tesseract_urd-eng_val | 751 | 72.6 | 75.5 | 96.6 | 0.728 | 0.5 |
| val / urdu | tesseract_eng_val | 751 | 91.8 | 98.0 | 101.0 | 0.919 | 0.0 |
| val / urdu | hybrid_utrnet_w400_tesseract_eng_val | 751 | 16.5 | 11.8 | 63.8 | 0.148 | 14.6 |
| val / urdu | hybrid_utrnet_w800_tesseract_eng_val | 751 | 13.9 | 10.1 | 53.4 | 0.136 | 14.5 |
| val / urdu | hybrid_final_val | 751 | 13.9 | 10.1 | 53.4 | 0.136 | 14.4 |
| val / urdu | original_gold | 751 | 16.4 | 13.9 | 53.8 | 0.181 | 9.6 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / digits_only | utrnet_large_w400_val_det | 220 | 59.6 | 58.5 | 94.6 | 0.470 | 15.5 |
| val / digits_only | utrnet_large_w800_val_det | 220 | 59.6 | 58.6 | 94.1 | 0.471 | 15.5 |
| val / digits_only | tesseract_urd-eng_val | 220 | 44.2 | 43.4 | 79.3 | 0.549 | 26.4 |
| val / digits_only | tesseract_eng_val | 220 | 37.7 | 36.4 | 78.4 | 0.532 | 28.2 |
| val / digits_only | hybrid_utrnet_w400_tesseract_eng_val | 220 | 40.3 | 38.4 | 83.8 | 0.531 | 28.2 |
| val / digits_only | hybrid_utrnet_w800_tesseract_eng_val | 220 | 40.3 | 38.7 | 82.4 | 0.532 | 28.2 |
| val / digits_only | hybrid_final_val | 220 | 40.3 | 38.7 | 82.4 | 0.532 | 28.2 |
| val / digits_only | original_gold | 220 | 30.8 | 30.3 | 63.5 | 0.542 | 39.1 |
| val / latin_only | utrnet_large_w400_val_det | 51 | 80.6 | 81.6 | 111.4 | 0.645 | 0.0 |
| val / latin_only | utrnet_large_w800_val_det | 51 | 80.6 | 81.6 | 111.4 | 0.634 | 0.0 |
| val / latin_only | tesseract_urd-eng_val | 51 | 28.2 | 29.5 | 44.3 | 0.317 | 43.1 |
| val / latin_only | tesseract_eng_val | 51 | 22.9 | 23.6 | 44.3 | 0.263 | 45.1 |
| val / latin_only | hybrid_utrnet_w400_tesseract_eng_val | 51 | 75.3 | 75.9 | 97.5 | 0.511 | 21.6 |
| val / latin_only | hybrid_utrnet_w800_tesseract_eng_val | 51 | 70.1 | 70.9 | 93.7 | 0.475 | 23.5 |
| val / latin_only | hybrid_final_val | 51 | 42.3 | 43.1 | 57.0 | 0.355 | 39.2 |
| val / latin_only | original_gold | 51 | 2.5 | 2.4 | 7.6 | 0.020 | 92.2 |
| val / other | utrnet_large_w400_val_det | 1 | 100.0 | 100.0 | 100.0 | 1.000 | 0.0 |
| val / other | utrnet_large_w800_val_det | 1 | 100.0 | 100.0 | 100.0 | 1.000 | 0.0 |
| val / other | tesseract_urd-eng_val | 1 | 50.0 | 50.0 | 100.0 | 0.500 | 0.0 |
| val / other | tesseract_eng_val | 1 | 100.0 | 100.0 | 100.0 | 1.000 | 0.0 |
| val / other | hybrid_utrnet_w400_tesseract_eng_val | 1 | 100.0 | 100.0 | 100.0 | 1.000 | 0.0 |
| val / other | hybrid_utrnet_w800_tesseract_eng_val | 1 | 100.0 | 100.0 | 100.0 | 1.000 | 0.0 |
| val / other | hybrid_final_val | 1 | 100.0 | 100.0 | 100.0 | 1.000 | 0.0 |
| val / other | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / urdu+digits | utrnet_large_w400_val_det | 277 | 17.8 | 13.1 | 66.3 | 0.202 | 2.2 |
| val / urdu+digits | utrnet_large_w800_val_det | 277 | 14.9 | 11.4 | 54.5 | 0.186 | 2.2 |
| val / urdu+digits | tesseract_urd-eng_val | 277 | 70.0 | 72.6 | 96.6 | 0.701 | 0.0 |
| val / urdu+digits | tesseract_eng_val | 277 | 90.2 | 96.3 | 100.1 | 0.878 | 0.0 |
| val / urdu+digits | hybrid_utrnet_w400_tesseract_eng_val | 277 | 17.6 | 12.9 | 66.2 | 0.196 | 2.2 |
| val / urdu+digits | hybrid_utrnet_w800_tesseract_eng_val | 277 | 14.7 | 11.2 | 54.5 | 0.179 | 2.2 |
| val / urdu+digits | hybrid_final_val | 277 | 14.6 | 11.1 | 54.5 | 0.176 | 2.2 |
| val / urdu+digits | original_gold | 277 | 16.9 | 14.6 | 55.2 | 0.206 | 1.4 |
| val / urdu+latin | utrnet_large_w400_val_det | 100 | 23.2 | 19.2 | 69.9 | 0.221 | 0.0 |
| val / urdu+latin | utrnet_large_w800_val_det | 100 | 19.7 | 16.4 | 58.7 | 0.192 | 0.0 |
| val / urdu+latin | tesseract_urd-eng_val | 100 | 67.4 | 70.7 | 94.0 | 0.671 | 0.0 |
| val / urdu+latin | tesseract_eng_val | 100 | 88.9 | 95.0 | 99.3 | 0.883 | 0.0 |
| val / urdu+latin | hybrid_utrnet_w400_tesseract_eng_val | 100 | 23.2 | 19.2 | 69.9 | 0.221 | 0.0 |
| val / urdu+latin | hybrid_utrnet_w800_tesseract_eng_val | 100 | 19.7 | 16.4 | 58.7 | 0.192 | 0.0 |
| val / urdu+latin | hybrid_final_val | 100 | 19.7 | 16.4 | 58.7 | 0.192 | 0.0 |
| val / urdu+latin | original_gold | 100 | 15.2 | 13.1 | 46.3 | 0.161 | 2.0 |
| val / urdu_only | utrnet_large_w400_val_det | 432 | 12.3 | 7.6 | 58.1 | 0.105 | 24.8 |
| val / urdu_only | utrnet_large_w800_val_det | 432 | 10.4 | 6.5 | 49.3 | 0.099 | 24.5 |
| val / urdu_only | tesseract_urd-eng_val | 432 | 75.0 | 78.0 | 97.2 | 0.744 | 0.9 |
| val / urdu_only | tesseract_eng_val | 432 | 93.6 | 99.9 | 102.2 | 0.947 | 0.0 |
| val / urdu_only | hybrid_utrnet_w400_tesseract_eng_val | 432 | 12.3 | 7.6 | 58.1 | 0.105 | 24.8 |
| val / urdu_only | hybrid_utrnet_w800_tesseract_eng_val | 432 | 10.4 | 6.5 | 49.3 | 0.099 | 24.5 |
| val / urdu_only | hybrid_final_val | 432 | 10.4 | 6.5 | 49.3 | 0.102 | 24.3 |
| val / urdu_only | original_gold | 432 | 15.6 | 13.0 | 52.9 | 0.165 | 16.0 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / 12.5-25 | utrnet_large_w400_val_det | 281 | 16.1 | 11.3 | 65.3 | 0.167 | 0.4 |
| val / 12.5-25 | utrnet_large_w800_val_det | 281 | 13.6 | 9.9 | 53.4 | 0.148 | 0.7 |
| val / 12.5-25 | tesseract_urd-eng_val | 281 | 71.5 | 74.5 | 95.6 | 0.690 | 0.4 |
| val / 12.5-25 | tesseract_eng_val | 281 | 90.7 | 96.9 | 100.3 | 0.888 | 0.4 |
| val / 12.5-25 | hybrid_utrnet_w400_tesseract_eng_val | 281 | 16.1 | 11.2 | 65.3 | 0.166 | 0.4 |
| val / 12.5-25 | hybrid_utrnet_w800_tesseract_eng_val | 281 | 13.5 | 9.7 | 53.3 | 0.143 | 0.7 |
| val / 12.5-25 | hybrid_final_val | 281 | 13.3 | 9.5 | 53.2 | 0.140 | 0.7 |
| val / 12.5-25 | original_gold | 281 | 15.5 | 13.1 | 52.1 | 0.158 | 3.6 |
| val / <=12.5 | utrnet_large_w400_val_det | 719 | 22.0 | 19.8 | 58.5 | 0.278 | 20.3 |
| val / <=12.5 | utrnet_large_w800_val_det | 719 | 21.9 | 19.7 | 58.2 | 0.278 | 20.0 |
| val / <=12.5 | tesseract_urd-eng_val | 719 | 75.4 | 77.1 | 98.1 | 0.662 | 11.4 |
| val / <=12.5 | tesseract_eng_val | 719 | 89.3 | 92.9 | 99.5 | 0.766 | 11.5 |
| val / <=12.5 | hybrid_utrnet_w400_tesseract_eng_val | 719 | 20.6 | 18.1 | 57.3 | 0.286 | 25.7 |
| val / <=12.5 | hybrid_utrnet_w800_tesseract_eng_val | 719 | 20.4 | 18.0 | 57.0 | 0.284 | 25.6 |
| val / <=12.5 | hybrid_final_val | 719 | 20.1 | 17.6 | 56.7 | 0.278 | 26.4 |
| val / <=12.5 | original_gold | 719 | 22.8 | 20.2 | 65.5 | 0.297 | 27.4 |
| val / >25 | utrnet_large_w400_val_det | 81 | 16.3 | 10.5 | 70.5 | 0.172 | 0.0 |
| val / >25 | utrnet_large_w800_val_det | 81 | 10.9 | 6.2 | 52.5 | 0.118 | 0.0 |
| val / >25 | tesseract_urd-eng_val | 81 | 63.0 | 66.0 | 92.8 | 0.619 | 1.2 |
| val / >25 | tesseract_eng_val | 81 | 89.1 | 96.7 | 99.7 | 0.881 | 1.2 |
| val / >25 | hybrid_utrnet_w400_tesseract_eng_val | 81 | 16.3 | 10.5 | 70.5 | 0.172 | 0.0 |
| val / >25 | hybrid_utrnet_w800_tesseract_eng_val | 81 | 10.9 | 6.2 | 52.5 | 0.118 | 0.0 |
| val / >25 | hybrid_final_val | 81 | 10.5 | 5.8 | 52.1 | 0.107 | 1.2 |
| val / >25 | original_gold | 81 | 9.1 | 6.8 | 37.5 | 0.089 | 2.5 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / 12.5-25 | utrnet_large_w400_val_det | 39 | 16.2 | 12.6 | 59.6 | 0.171 | 0.0 |
| val / hw_field / 12.5-25 | utrnet_large_w800_val_det | 39 | 14.4 | 11.3 | 50.8 | 0.153 | 0.0 |
| val / hw_field / 12.5-25 | tesseract_urd-eng_val | 39 | 62.0 | 64.6 | 93.1 | 0.616 | 0.0 |
| val / hw_field / 12.5-25 | tesseract_eng_val | 39 | 87.6 | 93.1 | 99.2 | 0.870 | 0.0 |
| val / hw_field / 12.5-25 | hybrid_utrnet_w400_tesseract_eng_val | 39 | 16.2 | 12.6 | 59.6 | 0.171 | 0.0 |
| val / hw_field / 12.5-25 | hybrid_utrnet_w800_tesseract_eng_val | 39 | 14.4 | 11.3 | 50.8 | 0.153 | 0.0 |
| val / hw_field / 12.5-25 | hybrid_final_val | 39 | 14.4 | 11.3 | 50.8 | 0.153 | 0.0 |
| val / hw_field / 12.5-25 | original_gold | 39 | 10.8 | 9.2 | 38.5 | 0.117 | 2.6 |
| val / hw_field / <=12.5 | utrnet_large_w400_val_det | 24 | 39.7 | 38.1 | 91.8 | 0.413 | 16.7 |
| val / hw_field / <=12.5 | utrnet_large_w800_val_det | 24 | 40.2 | 39.1 | 91.8 | 0.415 | 16.7 |
| val / hw_field / <=12.5 | tesseract_urd-eng_val | 24 | 64.8 | 65.5 | 103.3 | 0.647 | 8.3 |
| val / hw_field / <=12.5 | tesseract_eng_val | 24 | 73.5 | 74.9 | 101.6 | 0.714 | 12.5 |
| val / hw_field / <=12.5 | hybrid_utrnet_w400_tesseract_eng_val | 24 | 34.5 | 32.6 | 88.5 | 0.383 | 25.0 |
| val / hw_field / <=12.5 | hybrid_utrnet_w800_tesseract_eng_val | 24 | 34.8 | 33.4 | 88.5 | 0.381 | 25.0 |
| val / hw_field / <=12.5 | hybrid_final_val | 24 | 34.8 | 33.4 | 88.5 | 0.381 | 25.0 |
| val / hw_field / <=12.5 | original_gold | 24 | 25.3 | 22.5 | 75.4 | 0.228 | 41.7 |
| val / hw_field / >25 | utrnet_large_w400_val_det | 5 | 18.8 | 13.0 | 73.1 | 0.188 | 0.0 |
| val / hw_field / >25 | utrnet_large_w800_val_det | 5 | 11.9 | 7.5 | 50.3 | 0.122 | 0.0 |
| val / hw_field / >25 | tesseract_urd-eng_val | 5 | 50.9 | 53.0 | 91.8 | 0.500 | 0.0 |
| val / hw_field / >25 | tesseract_eng_val | 5 | 86.2 | 93.8 | 98.8 | 0.863 | 0.0 |
| val / hw_field / >25 | hybrid_utrnet_w400_tesseract_eng_val | 5 | 18.8 | 13.0 | 73.1 | 0.188 | 0.0 |
| val / hw_field / >25 | hybrid_utrnet_w800_tesseract_eng_val | 5 | 11.9 | 7.5 | 50.3 | 0.122 | 0.0 |
| val / hw_field / >25 | hybrid_final_val | 5 | 11.9 | 7.5 | 50.3 | 0.122 | 0.0 |
| val / hw_field / >25 | original_gold | 5 | 9.5 | 8.9 | 32.2 | 0.101 | 0.0 |
| val / num_latin / 12.5-25 | utrnet_large_w400_val_det | 4 | 91.0 | 93.5 | 147.1 | 0.913 | 0.0 |
| val / num_latin / 12.5-25 | utrnet_large_w800_val_det | 4 | 91.6 | 93.5 | 135.3 | 0.922 | 0.0 |
| val / num_latin / 12.5-25 | tesseract_urd-eng_val | 4 | 21.7 | 23.5 | 35.3 | 0.192 | 25.0 |
| val / num_latin / 12.5-25 | tesseract_eng_val | 4 | 12.7 | 13.1 | 41.2 | 0.125 | 25.0 |
| val / num_latin / 12.5-25 | hybrid_utrnet_w400_tesseract_eng_val | 4 | 91.0 | 93.5 | 147.1 | 0.913 | 0.0 |
| val / num_latin / 12.5-25 | hybrid_utrnet_w800_tesseract_eng_val | 4 | 77.7 | 79.7 | 123.5 | 0.692 | 0.0 |
| val / num_latin / 12.5-25 | hybrid_final_val | 4 | 48.8 | 50.3 | 76.5 | 0.474 | 0.0 |
| val / num_latin / 12.5-25 | original_gold | 4 | 4.2 | 4.6 | 11.8 | 0.040 | 75.0 |
| val / num_latin / <=12.5 | utrnet_large_w400_val_det | 257 | 61.1 | 60.3 | 94.3 | 0.491 | 12.8 |
| val / num_latin / <=12.5 | utrnet_large_w800_val_det | 257 | 60.8 | 59.9 | 94.0 | 0.490 | 12.8 |
| val / num_latin / <=12.5 | tesseract_urd-eng_val | 257 | 42.9 | 42.3 | 73.2 | 0.508 | 29.6 |
| val / num_latin / <=12.5 | tesseract_eng_val | 257 | 37.1 | 36.2 | 72.5 | 0.490 | 31.1 |
| val / num_latin / <=12.5 | hybrid_utrnet_w400_tesseract_eng_val | 257 | 43.8 | 42.3 | 81.9 | 0.518 | 27.2 |
| val / num_latin / <=12.5 | hybrid_utrnet_w800_tesseract_eng_val | 257 | 43.4 | 41.9 | 80.4 | 0.516 | 27.6 |
| val / num_latin / <=12.5 | hybrid_final_val | 257 | 40.1 | 38.8 | 76.2 | 0.499 | 30.4 |
| val / num_latin / <=12.5 | original_gold | 257 | 26.1 | 25.6 | 54.0 | 0.459 | 47.5 |
| val / num_latin / >25 | utrnet_large_w400_val_det | 1 | 87.3 | 89.6 | 112.5 | 0.873 | 0.0 |
| val / num_latin / >25 | utrnet_large_w800_val_det | 1 | 90.9 | 97.9 | 125.0 | 0.909 | 0.0 |
| val / num_latin / >25 | tesseract_urd-eng_val | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | tesseract_eng_val | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | hybrid_utrnet_w400_tesseract_eng_val | 1 | 87.3 | 89.6 | 112.5 | 0.873 | 0.0 |
| val / num_latin / >25 | hybrid_utrnet_w800_tesseract_eng_val | 1 | 90.9 | 97.9 | 125.0 | 0.909 | 0.0 |
| val / num_latin / >25 | hybrid_final_val | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / urdu / 12.5-25 | utrnet_large_w400_val_det | 238 | 15.6 | 10.5 | 65.9 | 0.154 | 0.4 |
| val / urdu / 12.5-25 | utrnet_large_w800_val_det | 238 | 13.0 | 9.0 | 53.5 | 0.134 | 0.8 |
| val / urdu / 12.5-25 | tesseract_urd-eng_val | 238 | 73.4 | 76.4 | 96.2 | 0.710 | 0.0 |
| val / urdu / 12.5-25 | tesseract_eng_val | 238 | 91.7 | 98.1 | 100.7 | 0.904 | 0.0 |
| val / urdu / 12.5-25 | hybrid_utrnet_w400_tesseract_eng_val | 238 | 15.6 | 10.4 | 65.9 | 0.152 | 0.4 |
| val / urdu / 12.5-25 | hybrid_utrnet_w800_tesseract_eng_val | 238 | 12.9 | 9.0 | 53.5 | 0.132 | 0.8 |
| val / urdu / 12.5-25 | hybrid_final_val | 238 | 12.9 | 9.0 | 53.5 | 0.132 | 0.8 |
| val / urdu / 12.5-25 | original_gold | 238 | 16.4 | 13.8 | 54.6 | 0.166 | 2.5 |
| val / urdu / <=12.5 | utrnet_large_w400_val_det | 438 | 18.7 | 15.8 | 54.3 | 0.146 | 24.9 |
| val / urdu / <=12.5 | utrnet_large_w800_val_det | 438 | 18.5 | 15.7 | 54.0 | 0.145 | 24.4 |
| val / urdu / <=12.5 | tesseract_urd-eng_val | 438 | 78.1 | 80.5 | 100.4 | 0.753 | 0.9 |
| val / urdu / <=12.5 | tesseract_eng_val | 438 | 93.6 | 98.3 | 102.1 | 0.932 | 0.0 |
| val / urdu / <=12.5 | hybrid_utrnet_w400_tesseract_eng_val | 438 | 18.5 | 15.6 | 54.2 | 0.144 | 24.9 |
| val / urdu / <=12.5 | hybrid_utrnet_w800_tesseract_eng_val | 438 | 18.3 | 15.5 | 54.0 | 0.143 | 24.4 |
| val / urdu / <=12.5 | hybrid_final_val | 438 | 18.2 | 15.4 | 54.1 | 0.143 | 24.2 |
| val / urdu / <=12.5 | original_gold | 438 | 22.5 | 19.7 | 66.4 | 0.205 | 14.8 |
| val / urdu / >25 | utrnet_large_w400_val_det | 75 | 15.8 | 10.0 | 70.2 | 0.161 | 0.0 |
| val / urdu / >25 | utrnet_large_w800_val_det | 75 | 10.4 | 5.7 | 52.4 | 0.108 | 0.0 |
| val / urdu / >25 | tesseract_urd-eng_val | 75 | 64.2 | 67.2 | 93.2 | 0.635 | 0.0 |
| val / urdu / >25 | tesseract_eng_val | 75 | 89.7 | 97.3 | 100.1 | 0.894 | 0.0 |
| val / urdu / >25 | hybrid_utrnet_w400_tesseract_eng_val | 75 | 15.8 | 10.0 | 70.2 | 0.161 | 0.0 |
| val / urdu / >25 | hybrid_utrnet_w800_tesseract_eng_val | 75 | 10.4 | 5.7 | 52.4 | 0.108 | 0.0 |
| val / urdu / >25 | hybrid_final_val | 75 | 10.4 | 5.7 | 52.4 | 0.108 | 0.0 |
| val / urdu / >25 | original_gold | 75 | 9.1 | 6.7 | 38.0 | 0.090 | 1.3 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / photo | utrnet_large_w400_val_det | 52 | 17.2 | 13.3 | 63.2 | 0.214 | 1.9 |
| val / hw_field / photo | utrnet_large_w800_val_det | 52 | 14.6 | 11.5 | 52.0 | 0.197 | 1.9 |
| val / hw_field / photo | tesseract_urd-eng_val | 52 | 61.2 | 63.9 | 93.5 | 0.650 | 0.0 |
| val / hw_field / photo | tesseract_eng_val | 52 | 87.7 | 93.4 | 99.5 | 0.869 | 0.0 |
| val / hw_field / photo | hybrid_utrnet_w400_tesseract_eng_val | 52 | 17.2 | 13.3 | 63.3 | 0.233 | 0.0 |
| val / hw_field / photo | hybrid_utrnet_w800_tesseract_eng_val | 52 | 14.7 | 11.5 | 52.1 | 0.216 | 0.0 |
| val / hw_field / photo | hybrid_final_val | 52 | 14.7 | 11.5 | 52.1 | 0.216 | 0.0 |
| val / hw_field / photo | original_gold | 52 | 11.4 | 10.1 | 39.0 | 0.146 | 9.6 |
| val / hw_field / scan | utrnet_large_w400_val_det | 16 | 29.5 | 28.0 | 68.1 | 0.400 | 18.8 |
| val / hw_field / scan | utrnet_large_w800_val_det | 16 | 27.9 | 26.2 | 63.8 | 0.395 | 18.8 |
| val / hw_field / scan | tesseract_urd-eng_val | 16 | 54.0 | 54.8 | 93.6 | 0.516 | 12.5 |
| val / hw_field / scan | tesseract_eng_val | 16 | 73.5 | 77.1 | 96.8 | 0.635 | 18.8 |
| val / hw_field / scan | hybrid_utrnet_w400_tesseract_eng_val | 16 | 25.2 | 23.3 | 64.9 | 0.292 | 37.5 |
| val / hw_field / scan | hybrid_utrnet_w800_tesseract_eng_val | 16 | 23.4 | 21.2 | 60.6 | 0.281 | 37.5 |
| val / hw_field / scan | hybrid_final_val | 16 | 23.4 | 21.2 | 60.6 | 0.281 | 37.5 |
| val / hw_field / scan | original_gold | 16 | 14.2 | 12.0 | 45.7 | 0.184 | 37.5 |
| val / num_latin / photo | utrnet_large_w400_val_det | 173 | 66.3 | 66.0 | 98.4 | 0.486 | 12.1 |
| val / num_latin / photo | utrnet_large_w800_val_det | 173 | 66.3 | 66.0 | 97.4 | 0.485 | 12.1 |
| val / num_latin / photo | tesseract_urd-eng_val | 173 | 33.1 | 33.3 | 62.2 | 0.431 | 37.0 |
| val / num_latin / photo | tesseract_eng_val | 173 | 28.0 | 27.8 | 60.1 | 0.415 | 39.3 |
| val / num_latin / photo | hybrid_utrnet_w400_tesseract_eng_val | 173 | 49.1 | 47.9 | 79.3 | 0.456 | 34.7 |
| val / num_latin / photo | hybrid_utrnet_w800_tesseract_eng_val | 173 | 46.6 | 45.7 | 77.2 | 0.449 | 34.7 |
| val / num_latin / photo | hybrid_final_val | 173 | 35.5 | 35.0 | 65.8 | 0.426 | 37.6 |
| val / num_latin / photo | original_gold | 173 | 16.6 | 16.5 | 42.0 | 0.382 | 56.1 |
| val / num_latin / scan | utrnet_large_w400_val_det | 89 | 64.8 | 63.2 | 96.9 | 0.525 | 13.5 |
| val / num_latin / scan | utrnet_large_w800_val_det | 89 | 64.8 | 63.2 | 96.9 | 0.524 | 13.5 |
| val / num_latin / scan | tesseract_urd-eng_val | 89 | 52.2 | 52.0 | 82.5 | 0.640 | 15.7 |
| val / num_latin / scan | tesseract_eng_val | 89 | 44.4 | 43.2 | 85.6 | 0.614 | 15.7 |
| val / num_latin / scan | hybrid_utrnet_w400_tesseract_eng_val | 89 | 56.9 | 54.9 | 101.0 | 0.662 | 11.2 |
| val / num_latin / scan | hybrid_utrnet_w800_tesseract_eng_val | 89 | 56.9 | 54.9 | 97.9 | 0.658 | 12.4 |
| val / num_latin / scan | hybrid_final_val | 89 | 49.9 | 48.3 | 90.7 | 0.635 | 15.7 |
| val / num_latin / scan | original_gold | 89 | 36.8 | 36.8 | 66.0 | 0.586 | 32.6 |
| val / urdu / photo | utrnet_large_w400_val_det | 496 | 16.1 | 11.2 | 65.4 | 0.140 | 16.3 |
| val / urdu / photo | utrnet_large_w800_val_det | 496 | 13.3 | 9.3 | 54.3 | 0.126 | 16.5 |
| val / urdu / photo | tesseract_urd-eng_val | 496 | 71.7 | 74.8 | 96.3 | 0.731 | 0.8 |
| val / urdu / photo | tesseract_eng_val | 496 | 91.5 | 97.9 | 100.8 | 0.921 | 0.0 |
| val / urdu / photo | hybrid_utrnet_w400_tesseract_eng_val | 496 | 16.1 | 11.1 | 65.4 | 0.139 | 16.3 |
| val / urdu / photo | hybrid_utrnet_w800_tesseract_eng_val | 496 | 13.3 | 9.2 | 54.3 | 0.125 | 16.5 |
| val / urdu / photo | hybrid_final_val | 496 | 13.2 | 9.2 | 54.3 | 0.125 | 16.3 |
| val / urdu / photo | original_gold | 496 | 16.4 | 13.8 | 53.7 | 0.176 | 10.1 |
| val / urdu / scan | utrnet_large_w400_val_det | 255 | 17.3 | 13.4 | 60.5 | 0.170 | 11.4 |
| val / urdu / scan | utrnet_large_w800_val_det | 255 | 15.3 | 12.2 | 51.5 | 0.161 | 10.6 |
| val / urdu / scan | tesseract_urd-eng_val | 255 | 74.4 | 77.0 | 97.2 | 0.720 | 0.0 |
| val / urdu / scan | tesseract_eng_val | 255 | 92.3 | 98.1 | 101.3 | 0.916 | 0.0 |
| val / urdu / scan | hybrid_utrnet_w400_tesseract_eng_val | 255 | 17.2 | 13.3 | 60.5 | 0.167 | 11.4 |
| val / urdu / scan | hybrid_utrnet_w800_tesseract_eng_val | 255 | 15.1 | 12.1 | 51.5 | 0.158 | 10.6 |
| val / urdu / scan | hybrid_final_val | 255 | 15.1 | 12.1 | 51.5 | 0.158 | 10.6 |
| val / urdu / scan | original_gold | 255 | 16.5 | 14.1 | 53.9 | 0.192 | 8.6 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| val / digits_only | utrnet_large_w400_val_det | 220 | 954 | 4.3 | 3.7 | 59.6 | 41.7 | 15.8 | 2.1 |
| val / digits_only | utrnet_large_w800_val_det | 220 | 954 | 4.3 | 3.7 | 59.6 | 41.7 | 16.1 | 1.8 |
| val / digits_only | tesseract_urd-eng_val | 220 | 954 | 4.3 | 4.0 | 44.2 | 26.4 | 13.2 | 4.6 |
| val / digits_only | tesseract_eng_val | 220 | 954 | 4.3 | 4.0 | 37.7 | 21.7 | 12.1 | 4.0 |
| val / digits_only | hybrid_utrnet_w400_tesseract_eng_val | 220 | 954 | 4.3 | 4.1 | 40.3 | 26.0 | 9.5 | 4.7 |
| val / digits_only | hybrid_utrnet_w800_tesseract_eng_val | 220 | 954 | 4.3 | 4.1 | 40.3 | 25.6 | 10.5 | 4.2 |
| val / digits_only | hybrid_final_val | 220 | 954 | 4.3 | 4.1 | 40.3 | 25.6 | 10.5 | 4.2 |
| val / digits_only | original_gold | 220 | 954 | 4.3 | 4.4 | 30.8 | 23.4 | 2.8 | 4.6 |
| val / latin_only | utrnet_large_w400_val_det | 51 | 485 | 9.5 | 7.0 | 80.6 | 54.2 | 26.2 | 0.2 |
| val / latin_only | utrnet_large_w800_val_det | 51 | 485 | 9.5 | 7.0 | 80.6 | 54.0 | 26.4 | 0.2 |
| val / latin_only | tesseract_urd-eng_val | 51 | 485 | 9.5 | 8.2 | 28.2 | 10.5 | 15.9 | 1.9 |
| val / latin_only | tesseract_eng_val | 51 | 485 | 9.5 | 8.2 | 22.9 | 7.8 | 14.2 | 0.8 |
| val / latin_only | hybrid_utrnet_w400_tesseract_eng_val | 51 | 485 | 9.5 | 7.3 | 75.3 | 50.5 | 24.1 | 0.6 |
| val / latin_only | hybrid_utrnet_w800_tesseract_eng_val | 51 | 485 | 9.5 | 7.4 | 70.1 | 47.0 | 22.5 | 0.6 |
| val / latin_only | hybrid_final_val | 51 | 485 | 9.5 | 7.9 | 42.3 | 23.9 | 17.7 | 0.6 |
| val / latin_only | original_gold | 51 | 485 | 9.5 | 9.6 | 2.5 | 1.4 | 0.0 | 1.0 |
| val / other | utrnet_large_w400_val_det | 1 | 2 | 2.0 | 1.0 | 100.0 | 50.0 | 50.0 | 0.0 |
| val / other | utrnet_large_w800_val_det | 1 | 2 | 2.0 | 1.0 | 100.0 | 50.0 | 50.0 | 0.0 |
| val / other | tesseract_urd-eng_val | 1 | 2 | 2.0 | 2.0 | 50.0 | 50.0 | 0.0 | 0.0 |
| val / other | tesseract_eng_val | 1 | 2 | 2.0 | 1.0 | 100.0 | 50.0 | 50.0 | 0.0 |
| val / other | hybrid_utrnet_w400_tesseract_eng_val | 1 | 2 | 2.0 | 1.0 | 100.0 | 50.0 | 50.0 | 0.0 |
| val / other | hybrid_utrnet_w800_tesseract_eng_val | 1 | 2 | 2.0 | 1.0 | 100.0 | 50.0 | 50.0 | 0.0 |
| val / other | hybrid_final_val | 1 | 2 | 2.0 | 1.0 | 100.0 | 50.0 | 50.0 | 0.0 |
| val / other | original_gold | 1 | 2 | 2.0 | 2.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| val / urdu+digits | utrnet_large_w400_val_det | 277 | 23546 | 85.0 | 78.3 | 17.8 | 7.3 | 9.2 | 1.3 |
| val / urdu+digits | utrnet_large_w800_val_det | 277 | 23546 | 85.0 | 79.5 | 14.9 | 6.3 | 7.5 | 1.0 |
| val / urdu+digits | tesseract_urd-eng_val | 277 | 23546 | 85.0 | 43.9 | 70.0 | 20.0 | 49.1 | 0.8 |
| val / urdu+digits | tesseract_eng_val | 277 | 23546 | 85.0 | 30.1 | 90.2 | 25.2 | 64.8 | 0.2 |
| val / urdu+digits | hybrid_utrnet_w400_tesseract_eng_val | 277 | 23546 | 85.0 | 78.3 | 17.6 | 7.2 | 9.1 | 1.3 |
| val / urdu+digits | hybrid_utrnet_w800_tesseract_eng_val | 277 | 23546 | 85.0 | 79.6 | 14.7 | 6.2 | 7.4 | 1.0 |
| val / urdu+digits | hybrid_final_val | 277 | 23546 | 85.0 | 79.6 | 14.6 | 6.2 | 7.4 | 1.0 |
| val / urdu+digits | original_gold | 277 | 23546 | 85.0 | 82.4 | 16.9 | 7.9 | 6.0 | 2.9 |
| val / urdu+latin | utrnet_large_w400_val_det | 100 | 11953 | 119.5 | 108.1 | 23.2 | 11.3 | 10.7 | 1.2 |
| val / urdu+latin | utrnet_large_w800_val_det | 100 | 11953 | 119.5 | 109.1 | 19.7 | 9.1 | 9.7 | 1.0 |
| val / urdu+latin | tesseract_urd-eng_val | 100 | 11953 | 119.5 | 69.0 | 67.4 | 22.1 | 43.8 | 1.5 |
| val / urdu+latin | tesseract_eng_val | 100 | 11953 | 119.5 | 46.2 | 88.9 | 27.1 | 61.5 | 0.2 |
| val / urdu+latin | hybrid_utrnet_w400_tesseract_eng_val | 100 | 11953 | 119.5 | 108.1 | 23.2 | 11.3 | 10.7 | 1.2 |
| val / urdu+latin | hybrid_utrnet_w800_tesseract_eng_val | 100 | 11953 | 119.5 | 109.1 | 19.7 | 9.1 | 9.7 | 1.0 |
| val / urdu+latin | hybrid_final_val | 100 | 11953 | 119.5 | 109.1 | 19.7 | 9.1 | 9.7 | 1.0 |
| val / urdu+latin | original_gold | 100 | 11953 | 119.5 | 115.7 | 15.2 | 7.2 | 5.6 | 2.4 |
| val / urdu_only | utrnet_large_w400_val_det | 432 | 24485 | 56.7 | 52.9 | 12.3 | 3.6 | 7.7 | 1.0 |
| val / urdu_only | utrnet_large_w800_val_det | 432 | 24485 | 56.7 | 53.7 | 10.4 | 3.1 | 6.3 | 1.0 |
| val / urdu_only | tesseract_urd-eng_val | 432 | 24485 | 56.7 | 25.2 | 75.0 | 18.2 | 56.1 | 0.6 |
| val / urdu_only | tesseract_eng_val | 432 | 24485 | 56.7 | 16.9 | 93.6 | 23.0 | 70.4 | 0.2 |
| val / urdu_only | hybrid_utrnet_w400_tesseract_eng_val | 432 | 24485 | 56.7 | 52.9 | 12.3 | 3.6 | 7.7 | 1.0 |
| val / urdu_only | hybrid_utrnet_w800_tesseract_eng_val | 432 | 24485 | 56.7 | 53.7 | 10.4 | 3.1 | 6.3 | 1.0 |
| val / urdu_only | hybrid_final_val | 432 | 24485 | 56.7 | 53.7 | 10.4 | 3.1 | 6.3 | 1.0 |
| val / urdu_only | original_gold | 432 | 24485 | 56.7 | 54.9 | 15.6 | 7.9 | 5.4 | 2.3 |

### Top character confusions on Urdu lines: utrnet_large_w400_val_det

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 2718 |
| ∅ |   | 275 |
|   | ا | 168 |
| ی | ∅ | 168 |
| / |   | 165 |
| ر | ∅ | 146 |
| / | ∅ | 140 |
| م | ∅ | 135 |
| و | د | 128 |
| س | ∅ | 114 |
| ہ | ∅ | 109 |
| ا | ∅ | 109 |
| / | ا | 107 |
| و | ∅ | 79 |
| ک | ∅ | 73 |
| ن | ∅ | 70 |
| - | ∅ | 67 |
| 0 | ∅ | 62 |
| - | ۔ | 60 |
| ۔ | ∅ | 60 |

### Top confusions on digit / Latin characters: utrnet_large_w400_val_det

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 100 |
| 0 | 2 | 85 |
| 2 | ∅ | 54 |
| 1 | ∅ | 50 |
| 2 | 0 | 44 |
| 2 | 1 | 38 |
| 5 | ∅ | 38 |
| 0 |   | 36 |
| i | ∅ | 31 |
| 1 | 2 | 27 |
| 0 | 8 | 23 |
| 3 | ∅ | 22 |
| 0 | 1 | 20 |
| 2 |   | 19 |
| 1 | 3 | 19 |
| 0 | 9 | 19 |
| 2 | 6 | 18 |
| a | ∅ | 17 |
| 2 | 3 | 16 |
| 0 | 5 | 16 |

### Worst 15 lines: utrnet_large_w400_val_det

| CER | crop | gold | pred |
|---|---|---|---|
| 1.33 | lines/AJK_0475_p01_L74.png | iii | ققلا |
| 1.20 | lines/AJK_0478_p01_L06.png | 14-02-2021 | 2211- lc - سعتع |
| 1.14 | lines/AJK_0056_p01_L18.png | 05827-960005-6 | ملہاری00096277.7 1 |
| 1.12 | lines/AJK_0144_p01_L10.png | 21/04/25 | "رم 59/ اح |
| 1.11 | lines/AJK_0102_p01_L26.png | 19/9/2025 | کدد191 1111 |
| 1.00 | lines/AJK_0521_p01_L27.png | پرنسپل سٹاف آفیسر/ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ہائیر ایجوکیشن۔ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ایلیمنٹری اینڈ سیکنڈری ایجوکیشن۔ جناب چیئرمین آزاد جموں وکشمیر بورڈ آف انٹرمیڈیٹ وسیکنڈری ایجوکیشن میرپور۔ سسٹم آفیسر، محکمہ سروسز اینڈ جنرل ایڈمنسٹریشن آزاد حکومت ریاست جموں وکشمیر مظفرآباد بغرض اشاعت سرکاری جریدہ۔ دفتر کاپی۔ | ے |
| 1.00 | lines/AJK_0475_p01_L70.png | i |  |
| 1.00 | lines/AJK_0475_p01_L59.png | 6- | 5۔ |
| 1.00 | lines/AJK_0475_p01_L52.png | (iv) | 1ا |
| 1.00 | lines/AJK_0475_p01_L31.png | () | 1 |
| 1.00 | lines/AJK_0475_p01_L14.png | (ج) | ت |
| 1.00 | lines/AJK_0448_p01_L06.png | 09-09-2021 | .211 -.9-39 ہ |
| 1.00 | lines/AJK_0383_p02_L34.png | (ساجد عزیز نور) سیکریٹری |  |
| 1.00 | lines/AJK_0383_p02_L07.png | ation |  |
| 1.00 | lines/AJK_0383_p02_L04.png | 9th | 6 |

### Top character confusions on Urdu lines: utrnet_large_w800_val_det

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 2141 |
| ∅ |   | 319 |
| ی | ∅ | 152 |
|   | ا | 130 |
| / |   | 130 |
| / | ∅ | 126 |
| ر | ∅ | 124 |
| / | ا | 101 |
| ا | ∅ | 99 |
| م | ∅ | 95 |
| س | ∅ | 93 |
| ہ | ∅ | 71 |
| و | ∅ | 69 |
| - | ∅ | 65 |
| ک | ∅ | 64 |
| - | ۔ | 62 |
| و | د | 61 |
| ن | ∅ | 61 |
| ٹ | ∅ | 54 |
| 0 | 2 | 53 |

### Top confusions on digit / Latin characters: utrnet_large_w800_val_det

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 94 |
| 0 | 2 | 81 |
| 2 | ∅ | 63 |
| 2 | 1 | 48 |
| 1 | ∅ | 46 |
| i | ∅ | 38 |
| 2 | 0 | 33 |
| 5 | ∅ | 33 |
| 0 |   | 31 |
| 1 | 2 | 27 |
| 0 | - | 25 |
| 0 | 1 | 23 |
| w | ∅ | 21 |
| 2 | - | 20 |
| n | ∅ | 20 |
| 0 | 9 | 20 |
| 5 | 3 | 19 |
| e | ∅ | 19 |
| 3 | ∅ | 19 |
| 2 | 3 | 18 |

### Worst 15 lines: utrnet_large_w800_val_det

| CER | crop | gold | pred |
|---|---|---|---|
| 1.33 | lines/AJK_0475_p01_L74.png | iii | ققلا |
| 1.30 | lines/AJK_0478_p01_L06.png | 14-02-2021 | 221- lc ۔ سعتم |
| 1.12 | lines/AJK_0144_p01_L10.png | 21/04/25 | ارم 59/ اح |
| 1.11 | lines/AJK_0102_p01_L26.png | 19/9/2025 | کدہد191 111 |
| 1.10 | lines/AJK_0448_p01_L06.png | 09-09-2021 | 2.211 -.9-و9 ہ |
| 1.00 | lines/AJK_0521_p01_L27.png | پرنسپل سٹاف آفیسر/ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ہائیر ایجوکیشن۔ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ایلیمنٹری اینڈ سیکنڈری ایجوکیشن۔ جناب چیئرمین آزاد جموں وکشمیر بورڈ آف انٹرمیڈیٹ وسیکنڈری ایجوکیشن میرپور۔ سسٹم آفیسر، محکمہ سروسز اینڈ جنرل ایڈمنسٹریشن آزاد حکومت ریاست جموں وکشمیر مظفرآباد بغرض اشاعت سرکاری جریدہ۔ دفتر کاپی۔ | ے |
| 1.00 | lines/AJK_0475_p01_L70.png | i |  |
| 1.00 | lines/AJK_0475_p01_L59.png | 6- | 5۔ |
| 1.00 | lines/AJK_0475_p01_L52.png | (iv) | 1ا |
| 1.00 | lines/AJK_0475_p01_L31.png | () | 1 |
| 1.00 | lines/AJK_0475_p01_L14.png | (ج) | ت |
| 1.00 | lines/AJK_0383_p02_L34.png | (ساجد عزیز نور) سیکریٹری |  |
| 1.00 | lines/AJK_0383_p02_L07.png | ation |  |
| 1.00 | lines/AJK_0383_p02_L04.png | 9th | 6 |
| 1.00 | lines/AJK_0351_p01_L12.png | 1- | ا۔ |

### Top character confusions on Urdu lines: tesseract_urd-eng_val

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 3919 |
| ا | ∅ | 2549 |
| ی | ∅ | 2284 |
| ر | ∅ | 2086 |
| م | ∅ | 1449 |
| و | ∅ | 1290 |
| ک | ∅ | 1204 |
| ن | ∅ | 1173 |
| ل | ∅ | 896 |
| ب | ∅ | 873 |
| س | ∅ | 869 |
| ہ | ∅ | 851 |
| ت | ∅ | 705 |
| ج | ∅ | 596 |
| د | ∅ | 594 |
| پ | ∅ | 502 |
| ٹ | ∅ | 459 |
| ے | ∅ | 447 |
| ئ | ∅ | 382 |
| ف | ∅ | 367 |

### Top confusions on digit / Latin characters: tesseract_urd-eng_val

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 147 |
| 1 | ∅ | 132 |
| 2 | ∅ | 118 |
| 5 | ∅ | 46 |
| 3 | ∅ | 43 |
| i | ∅ | 41 |
| 9 | ∅ | 27 |
| a | ∅ | 24 |
| 7 | ∅ | 22 |
| n | ∅ | 19 |
| e | ∅ | 18 |
| 1 | 4 | 16 |
| 6 | ∅ | 16 |
| 8 | ∅ | 16 |
| o | ∅ | 16 |
| 4 | ∅ | 15 |
| w | ∅ | 14 |
| 0 |   | 13 |
| l | ∅ | 12 |
| 2 | 0 | 12 |

### Worst 15 lines: tesseract_urd-eng_val

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/AJK_0383_p02_L53.png | 7- | Ny J |
| 2.00 | lines/AJK_0102_p01_L41.png | 7۔ | =r J |
| 1.50 | lines/AJK_0478_p01_L22.png | 4۔ | 0.1 |
| 1.50 | lines/AJK_0383_p02_L47.png | 4- | =f] |
| 1.50 | lines/AJK_0351_p01_L16.png | 4- | ایس |
| 1.50 | lines/AJK_0139_p02_L31.png | 6- | I 6] |
| 1.50 | lines/AJK_0102_p01_L01.png | 43 | رین |
| 1.50 | lines/AJK_0056_p01_L33.png | 7- | oii |
| 1.50 | lines/AJK_0054_p01_L34.png | 7۔ | odd |
| 1.33 | lines/AJK_0054_p01_L41.png | 11۔ | 4 ہے |
| 1.29 | lines/AJK_0351_p01_L07.png | 4648-53 | چک> ۔614) |
| 1.20 | lines/AJK_0116_p01_L34.png | داخلہ | راغ )ڑل |
| 1.00 | lines/AJK_0521_p01_L27.png | پرنسپل سٹاف آفیسر/ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ہائیر ایجوکیشن۔ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ایلیمنٹری اینڈ سیکنڈری ایجوکیشن۔ جناب چیئرمین آزاد جموں وکشمیر بورڈ آف انٹرمیڈیٹ وسیکنڈری ایجوکیشن میرپور۔ سسٹم آفیسر، محکمہ سروسز اینڈ جنرل ایڈمنسٹریشن آزاد حکومت ریاست جموں وکشمیر مظفرآباد بغرض اشاعت سرکاری جریدہ۔ دفتر کاپی۔ |  |
| 1.00 | lines/AJK_0521_p01_L19.png | (کبیر زادہ خان) سیکشن آفیسر ہائیر ایجوکیشن 07/5/2020 |  |
| 1.00 | lines/AJK_0521_p01_L06.png | نوٹیفکیشن:۔ |  |

### Top character confusions on Urdu lines: tesseract_eng_val

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 4829 |
| ا | ∅ | 3900 |
| ر | ∅ | 2847 |
| ی | ∅ | 2819 |
| م | ∅ | 1906 |
| و | ∅ | 1796 |
| ک | ∅ | 1592 |
| ن | ∅ | 1534 |
| ب | ∅ | 1127 |
| ل | ∅ | 1123 |
| س | ∅ | 1063 |
| ہ | ∅ | 982 |
| ت | ∅ | 862 |
| د | ∅ | 804 |
| ج | ∅ | 763 |
| پ | ∅ | 601 |
| ٹ | ∅ | 594 |
| ے | ∅ | 561 |
| ف | ∅ | 494 |
| ش | ∅ | 429 |

### Top confusions on digit / Latin characters: tesseract_eng_val

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 209 |
| 2 | ∅ | 158 |
| 1 | ∅ | 143 |
| 5 | ∅ | 72 |
| 3 | ∅ | 60 |
| i | ∅ | 42 |
| 7 | ∅ | 34 |
| 6 | ∅ | 29 |
| 9 | ∅ | 29 |
| 4 | ∅ | 27 |
| n | ∅ | 25 |
| a | ∅ | 24 |
| 8 | ∅ | 23 |
| e | ∅ | 20 |
| l | ∅ | 17 |
| w | ∅ | 17 |
| c | ∅ | 14 |
| s | ∅ | 14 |
| O | ∅ | 14 |
| t | ∅ | 13 |

### Worst 15 lines: tesseract_eng_val

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/AJK_0484_p01_L19.png | نوٹ: | : od Gud |
| 2.00 | lines/AJK_0383_p02_L53.png | 7- | Ny J |
| 2.00 | lines/AJK_0102_p01_L41.png | 7۔ | =r J |
| 1.56 | lines/AJK_0475_p01_L02.png | نوٹیفکیشن | Cutie betnd nd |
| 1.50 | lines/AJK_0383_p02_L47.png | 4- | =f] |
| 1.50 | lines/AJK_0139_p02_L31.png | 6- | I 6] |
| 1.50 | lines/AJK_0106_p01_L11.png | 2۔ | i 4 |
| 1.50 | lines/AJK_0056_p01_L33.png | 7- | oii |
| 1.50 | lines/AJK_0056_p01_L30.png | 6- | re. |
| 1.50 | lines/AJK_0054_p01_L34.png | 7۔ | odd |
| 1.41 | lines/AJK_0139_p02_L36.png | مضامین/گروپ کی تبدیلی۔ | «(gui cuts] (gum wid sm / ind WED |
| 1.33 | lines/AJK_0102_p01_L55.png | 14۔ | BRT} |
| 1.25 | lines/AJK_0351_p01_L06.png | رجسٹریشن | . 2 plus 8 |
| 1.20 | lines/AJK_0139_p02_L30.png | ادارہ سے ادارہ مائیگریشن۔ | «utinl yetel a0 © 310] mi 0 300) |
| 1.12 | lines/AJK_0383_p02_L25.png | ادارہ سے ادارہ مائیگریشن۔ | Cound uted a) 0 3lal mi © 318) |

### Top character confusions on Urdu lines: hybrid_utrnet_w400_tesseract_eng_val

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 2721 |
| ∅ |   | 275 |
|   | ا | 168 |
| ی | ∅ | 167 |
| / |   | 165 |
| ر | ∅ | 145 |
| / | ∅ | 140 |
| م | ∅ | 135 |
| و | د | 128 |
| س | ∅ | 114 |
| ا | ∅ | 111 |
| ہ | ∅ | 109 |
| / | ا | 107 |
| و | ∅ | 79 |
| ک | ∅ | 73 |
| ن | ∅ | 70 |
| - | ∅ | 62 |
| - | ۔ | 60 |
| ۔ | ∅ | 60 |
| پ | ی | 58 |

### Top confusions on digit / Latin characters: hybrid_utrnet_w400_tesseract_eng_val

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | 2 | 65 |
| 0 | ∅ | 65 |
| 2 | ∅ | 44 |
| 1 | ∅ | 41 |
| 0 |   | 35 |
| 2 | 0 | 34 |
| 2 | 1 | 31 |
| i | ∅ | 25 |
| 1 | 2 | 24 |
| 5 | ∅ | 24 |
| 2 |   | 18 |
| 3 | ∅ | 18 |
| 2 | 6 | 17 |
| a | ∅ | 17 |
| n | ∅ | 15 |
| w | ∅ | 15 |
| 0 | 1 | 15 |
| 1 |   | 14 |
| 0 | 5 | 14 |
| 9 | ∅ | 14 |

### Worst 15 lines: hybrid_utrnet_w400_tesseract_eng_val

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/AJK_0383_p02_L53.png | 7- | Ny J |
| 2.00 | lines/AJK_0102_p01_L41.png | 7۔ | =r J |
| 1.50 | lines/AJK_0383_p02_L47.png | 4- | =f] |
| 1.50 | lines/AJK_0139_p02_L31.png | 6- | I 6] |
| 1.50 | lines/AJK_0106_p01_L11.png | 2۔ | i 4 |
| 1.50 | lines/AJK_0056_p01_L33.png | 7- | oii |
| 1.50 | lines/AJK_0056_p01_L30.png | 6- | re. |
| 1.33 | lines/AJK_0475_p01_L74.png | iii | ققلا |
| 1.33 | lines/AJK_0102_p01_L55.png | 14۔ | BRT} |
| 1.20 | lines/AJK_0478_p01_L06.png | 14-02-2021 | 2211- lc - سعتع |
| 1.14 | lines/AJK_0056_p01_L18.png | 05827-960005-6 | ملہاری00096277.7 1 |
| 1.12 | lines/AJK_0144_p01_L10.png | 21/04/25 | "رم 59/ اح |
| 1.11 | lines/AJK_0102_p01_L26.png | 19/9/2025 | کدد191 1111 |
| 1.00 | lines/AJK_0521_p01_L27.png | پرنسپل سٹاف آفیسر/ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ہائیر ایجوکیشن۔ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ایلیمنٹری اینڈ سیکنڈری ایجوکیشن۔ جناب چیئرمین آزاد جموں وکشمیر بورڈ آف انٹرمیڈیٹ وسیکنڈری ایجوکیشن میرپور۔ سسٹم آفیسر، محکمہ سروسز اینڈ جنرل ایڈمنسٹریشن آزاد حکومت ریاست جموں وکشمیر مظفرآباد بغرض اشاعت سرکاری جریدہ۔ دفتر کاپی۔ | ے |
| 1.00 | lines/AJK_0484_p01_L47.png | 9- | _9 |

### Top character confusions on Urdu lines: hybrid_utrnet_w800_tesseract_eng_val

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 2142 |
| ∅ |   | 319 |
| ی | ∅ | 151 |
|   | ا | 130 |
| / |   | 130 |
| / | ∅ | 126 |
| ر | ∅ | 123 |
| / | ا | 101 |
| ا | ∅ | 101 |
| م | ∅ | 95 |
| س | ∅ | 93 |
| ہ | ∅ | 71 |
| و | ∅ | 69 |
| ک | ∅ | 63 |
| - | ∅ | 62 |
| - | ۔ | 62 |
| و | د | 61 |
| ن | ∅ | 61 |
| ٹ | ∅ | 54 |
| ب | ∅ | 52 |

### Top confusions on digit / Latin characters: hybrid_utrnet_w800_tesseract_eng_val

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | 2 | 58 |
| 0 | ∅ | 57 |
| 2 | ∅ | 51 |
| 2 | 1 | 39 |
| 1 | ∅ | 39 |
| i | ∅ | 31 |
| 0 |   | 28 |
| 2 | 0 | 26 |
| 0 | - | 24 |
| 5 | ∅ | 22 |
| 1 | 2 | 22 |
| w | ∅ | 21 |
| n | ∅ | 20 |
| 2 | - | 19 |
| 0 | 1 | 19 |
| e | ∅ | 17 |
| a | ∅ | 17 |
| 3 | ∅ | 15 |
| c | ∅ | 14 |
| O | ∅ | 14 |

### Worst 15 lines: hybrid_utrnet_w800_tesseract_eng_val

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/AJK_0383_p02_L53.png | 7- | Ny J |
| 2.00 | lines/AJK_0102_p01_L41.png | 7۔ | =r J |
| 1.50 | lines/AJK_0383_p02_L47.png | 4- | =f] |
| 1.50 | lines/AJK_0139_p02_L31.png | 6- | I 6] |
| 1.50 | lines/AJK_0106_p01_L11.png | 2۔ | i 4 |
| 1.50 | lines/AJK_0056_p01_L33.png | 7- | oii |
| 1.50 | lines/AJK_0056_p01_L30.png | 6- | re. |
| 1.33 | lines/AJK_0475_p01_L74.png | iii | ققلا |
| 1.33 | lines/AJK_0102_p01_L55.png | 14۔ | BRT} |
| 1.30 | lines/AJK_0478_p01_L06.png | 14-02-2021 | 221- lc ۔ سعتم |
| 1.12 | lines/AJK_0144_p01_L10.png | 21/04/25 | ارم 59/ اح |
| 1.11 | lines/AJK_0102_p01_L26.png | 19/9/2025 | کدہد191 111 |
| 1.10 | lines/AJK_0448_p01_L06.png | 09-09-2021 | 2.211 -.9-و9 ہ |
| 1.00 | lines/AJK_0521_p01_L27.png | پرنسپل سٹاف آفیسر/ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ہائیر ایجوکیشن۔ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ایلیمنٹری اینڈ سیکنڈری ایجوکیشن۔ جناب چیئرمین آزاد جموں وکشمیر بورڈ آف انٹرمیڈیٹ وسیکنڈری ایجوکیشن میرپور۔ سسٹم آفیسر، محکمہ سروسز اینڈ جنرل ایڈمنسٹریشن آزاد حکومت ریاست جموں وکشمیر مظفرآباد بغرض اشاعت سرکاری جریدہ۔ دفتر کاپی۔ | ے |
| 1.00 | lines/AJK_0484_p01_L47.png | 9- | _9 |

### Top character confusions on Urdu lines: hybrid_final_val

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 2145 |
| ∅ |   | 319 |
| ی | ∅ | 151 |
|   | ا | 130 |
| / |   | 130 |
| / | ∅ | 126 |
| ر | ∅ | 123 |
| ا | ∅ | 104 |
| / | ا | 101 |
| م | ∅ | 95 |
| س | ∅ | 93 |
| ہ | ∅ | 71 |
| و | ∅ | 69 |
| ک | ∅ | 63 |
| - | ۔ | 62 |
| و | د | 61 |
| ن | ∅ | 61 |
| - | ∅ | 59 |
| ٹ | ∅ | 54 |
| ب | ∅ | 52 |

### Top confusions on digit / Latin characters: hybrid_final_val

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 55 |
| 0 | 2 | 54 |
| 2 | ∅ | 46 |
| 2 | 1 | 38 |
| 1 | ∅ | 37 |
| i | ∅ | 29 |
| 0 |   | 28 |
| 2 | 0 | 26 |
| 0 | - | 22 |
| 1 | 2 | 22 |
| w | ∅ | 21 |
| 5 | ∅ | 20 |
| 2 | - | 19 |
| 0 | 1 | 19 |
| n | ∅ | 19 |
| e | ∅ | 15 |
| a | ∅ | 15 |
| 3 | ∅ | 15 |
| c | ∅ | 14 |
| O | ∅ | 14 |

### Worst 15 lines: hybrid_final_val

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/AJK_0383_p02_L53.png | 7- | Ny J |
| 2.00 | lines/AJK_0102_p01_L41.png | 7۔ | =r J |
| 1.50 | lines/AJK_0383_p02_L47.png | 4- | =f] |
| 1.50 | lines/AJK_0139_p02_L31.png | 6- | I 6] |
| 1.50 | lines/AJK_0106_p01_L11.png | 2۔ | i 4 |
| 1.50 | lines/AJK_0056_p01_L33.png | 7- | oii |
| 1.50 | lines/AJK_0056_p01_L30.png | 6- | re. |
| 1.33 | lines/AJK_0475_p01_L74.png | iii | ققلا |
| 1.33 | lines/AJK_0102_p01_L55.png | 14۔ | BRT} |
| 1.30 | lines/AJK_0478_p01_L06.png | 14-02-2021 | 221- lc ۔ سعتم |
| 1.12 | lines/AJK_0144_p01_L10.png | 21/04/25 | ارم 59/ اح |
| 1.11 | lines/AJK_0102_p01_L26.png | 19/9/2025 | کدہد191 111 |
| 1.10 | lines/AJK_0448_p01_L06.png | 09-09-2021 | 2.211 -.9-و9 ہ |
| 1.00 | lines/AJK_0521_p01_L27.png | پرنسپل سٹاف آفیسر/ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ہائیر ایجوکیشن۔ پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری ایلیمنٹری اینڈ سیکنڈری ایجوکیشن۔ جناب چیئرمین آزاد جموں وکشمیر بورڈ آف انٹرمیڈیٹ وسیکنڈری ایجوکیشن میرپور۔ سسٹم آفیسر، محکمہ سروسز اینڈ جنرل ایڈمنسٹریشن آزاد حکومت ریاست جموں وکشمیر مظفرآباد بغرض اشاعت سرکاری جریدہ۔ دفتر کاپی۔ | ے |
| 1.00 | lines/AJK_0484_p01_L47.png | 9- | _9 |

### Top character confusions on Urdu lines: original_gold

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 1194 |
| ∅ |   | 751 |
| ی | ∅ | 173 |
|   | ا | 124 |
| ن | ∅ | 122 |
| م | ∅ | 118 |
| ر | ∅ | 114 |
| / |   | 114 |
| س | ∅ | 106 |
| پ | ی | 106 |
| ہ | ∅ | 104 |
| ا | ∅ | 102 |
| پ | ب | 95 |
| ک | ∅ | 95 |
| ∅ | ا | 94 |
| ٹ | ∅ | 82 |
| ۔ | ∅ | 82 |
| ڈ | د | 81 |
| و | ∅ | 70 |
| / | ∅ | 65 |

### Top confusions on digit / Latin characters: original_gold

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 2 | ∅ | 34 |
| 0 | ∅ | 21 |
| ∅ | - | 16 |
| 1 | ∅ | 15 |
| 2 | - | 14 |
| 6 | - | 12 |
| 1 | _ | 11 |
| 1 | - | 11 |
| 1 | 2 | 11 |
| w | ∅ | 10 |
| 4 | ∅ | 10 |
| 5 | ∅ | 10 |
| 2 | 1 | 9 |
| 1 | 0 | 8 |
| 5 | - | 8 |
| 8 | - | 8 |
| e | ∅ | 7 |
| 0 | 1 | 7 |
| 3 | - | 7 |
| 3 | ∅ | 7 |

### Worst 15 lines: original_gold

| CER | crop | gold | pred |
|---|---|---|---|
| 1.56 | lines/AJK_0116_p02_L26.png | (محمد مسعود چوہدری) 13-8-25 | الا . کا الا الم الا الم الم الم الم الم الم ال |
| 1.27 | lines/AJK_0063_p01_L19.png | (وقاص احمد) | رار کرد میرارد(وقاص احمد) |
| 1.18 | lines/AJK_0106_p01_L02.png | نمبر بورڈ/ انٹر/ 9393-9418 /مورخہ 17-09-2025 | الم بورد الراکا 17-09-2025 مورد 2025 مورد 2025 مورد المراکا 17-09 |
| 1.03 | lines/AJK_0116_p02_L03.png | 11 تبدیلی مرکز فیس-/3000 روپے، تبدیلی گروپ فیس-/3000 روپے اور تبدیلی مضمون-/1500 روپے فی مضمون مقرر ہے۔ تبدیلی گروپ/ مضامین کا پروسیس Online ہوگا اور داخلہ فیس جمع | عبونا ن ارتید پر میرون سرہ میرون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کا |
| 1.00 | lines/AJK_0484_p01_L47.png | 9- | _9 |
| 1.00 | lines/AJK_0484_p01_L45.png | 8- | -8 |
| 1.00 | lines/AJK_0484_p01_L43.png | 7- | -7 |
| 1.00 | lines/AJK_0484_p01_L41.png | 6- | -6 |
| 1.00 | lines/AJK_0484_p01_L39.png | 5- | _5 |
| 1.00 | lines/AJK_0484_p01_L37.png | 4- | _4 |
| 1.00 | lines/AJK_0484_p01_L35.png | 3- | _3 |
| 1.00 | lines/AJK_0484_p01_L33.png | 2- | _2 |
| 1.00 | lines/AJK_0484_p01_L29.png | مورخہ /2021 | 2021مورفتہ |
| 1.00 | lines/AJK_0484_p01_L23.png | 2- | _2 |
| 1.00 | lines/AJK_0484_p01_L21.png | 1- | _1 |
