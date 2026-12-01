# OCR evaluation

Systems: utrnet_large_w800_test_det, tesseract_urd-eng_test, tesseract_eng_test, hybrid_final_test, original_gold  
Reference: human-verified text (results/ocr/verified_lines_excl_pending14.tsv): 4383 usable lines, 66 excluded/illegible  
Lines scored: 2493 (crops present in every prediction file, minus 0 with an empty reference)  
Line accounting: 2493 lines in every prediction file = 2493 scored + 0 empty reference + 0 suspect reference (excluded by heuristic, awaiting human correction)  
CER / WER = total edits (S+D+I) / total reference characters / words over all lines (micro); NED = mean of per-line edit / max(len(ref), len(pred)); can exceed 100% when the OCR inserts text  
Normalisation: full (see eval_ocr.py docstring)

### Review coverage (every line of the split is accounted for)

| split | lines | gold_ok | utrnet_ok | corrected | exclude | illegible | conflict | unreviewed | scored here |
|---|---|---|---|---|---|---|---|---|---|
| test | 2546 | 671 | 289 | 1533 | 31 | 8 | 0 | 14 | 2493 |

`original_gold` row = the original annotation scored against the verified text (annotation error rate, Evaluation A). Other rows = OCR error rate (Evaluation B).

### Overall

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| all | utrnet_large_w800_test_det | 2493 | 15.7 | 13.1 | 51.3 | 0.241 | 19.9 |
| all | tesseract_urd-eng_test | 2493 | 69.6 | 72.1 | 96.2 | 0.619 | 12.4 |
| all | tesseract_eng_test | 2493 | 88.4 | 93.7 | 99.1 | 0.760 | 13.0 |
| all | hybrid_final_test | 2493 | 13.8 | 10.9 | 49.6 | 0.166 | 28.8 |
| all | original_gold | 2493 | 18.0 | 16.1 | 57.0 | 0.164 | 28.0 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test | utrnet_large_w800_test_det | 2493 | 15.7 | 13.1 | 51.3 | 0.241 | 19.9 |
| test | tesseract_urd-eng_test | 2493 | 69.6 | 72.1 | 96.2 | 0.619 | 12.4 |
| test | tesseract_eng_test | 2493 | 88.4 | 93.7 | 99.1 | 0.760 | 13.0 |
| test | hybrid_final_test | 2493 | 13.8 | 10.9 | 49.6 | 0.166 | 28.8 |
| test | original_gold | 2493 | 18.0 | 16.1 | 57.0 | 0.164 | 28.0 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / photo | utrnet_large_w800_test_det | 1087 | 13.2 | 10.3 | 49.3 | 0.228 | 17.0 |
| test / photo | tesseract_urd-eng_test | 1087 | 69.9 | 72.6 | 97.4 | 0.647 | 8.0 |
| test / photo | tesseract_eng_test | 1087 | 89.0 | 94.6 | 100.7 | 0.789 | 9.0 |
| test / photo | hybrid_final_test | 1087 | 12.1 | 9.0 | 49.1 | 0.175 | 23.1 |
| test / photo | original_gold | 1087 | 15.1 | 12.8 | 55.6 | 0.162 | 22.2 |
| test / scan | utrnet_large_w800_test_det | 1406 | 17.6 | 15.3 | 52.9 | 0.251 | 22.1 |
| test / scan | tesseract_urd-eng_test | 1406 | 69.4 | 71.7 | 95.2 | 0.598 | 15.7 |
| test / scan | tesseract_eng_test | 1406 | 87.9 | 93.1 | 97.9 | 0.737 | 16.1 |
| test / scan | hybrid_final_test | 1406 | 15.0 | 12.3 | 50.0 | 0.160 | 33.2 |
| test / scan | original_gold | 1406 | 20.3 | 18.6 | 58.0 | 0.166 | 32.4 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field | utrnet_large_w800_test_det | 162 | 14.5 | 11.8 | 49.5 | 0.215 | 11.7 |
| test / hw_field | tesseract_urd-eng_test | 162 | 64.9 | 67.8 | 94.6 | 0.615 | 10.5 |
| test / hw_field | tesseract_eng_test | 162 | 86.8 | 92.5 | 98.8 | 0.768 | 11.1 |
| test / hw_field | hybrid_final_test | 162 | 13.0 | 10.1 | 48.2 | 0.167 | 17.3 |
| test / hw_field | original_gold | 162 | 13.1 | 11.9 | 41.2 | 0.153 | 21.0 |
| test / num_latin | utrnet_large_w800_test_det | 566 | 73.9 | 74.1 | 96.8 | 0.598 | 16.3 |
| test / num_latin | tesseract_urd-eng_test | 566 | 22.3 | 22.5 | 46.6 | 0.320 | 50.2 |
| test / num_latin | tesseract_eng_test | 566 | 18.2 | 18.1 | 44.2 | 0.283 | 54.1 |
| test / num_latin | hybrid_final_test | 566 | 20.3 | 20.2 | 45.1 | 0.291 | 53.9 |
| test / num_latin | original_gold | 566 | 4.9 | 4.9 | 14.2 | 0.124 | 82.2 |
| test / urdu | utrnet_large_w800_test_det | 1765 | 13.7 | 10.7 | 49.8 | 0.128 | 21.8 |
| test / urdu | tesseract_urd-eng_test | 1765 | 71.8 | 74.7 | 98.2 | 0.715 | 0.4 |
| test / urdu | tesseract_eng_test | 1765 | 91.2 | 97.1 | 101.2 | 0.912 | 0.0 |
| test / urdu | hybrid_final_test | 1765 | 13.6 | 10.6 | 49.9 | 0.126 | 21.8 |
| test / urdu | original_gold | 1765 | 19.0 | 17.0 | 60.3 | 0.178 | 11.2 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / digits_only | utrnet_large_w800_test_det | 490 | 64.1 | 62.9 | 87.0 | 0.564 | 20.6 |
| test / digits_only | tesseract_urd-eng_test | 490 | 25.3 | 24.6 | 58.1 | 0.330 | 50.6 |
| test / digits_only | tesseract_eng_test | 490 | 19.0 | 18.3 | 53.5 | 0.288 | 54.5 |
| test / digits_only | hybrid_final_test | 490 | 20.0 | 19.4 | 54.1 | 0.293 | 54.5 |
| test / digits_only | original_gold | 490 | 7.1 | 6.9 | 19.9 | 0.140 | 81.2 |
| test / latin_only | utrnet_large_w800_test_det | 102 | 86.5 | 90.1 | 111.4 | 0.737 | 0.0 |
| test / latin_only | tesseract_urd-eng_test | 102 | 18.0 | 18.5 | 29.0 | 0.268 | 51.0 |
| test / latin_only | tesseract_eng_test | 102 | 15.9 | 16.1 | 27.8 | 0.225 | 55.9 |
| test / latin_only | hybrid_final_test | 102 | 19.2 | 19.8 | 29.0 | 0.257 | 54.9 |
| test / latin_only | original_gold | 102 | 1.6 | 1.6 | 4.6 | 0.018 | 90.2 |
| test / urdu+digits | utrnet_large_w800_test_det | 722 | 14.9 | 11.9 | 52.9 | 0.186 | 7.6 |
| test / urdu+digits | tesseract_urd-eng_test | 722 | 70.4 | 73.0 | 98.7 | 0.691 | 0.0 |
| test / urdu+digits | tesseract_eng_test | 722 | 90.0 | 95.7 | 101.1 | 0.869 | 0.0 |
| test / urdu+digits | hybrid_final_test | 722 | 14.6 | 11.6 | 53.1 | 0.177 | 7.6 |
| test / urdu+digits | original_gold | 722 | 21.1 | 19.3 | 65.0 | 0.216 | 2.5 |
| test / urdu+latin | utrnet_large_w800_test_det | 285 | 20.7 | 17.9 | 59.0 | 0.196 | 0.0 |
| test / urdu+latin | tesseract_urd-eng_test | 285 | 72.1 | 75.3 | 96.4 | 0.706 | 0.0 |
| test / urdu+latin | tesseract_eng_test | 285 | 88.9 | 94.5 | 99.2 | 0.883 | 0.0 |
| test / urdu+latin | hybrid_final_test | 285 | 20.8 | 18.0 | 59.0 | 0.198 | 0.0 |
| test / urdu+latin | original_gold | 285 | 18.7 | 16.9 | 55.5 | 0.180 | 1.8 |
| test / urdu_only | utrnet_large_w800_test_det | 894 | 6.9 | 3.8 | 39.2 | 0.065 | 38.0 |
| test / urdu_only | tesseract_urd-eng_test | 894 | 71.9 | 74.8 | 98.2 | 0.731 | 0.9 |
| test / urdu_only | tesseract_eng_test | 894 | 93.5 | 99.9 | 102.5 | 0.951 | 0.0 |
| test / urdu_only | hybrid_final_test | 894 | 6.9 | 3.8 | 39.2 | 0.067 | 38.0 |
| test / urdu_only | original_gold | 894 | 15.1 | 13.0 | 53.1 | 0.148 | 20.6 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / 12.5-25 | utrnet_large_w800_test_det | 621 | 13.1 | 10.1 | 50.3 | 0.157 | 3.4 |
| test / 12.5-25 | tesseract_urd-eng_test | 621 | 70.4 | 73.3 | 96.8 | 0.667 | 1.3 |
| test / 12.5-25 | tesseract_eng_test | 621 | 89.9 | 95.9 | 100.8 | 0.866 | 1.6 |
| test / 12.5-25 | hybrid_final_test | 621 | 12.3 | 9.2 | 49.7 | 0.131 | 5.0 |
| test / 12.5-25 | original_gold | 621 | 16.7 | 14.6 | 57.1 | 0.163 | 5.5 |
| test / <=12.5 | utrnet_large_w800_test_det | 1702 | 20.6 | 18.8 | 52.5 | 0.277 | 27.8 |
| test / <=12.5 | tesseract_urd-eng_test | 1702 | 73.0 | 74.3 | 98.4 | 0.604 | 17.2 |
| test / <=12.5 | tesseract_eng_test | 1702 | 87.7 | 90.9 | 97.9 | 0.715 | 18.0 |
| test / <=12.5 | hybrid_final_test | 1702 | 17.4 | 15.1 | 49.7 | 0.184 | 39.9 |
| test / <=12.5 | original_gold | 1702 | 22.7 | 20.3 | 65.3 | 0.168 | 38.2 |
| test / >25 | utrnet_large_w800_test_det | 170 | 14.3 | 11.2 | 52.0 | 0.176 | 0.6 |
| test / >25 | tesseract_urd-eng_test | 170 | 62.3 | 65.7 | 91.6 | 0.595 | 4.1 |
| test / >25 | tesseract_eng_test | 170 | 85.7 | 93.2 | 97.1 | 0.821 | 4.1 |
| test / >25 | hybrid_final_test | 170 | 11.5 | 8.1 | 49.2 | 0.116 | 4.7 |
| test / >25 | original_gold | 170 | 13.9 | 12.7 | 44.8 | 0.132 | 7.6 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field / 12.5-25 | utrnet_large_w800_test_det | 71 | 11.1 | 8.1 | 44.2 | 0.121 | 0.0 |
| test / hw_field / 12.5-25 | tesseract_urd-eng_test | 71 | 65.7 | 68.9 | 94.3 | 0.649 | 0.0 |
| test / hw_field / 12.5-25 | tesseract_eng_test | 71 | 88.7 | 95.2 | 99.5 | 0.882 | 0.0 |
| test / hw_field / 12.5-25 | hybrid_final_test | 71 | 11.1 | 8.1 | 44.2 | 0.121 | 0.0 |
| test / hw_field / 12.5-25 | original_gold | 71 | 10.9 | 9.6 | 38.9 | 0.119 | 5.6 |
| test / hw_field / <=12.5 | utrnet_large_w800_test_det | 75 | 25.5 | 24.2 | 61.6 | 0.299 | 25.3 |
| test / hw_field / <=12.5 | tesseract_urd-eng_test | 75 | 70.5 | 70.7 | 104.6 | 0.601 | 20.0 |
| test / hw_field / <=12.5 | tesseract_eng_test | 75 | 84.4 | 85.7 | 101.0 | 0.663 | 21.3 |
| test / hw_field / <=12.5 | hybrid_final_test | 75 | 21.7 | 20.0 | 58.3 | 0.218 | 34.7 |
| test / hw_field / <=12.5 | original_gold | 75 | 23.8 | 22.2 | 54.1 | 0.191 | 37.3 |
| test / hw_field / >25 | utrnet_large_w800_test_det | 16 | 17.8 | 14.3 | 59.5 | 0.234 | 0.0 |
| test / hw_field / >25 | tesseract_urd-eng_test | 16 | 57.8 | 61.2 | 88.5 | 0.533 | 12.5 |
| test / hw_field / >25 | tesseract_eng_test | 16 | 81.9 | 88.6 | 94.8 | 0.758 | 12.5 |
| test / hw_field / >25 | hybrid_final_test | 16 | 12.9 | 8.7 | 54.8 | 0.127 | 12.5 |
| test / hw_field / >25 | original_gold | 16 | 12.5 | 11.2 | 40.5 | 0.120 | 12.5 |
| test / num_latin / 12.5-25 | utrnet_large_w800_test_det | 18 | 90.4 | 93.7 | 127.3 | 0.903 | 0.0 |
| test / num_latin / 12.5-25 | tesseract_urd-eng_test | 18 | 9.0 | 9.7 | 24.7 | 0.081 | 38.9 |
| test / num_latin / 12.5-25 | tesseract_eng_test | 18 | 4.9 | 5.0 | 22.1 | 0.042 | 55.6 |
| test / num_latin / 12.5-25 | hybrid_final_test | 18 | 14.0 | 15.0 | 26.0 | 0.144 | 55.6 |
| test / num_latin / 12.5-25 | original_gold | 18 | 0.5 | 0.5 | 2.6 | 0.004 | 94.4 |
| test / num_latin / <=12.5 | utrnet_large_w800_test_det | 538 | 67.5 | 66.4 | 90.8 | 0.583 | 17.1 |
| test / num_latin / <=12.5 | tesseract_urd-eng_test | 538 | 30.5 | 29.5 | 58.2 | 0.334 | 50.6 |
| test / num_latin / <=12.5 | tesseract_eng_test | 538 | 25.4 | 24.2 | 55.4 | 0.296 | 54.1 |
| test / num_latin / <=12.5 | hybrid_final_test | 538 | 26.4 | 25.2 | 56.1 | 0.301 | 53.9 |
| test / num_latin / <=12.5 | original_gold | 538 | 7.0 | 6.9 | 18.8 | 0.131 | 81.4 |
| test / num_latin / >25 | utrnet_large_w800_test_det | 10 | 85.5 | 92.4 | 105.7 | 0.857 | 0.0 |
| test / num_latin / >25 | tesseract_urd-eng_test | 10 | 1.2 | 1.5 | 5.7 | 0.012 | 50.0 |
| test / num_latin / >25 | tesseract_eng_test | 10 | 1.2 | 1.5 | 5.7 | 0.012 | 50.0 |
| test / num_latin / >25 | hybrid_final_test | 10 | 1.2 | 1.5 | 5.7 | 0.012 | 50.0 |
| test / num_latin / >25 | original_gold | 10 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| test / urdu / 12.5-25 | utrnet_large_w800_test_det | 532 | 12.6 | 9.3 | 50.6 | 0.137 | 3.9 |
| test / urdu / 12.5-25 | tesseract_urd-eng_test | 532 | 71.8 | 74.7 | 97.8 | 0.689 | 0.2 |
| test / urdu / 12.5-25 | tesseract_eng_test | 532 | 91.0 | 97.1 | 101.6 | 0.891 | 0.0 |
| test / urdu / 12.5-25 | hybrid_final_test | 532 | 12.5 | 9.2 | 50.7 | 0.132 | 3.9 |
| test / urdu / 12.5-25 | original_gold | 532 | 17.7 | 15.5 | 60.3 | 0.174 | 2.4 |
| test / urdu / <=12.5 | utrnet_large_w800_test_det | 1089 | 16.6 | 14.1 | 48.6 | 0.125 | 33.3 |
| test / urdu / <=12.5 | tesseract_urd-eng_test | 1089 | 76.5 | 78.6 | 101.7 | 0.738 | 0.6 |
| test / urdu / <=12.5 | tesseract_eng_test | 1089 | 92.9 | 97.3 | 101.6 | 0.925 | 0.0 |
| test / urdu / <=12.5 | hybrid_final_test | 1089 | 16.5 | 13.9 | 48.7 | 0.124 | 33.3 |
| test / urdu / <=12.5 | original_gold | 1089 | 23.9 | 21.5 | 70.1 | 0.185 | 16.9 |
| test / urdu / >25 | utrnet_large_w800_test_det | 144 | 11.7 | 8.2 | 49.8 | 0.122 | 0.7 |
| test / urdu / >25 | tesseract_urd-eng_test | 144 | 64.6 | 68.2 | 94.3 | 0.642 | 0.0 |
| test / urdu / >25 | tesseract_eng_test | 144 | 88.7 | 96.6 | 99.8 | 0.884 | 0.0 |
| test / urdu / >25 | hybrid_final_test | 144 | 11.7 | 8.2 | 49.8 | 0.122 | 0.7 |
| test / urdu / >25 | original_gold | 144 | 14.4 | 13.2 | 46.4 | 0.143 | 0.7 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field / photo | utrnet_large_w800_test_det | 95 | 12.0 | 9.1 | 46.4 | 0.159 | 13.7 |
| test / hw_field / photo | tesseract_urd-eng_test | 95 | 66.7 | 69.8 | 94.7 | 0.645 | 7.4 |
| test / hw_field / photo | tesseract_eng_test | 95 | 88.9 | 95.0 | 99.9 | 0.804 | 8.4 |
| test / hw_field / photo | hybrid_final_test | 95 | 11.8 | 8.8 | 46.5 | 0.159 | 12.6 |
| test / hw_field / photo | original_gold | 95 | 12.5 | 11.4 | 41.0 | 0.141 | 18.9 |
| test / hw_field / scan | utrnet_large_w800_test_det | 67 | 18.9 | 16.6 | 55.4 | 0.294 | 9.0 |
| test / hw_field / scan | tesseract_urd-eng_test | 67 | 61.8 | 64.2 | 94.3 | 0.572 | 14.9 |
| test / hw_field / scan | tesseract_eng_test | 67 | 83.0 | 88.1 | 96.6 | 0.717 | 14.9 |
| test / hw_field / scan | hybrid_final_test | 67 | 15.1 | 12.3 | 51.4 | 0.178 | 23.9 |
| test / hw_field / scan | original_gold | 67 | 14.3 | 12.8 | 41.6 | 0.169 | 23.9 |
| test / num_latin / photo | utrnet_large_w800_test_det | 191 | 72.0 | 70.9 | 97.2 | 0.631 | 11.5 |
| test / num_latin / photo | tesseract_urd-eng_test | 191 | 37.8 | 36.4 | 78.2 | 0.401 | 40.3 |
| test / num_latin / photo | tesseract_eng_test | 191 | 31.8 | 29.9 | 74.5 | 0.345 | 47.1 |
| test / num_latin / photo | hybrid_final_test | 191 | 33.1 | 31.0 | 76.4 | 0.354 | 46.6 |
| test / num_latin / photo | original_gold | 191 | 6.3 | 6.3 | 21.8 | 0.155 | 77.0 |
| test / num_latin / scan | utrnet_large_w800_test_det | 375 | 74.8 | 75.7 | 96.6 | 0.582 | 18.7 |
| test / num_latin / scan | tesseract_urd-eng_test | 375 | 15.4 | 16.0 | 34.3 | 0.279 | 55.2 |
| test / num_latin / scan | tesseract_eng_test | 375 | 12.2 | 12.5 | 32.5 | 0.251 | 57.6 |
| test / num_latin / scan | hybrid_final_test | 375 | 14.6 | 15.1 | 33.0 | 0.259 | 57.6 |
| test / num_latin / scan | original_gold | 375 | 4.2 | 4.3 | 11.3 | 0.109 | 84.8 |
| test / urdu / photo | utrnet_large_w800_test_det | 801 | 11.8 | 8.6 | 48.6 | 0.140 | 18.7 |
| test / urdu / photo | tesseract_urd-eng_test | 801 | 71.2 | 74.3 | 98.4 | 0.706 | 0.4 |
| test / urdu / photo | tesseract_eng_test | 801 | 90.6 | 96.6 | 101.5 | 0.893 | 0.0 |
| test / urdu / photo | hybrid_final_test | 801 | 11.6 | 8.4 | 48.8 | 0.134 | 18.7 |
| test / urdu / photo | original_gold | 801 | 15.7 | 13.2 | 58.9 | 0.166 | 9.5 |
| test / urdu / scan | utrnet_large_w800_test_det | 964 | 15.0 | 12.2 | 50.7 | 0.119 | 24.4 |
| test / urdu / scan | tesseract_urd-eng_test | 964 | 72.3 | 75.0 | 98.1 | 0.723 | 0.4 |
| test / urdu / scan | tesseract_eng_test | 964 | 91.6 | 97.4 | 101.0 | 0.927 | 0.0 |
| test / urdu / scan | hybrid_final_test | 964 | 15.0 | 12.2 | 50.7 | 0.120 | 24.4 |
| test / urdu / scan | original_gold | 964 | 21.4 | 19.7 | 61.3 | 0.188 | 12.7 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| test / digits_only | utrnet_large_w800_test_det | 490 | 2498 | 5.1 | 4.4 | 64.1 | 46.9 | 15.1 | 2.1 |
| test / digits_only | tesseract_urd-eng_test | 490 | 2498 | 5.1 | 4.7 | 25.3 | 13.1 | 9.5 | 2.7 |
| test / digits_only | tesseract_eng_test | 490 | 2498 | 5.1 | 4.8 | 19.0 | 8.8 | 7.9 | 2.2 |
| test / digits_only | hybrid_final_test | 490 | 2498 | 5.1 | 4.8 | 20.0 | 10.4 | 7.4 | 2.2 |
| test / digits_only | original_gold | 490 | 2498 | 5.1 | 5.1 | 7.1 | 5.3 | 0.6 | 1.2 |
| test / latin_only | utrnet_large_w800_test_det | 102 | 2053 | 20.1 | 14.3 | 86.5 | 56.8 | 29.3 | 0.4 |
| test / latin_only | tesseract_urd-eng_test | 102 | 2053 | 20.1 | 17.5 | 18.0 | 4.9 | 13.1 | 0.0 |
| test / latin_only | tesseract_eng_test | 102 | 2053 | 20.1 | 17.6 | 15.9 | 3.2 | 12.6 | 0.0 |
| test / latin_only | hybrid_final_test | 102 | 2053 | 20.1 | 17.6 | 19.2 | 6.8 | 12.4 | 0.0 |
| test / latin_only | original_gold | 102 | 2053 | 20.1 | 19.9 | 1.6 | 0.6 | 1.0 | 0.0 |
| test / urdu+digits | utrnet_large_w800_test_det | 722 | 52776 | 73.1 | 69.3 | 14.9 | 6.7 | 6.7 | 1.5 |
| test / urdu+digits | tesseract_urd-eng_test | 722 | 52776 | 73.1 | 38.5 | 70.4 | 21.0 | 48.3 | 1.0 |
| test / urdu+digits | tesseract_eng_test | 722 | 52776 | 73.1 | 26.6 | 90.0 | 25.7 | 63.9 | 0.3 |
| test / urdu+digits | hybrid_final_test | 722 | 52776 | 73.1 | 69.4 | 14.6 | 6.6 | 6.6 | 1.5 |
| test / urdu+digits | original_gold | 722 | 52776 | 73.1 | 70.6 | 21.1 | 10.3 | 7.1 | 3.7 |
| test / urdu+latin | utrnet_large_w800_test_det | 285 | 31796 | 111.6 | 101.6 | 20.7 | 9.4 | 10.2 | 1.2 |
| test / urdu+latin | tesseract_urd-eng_test | 285 | 31796 | 111.6 | 58.6 | 72.1 | 22.6 | 48.5 | 1.0 |
| test / urdu+latin | tesseract_eng_test | 285 | 31796 | 111.6 | 41.5 | 88.9 | 25.8 | 63.0 | 0.2 |
| test / urdu+latin | hybrid_final_test | 285 | 31796 | 111.6 | 101.5 | 20.8 | 9.3 | 10.3 | 1.2 |
| test / urdu+latin | original_gold | 285 | 31796 | 111.6 | 107.1 | 18.7 | 8.9 | 6.9 | 2.9 |
| test / urdu_only | utrnet_large_w800_test_det | 894 | 43406 | 48.6 | 47.4 | 6.9 | 2.3 | 3.5 | 1.1 |
| test / urdu_only | tesseract_urd-eng_test | 894 | 43406 | 48.6 | 24.1 | 71.9 | 19.8 | 51.2 | 0.8 |
| test / urdu_only | tesseract_eng_test | 894 | 43406 | 48.6 | 15.5 | 93.5 | 25.1 | 68.3 | 0.1 |
| test / urdu_only | hybrid_final_test | 894 | 43406 | 48.6 | 47.4 | 6.9 | 2.3 | 3.5 | 1.1 |
| test / urdu_only | original_gold | 894 | 43406 | 48.6 | 47.6 | 15.1 | 7.8 | 4.6 | 2.6 |

### Top character confusions on Urdu lines: utrnet_large_w800_test_det

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 3691 |
| ∅ |   | 896 |
| / | ا | 462 |
| و | د | 251 |
| / |   | 226 |
| ا | ∅ | 204 |
| ر | ∅ | 196 |
| م | ∅ | 193 |
| ی | ∅ | 186 |
| / | ∅ | 180 |
| 0 | ∅ | 144 |
| و | ∅ | 138 |
| ∅ | ا | 131 |
| س | ∅ | 129 |
| 0 | 2 | 127 |
| ہ | ∅ | 126 |
|   | ا | 123 |
| ن | ∅ | 123 |
| - | ∅ | 122 |
| پ | ی | 102 |

### Top confusions on digit / Latin characters: utrnet_large_w800_test_det

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 253 |
| 0 | 2 | 192 |
| 2 | ∅ | 157 |
| 1 | ∅ | 138 |
| 2 | 1 | 136 |
| 1 | 2 | 113 |
| e | ∅ | 89 |
| 0 |   | 89 |
| a | ∅ | 80 |
| 0 | - | 79 |
| 2 | 0 | 78 |
| 5 | ∅ | 74 |
| i | ∅ | 73 |
| 6 | ∅ | 67 |
| 0 | 1 | 65 |
| s | ∅ | 61 |
| 2 | 3 | 59 |
| 0 | 3 | 54 |
| 0 | 8 | 53 |
| 6 | 1 | 50 |

### Worst 15 lines: utrnet_large_w800_test_det

| CER | crop | gold | pred |
|---|---|---|---|
| 1.50 | lines/AJK_0028_p01_L24.png | 05827-960004 | پار 10 0094- NA6 87 م |
| 1.00 | lines/AJK_0401_p02_L34.png | Copy to: | :50 267) |
| 1.00 | lines/AJK_0401_p02_L30.png | Office: | ھ880 |
| 1.00 | lines/AJK_0401_p02_L26.png | CONTROLLER | 77[07700 |
| 1.00 | lines/AJK_0401_p02_L22.png | Office: | ھ80 |
| 1.00 | lines/AJK_0401_p02_L18.png | SECRETARY | 3111716 |
| 1.00 | lines/AJK_0401_p02_L14.png | Office: | ھ060 |
| 1.00 | lines/AJK_0401_p02_L11.png | CHAIRMAN | 65141 |
| 1.00 | lines/AJK_0401_p02_L07.png | NOTIFICATION | 27722777 00 |
| 1.00 | lines/AJK_0401_p02_L05.png | No.51-SY/PBCC/LHR | 868/6668/ L7-6. 7) |
| 1.00 | lines/AJK_0401_p02_L04.png | LAHORE | 18044 |
| 1.00 | lines/AJK_0401_p02_L02.png | Camped at | لہ مممج |
| 1.00 | lines/AJK_0401_p01_L34.png | -12 | 6۔ |
| 1.00 | lines/AJK_0401_p01_L25.png | -8 | 8۔ |
| 1.00 | lines/AJK_0401_p01_L23.png | _7 | 7۔ |

### Top character confusions on Urdu lines: tesseract_urd-eng_test

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 7515 |
| ا | ∅ | 5166 |
| ی | ∅ | 4616 |
| ر | ∅ | 4304 |
| م | ∅ | 2994 |
| و | ∅ | 2487 |
| ن | ∅ | 2405 |
| ک | ∅ | 2251 |
| ب | ∅ | 1860 |
| س | ∅ | 1778 |
| ل | ∅ | 1712 |
| ہ | ∅ | 1667 |
| ت | ∅ | 1406 |
| پ | ∅ | 1237 |
| د | ∅ | 1215 |
| ج | ∅ | 977 |
| ٹ | ∅ | 976 |
| ے | ∅ | 916 |
| ف | ∅ | 867 |
| / | ∅ | 841 |

### Top confusions on digit / Latin characters: tesseract_urd-eng_test

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 1 | ∅ | 310 |
| 0 | ∅ | 295 |
| 2 | ∅ | 262 |
| 5 | ∅ | 102 |
| 6 | ∅ | 100 |
| 3 | ∅ | 99 |
| e | ∅ | 95 |
| i | ∅ | 77 |
| a | ∅ | 73 |
| s | ∅ | 69 |
| 7 | ∅ | 66 |
| n | ∅ | 60 |
| 9 | ∅ | 58 |
| 4 | ∅ | 56 |
| t | ∅ | 51 |
| 1 | 4 | 48 |
| 8 | ∅ | 48 |
| l | ∅ | 46 |
| r | ∅ | 44 |
| w | ∅ | 36 |

### Worst 15 lines: tesseract_urd-eng_test

| CER | crop | gold | pred |
|---|---|---|---|
| 2.33 | lines/AJK_0075_p01_L28.png | روپ | بلاسیںے |
| 2.25 | lines/AJK_0330_p01_L14.png | 146- | ۔- ئل 17 / |
| 2.00 | lines/AJK_0329_p01_L22.png | -4 | a. / |
| 2.00 | lines/AJK_0066_p01_L28.png | ۔4 | ان 6 |
| 2.00 | lines/AJK_0060_p01_L15.png | 4 | ud |
| 2.00 | lines/AJK_0049_p01_L07.png | D | جم |
| 1.67 | lines/AJK_0075_p01_L67.png | روپ | ارؤمیں |
| 1.50 | lines/AJK_0330_p01_L19.png | -1 | = / |
| 1.50 | lines/AJK_0329_p01_L28.png | -7 | 2۔- |
| 1.50 | lines/AJK_0323_p01_L43.png | -9 | 9۔_ |
| 1.50 | lines/AJK_0322_p01_L07.png | 6-2-23 | 23 - .و سے |
| 1.50 | lines/AJK_0301_p01_L29.png | -5 | جھے |
| 1.50 | lines/AJK_0301_p01_L27.png | 4۔ | ww. |
| 1.50 | lines/AJK_0274_p02_L63.png | -8 | 2.1 |
| 1.50 | lines/AJK_0187_p01_L122.png | جاری | (SA ml |

### Top character confusions on Urdu lines: tesseract_eng_test

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 9461 |
| ا | ∅ | 8042 |
| ر | ∅ | 5942 |
| ی | ∅ | 5694 |
| م | ∅ | 3800 |
| و | ∅ | 3603 |
| ن | ∅ | 3158 |
| ک | ∅ | 3154 |
| ب | ∅ | 2394 |
| ل | ∅ | 2309 |
| س | ∅ | 2189 |
| ہ | ∅ | 1953 |
| ت | ∅ | 1752 |
| د | ∅ | 1700 |
| پ | ∅ | 1465 |
| ج | ∅ | 1326 |
| ٹ | ∅ | 1250 |
| ے | ∅ | 1147 |
| ف | ∅ | 1101 |
| / | ∅ | 1083 |

### Top confusions on digit / Latin characters: tesseract_eng_test

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 380 |
| 2 | ∅ | 357 |
| 1 | ∅ | 355 |
| 3 | ∅ | 150 |
| 5 | ∅ | 143 |
| 6 | ∅ | 137 |
| e | ∅ | 122 |
| i | ∅ | 100 |
| 4 | ∅ | 96 |
| 7 | ∅ | 91 |
| a | ∅ | 85 |
| 9 | ∅ | 81 |
| s | ∅ | 76 |
| 8 | ∅ | 71 |
| n | ∅ | 70 |
| l | ∅ | 61 |
| t | ∅ | 57 |
| r | ∅ | 48 |
| o | ∅ | 47 |
| O | ∅ | 41 |

### Worst 15 lines: tesseract_eng_test

| CER | crop | gold | pred |
|---|---|---|---|
| 3.00 | lines/AJK_0072_p01_L19.png | 3 | ied |
| 3.00 | lines/AJK_0013_p01_L21.png | 3 | i 1 |
| 2.00 | lines/AJK_0329_p01_L22.png | -4 | a. / |
| 2.00 | lines/AJK_0247_p01_L66.png | روپ | rt 3.1 |
| 2.00 | lines/AJK_0060_p01_L15.png | 4 | ud |
| 2.00 | lines/AJK_0003_p01_L01.png | 64 | py A |
| 1.75 | lines/AJK_0049_p02_L54.png | سیکریٹری | ( © id wiadill |
| 1.67 | lines/AJK_0049_p02_L75.png | -11 | ~ § / |
| 1.50 | lines/AJK_0330_p01_L19.png | -1 | = / |
| 1.50 | lines/AJK_0301_p01_L27.png | 4۔ | ww. |
| 1.50 | lines/AJK_0187_p01_L122.png | جاری | (SA ml |
| 1.50 | lines/AJK_0002_p01_L01.png | 65 | pil |
| 1.40 | lines/AJK_0072_p01_L18.png | نگران | (¢) 1 f |
| 1.33 | lines/AJK_0247_p01_L35.png | فیس | vif? |
| 1.33 | lines/AJK_0107_p02_L24.png | نوٹ | = od |

### Top character confusions on Urdu lines: hybrid_final_test

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 3698 |
| ∅ |   | 897 |
| / | ا | 462 |
| و | د | 251 |
| / |   | 226 |
| ا | ∅ | 207 |
| ر | ∅ | 196 |
| م | ∅ | 194 |
| ی | ∅ | 189 |
| / | ∅ | 180 |
| و | ∅ | 142 |
| ∅ | ا | 131 |
| س | ∅ | 130 |
| ہ | ∅ | 126 |
| 0 | ∅ | 125 |
|   | ا | 123 |
| ن | ∅ | 123 |
| 0 | 2 | 115 |
| - | ∅ | 114 |
| ٹ | ∅ | 103 |

### Top confusions on digit / Latin characters: hybrid_final_test

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 156 |
| 0 | 2 | 149 |
| 2 | ∅ | 114 |
| 1 | ∅ | 103 |
| 2 | 1 | 103 |
| 0 |   | 69 |
| 1 | 2 | 64 |
| 0 | - | 64 |
| e | ∅ | 63 |
| a | ∅ | 59 |
| 6 | ∅ | 55 |
| s | ∅ | 49 |
| i | ∅ | 47 |
| 5 | ∅ | 47 |
| 2 | 0 | 45 |
| O | ∅ | 45 |
| 6 | 1 | 43 |
| 0 | 1 | 41 |
| n | ∅ | 38 |
| r | ∅ | 37 |

### Worst 15 lines: hybrid_final_test

| CER | crop | gold | pred |
|---|---|---|---|
| 3.00 | lines/AJK_0072_p01_L19.png | 3 | ied |
| 3.00 | lines/AJK_0013_p01_L21.png | 3 | i 1 |
| 2.00 | lines/AJK_0329_p01_L22.png | -4 | a. / |
| 2.00 | lines/AJK_0060_p01_L15.png | 4 | ud |
| 2.00 | lines/AJK_0003_p01_L01.png | 64 | py A |
| 1.67 | lines/AJK_0049_p02_L75.png | -11 | ~ § / |
| 1.50 | lines/AJK_0330_p01_L19.png | -1 | = / |
| 1.50 | lines/AJK_0301_p01_L27.png | 4۔ | ww. |
| 1.50 | lines/AJK_0028_p01_L24.png | 05827-960004 | پار 10 0094- NA6 87 م |
| 1.50 | lines/AJK_0002_p01_L01.png | 65 | pil |
| 1.00 | lines/AJK_0401_p02_L22.png | Office: | ھ80 |
| 1.00 | lines/AJK_0401_p01_L34.png | -12 | ob |
| 1.00 | lines/AJK_0401_p01_L23.png | _7 | i |
| 1.00 | lines/AJK_0401_p01_L21.png | -6 | 5 |
| 1.00 | lines/AJK_0330_p01_L33.png | -8 | _B |

### Top character confusions on Urdu lines: original_gold

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 2256 |
| ∅ |   | 1825 |
| ی | ∅ | 390 |
| س | ∅ | 349 |
| ن | ∅ | 328 |
| پ | ی | 324 |
| م | ∅ | 323 |
| ∅ | ا | 319 |
| ہ | ∅ | 319 |
| ر | ∅ | 272 |
| ۔ | - | 271 |
| / | ا | 246 |
| ٹ | ث | 244 |
| پ | ب | 242 |
| ۔ | ∅ | 241 |
| ہ | ب | 229 |
| ∅ | م | 218 |
| ڈ | د | 217 |
| ا | ∅ | 216 |
| ک | ∅ | 210 |

### Top confusions on digit / Latin characters: original_gold

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 2 | ∅ | 73 |
| 0 | ∅ | 61 |
| 1 | ∅ | 45 |
| 2 | 1 | 30 |
| 1 | 2 | 30 |
| 6 | ∅ | 24 |
| 3 | ∅ | 23 |
| 2 | - | 21 |
| 0 | 2 | 20 |
| 2 | 0 | 17 |
| 6 | 5 | 15 |
| 3 | 2 | 15 |
| 6 | 2 | 14 |
| 0 | 8 | 14 |
| 6 | 0 | 13 |
| 0 | 1 | 13 |
| 2 | 3 | 11 |
| 1 | 0 | 11 |
| 7 | ∅ | 11 |
| 5 | 6 | 11 |

### Worst 15 lines: original_gold

| CER | crop | gold | pred |
|---|---|---|---|
| 10.75 | lines/AJK_0010_p01_L21.png | 15/10/26 (وقاص احمد) | ارد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد المراکد ا |
| 8.27 | lines/AJK_0301_p01_L17.png | ترجمان تعلیمی بورڈ 17/5/23 | المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلمۃ المسلم |
| 5.15 | lines/AJK_0247_p02_L20.png | (راجا طلعت اسلم) کنٹرولر امتحانات سکولز | مرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام المرام |
| 3.48 | lines/AJK_0107_p02_L22.png | 05827-960006 اور 05827-960042 Ext 117,141 پر رابطہ کریں۔ | 05827-960042 Ext 117,141 المرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکزیۃ بالمرکز |
| 3.41 | lines/AJK_0187_p02_L27.png | نمبر بورڈ/ثانوی امتحانات/4590-4690/2024/مورخہ 08-08-24 | نمبر بورد/ تانوی استان سام 1999-4590 / 2024/ مورد 199-08- 199/ مورد المانوی استان سام 199-08-4590 مردد المانوی استان المانون المانون المانون المانون المانون المانون المانون المانون المانون المانون المانون المانون المانون ا |
| 2.00 | lines/AJK_0247_p01_L72.png | ٹوٹل | روس الموسل |
| 2.00 | lines/AJK_0060_p01_L15.png | 4 | -1 |
| 1.50 | lines/AJK_0187_p01_L26.png | ٹوٹل | ڻوغلٽوغل |
| 1.50 | lines/AJK_0066_p01_L28.png | ۔4 | -10 |
| 1.50 | lines/AJK_0049_p01_L24.png | 1۔ | _.1 |
| 1.42 | lines/AJK_0075_p02_L35.png | نمبر بورڈ/ثانوی امتحانات/60-102010/25 مورخہ 15-12- | غریورد/ والوی المقانات/ 60 - 25//02010 - ورف - 12 - 15 - 15 - 15 - 25//02010 منریورد الوی المقانات |
| 1.35 | lines/AJK_0329_p01_L13.png | نمبر بورڈ/سیکریسی (ثانوی)/ 5579-5607/ 2023 مورخہ 16/01/23 | نمبر بورڈا کر کی (ٹانوی) / 77 کا کے ۔ 97 کا 2023 مورخہ 37 مارای کا الحالی میرد الحرکی الفوی) الم کا کا میں الم |
| 1.14 | lines/AJK_0070_p01_L26.png | نمبر بورڈ/ثانوی امتحانات/126-160/2026 | نمبر بورد ( الوی المتحانات الم م م الم م م 2026 الم 2026 الم 2026 الم |
| 1.00 | lines/AJK_0401_p01_L27.png | 9۔ | _9 |
| 1.00 | lines/AJK_0330_p01_L27.png | 5۔ | -5 |
