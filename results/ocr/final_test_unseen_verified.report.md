# OCR evaluation

Systems: utrnet_large_w800_test_unseen_det, tesseract_urd-eng_test_unseen, tesseract_eng_test_unseen, hybrid_final_test_unseen, original_gold  
Reference: human-verified text (results/ocr/verified_lines_excl_pending14.tsv): 4383 usable lines, 66 excluded/illegible  
Lines scored: 823 (crops present in every prediction file, minus 0 with an empty reference)  
Line accounting: 823 lines in every prediction file = 823 scored + 0 empty reference + 0 suspect reference (excluded by heuristic, awaiting human correction)  
CER / WER = total edits (S+D+I) / total reference characters / words over all lines (micro); NED = mean of per-line edit / max(len(ref), len(pred)); can exceed 100% when the OCR inserts text  
Normalisation: full (see eval_ocr.py docstring)

### Review coverage (every line of the split is accounted for)

| split | lines | gold_ok | utrnet_ok | corrected | exclude | illegible | conflict | unreviewed | scored here |
|---|---|---|---|---|---|---|---|---|---|
| test_unseen | 823 | 331 | 115 | 377 | 0 | 0 | 0 | 0 | 823 |

`original_gold` row = the original annotation scored against the verified text (annotation error rate, Evaluation A). Other rows = OCR error rate (Evaluation B).

### Overall

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| all | utrnet_large_w800_test_unseen_det | 823 | 14.7 | 13.0 | 35.5 | 0.128 | 39.0 |
| all | tesseract_urd-eng_test_unseen | 823 | 66.1 | 69.0 | 91.1 | 0.611 | 9.8 |
| all | tesseract_eng_test_unseen | 823 | 88.5 | 94.5 | 97.8 | 0.805 | 9.8 |
| all | hybrid_final_test_unseen | 823 | 13.8 | 11.8 | 35.2 | 0.101 | 41.3 |
| all | original_gold | 823 | 9.5 | 8.2 | 28.8 | 0.073 | 42.2 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen | utrnet_large_w800_test_unseen_det | 823 | 14.7 | 13.0 | 35.5 | 0.128 | 39.0 |
| test_unseen | tesseract_urd-eng_test_unseen | 823 | 66.1 | 69.0 | 91.1 | 0.611 | 9.8 |
| test_unseen | tesseract_eng_test_unseen | 823 | 88.5 | 94.5 | 97.8 | 0.805 | 9.8 |
| test_unseen | hybrid_final_test_unseen | 823 | 13.8 | 11.8 | 35.2 | 0.101 | 41.3 |
| test_unseen | original_gold | 823 | 9.5 | 8.2 | 28.8 | 0.073 | 42.2 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / digital | utrnet_large_w800_test_unseen_det | 823 | 14.7 | 13.0 | 35.5 | 0.128 | 39.0 |
| test_unseen / digital | tesseract_urd-eng_test_unseen | 823 | 66.1 | 69.0 | 91.1 | 0.611 | 9.8 |
| test_unseen / digital | tesseract_eng_test_unseen | 823 | 88.5 | 94.5 | 97.8 | 0.805 | 9.8 |
| test_unseen / digital | hybrid_final_test_unseen | 823 | 13.8 | 11.8 | 35.2 | 0.101 | 41.3 |
| test_unseen / digital | original_gold | 823 | 9.5 | 8.2 | 28.8 | 0.073 | 42.2 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / num_latin | utrnet_large_w800_test_unseen_det | 113 | 65.5 | 64.8 | 71.8 | 0.350 | 54.9 |
| test_unseen / num_latin | tesseract_urd-eng_test_unseen | 113 | 18.7 | 18.3 | 41.1 | 0.182 | 68.1 |
| test_unseen / num_latin | tesseract_eng_test_unseen | 113 | 10.7 | 10.0 | 32.3 | 0.140 | 71.7 |
| test_unseen / num_latin | hybrid_final_test_unseen | 113 | 10.7 | 10.0 | 32.3 | 0.139 | 71.7 |
| test_unseen / num_latin | original_gold | 113 | 5.0 | 5.1 | 8.9 | 0.012 | 94.7 |
| test_unseen / urdu | utrnet_large_w800_test_unseen_det | 710 | 13.6 | 11.7 | 34.8 | 0.092 | 36.5 |
| test_unseen / urdu | tesseract_urd-eng_test_unseen | 710 | 67.1 | 70.2 | 92.1 | 0.679 | 0.6 |
| test_unseen / urdu | tesseract_eng_test_unseen | 710 | 90.0 | 96.6 | 99.1 | 0.911 | 0.0 |
| test_unseen / urdu | hybrid_final_test_unseen | 710 | 13.9 | 11.9 | 35.2 | 0.095 | 36.5 |
| test_unseen / urdu | original_gold | 710 | 9.6 | 8.3 | 29.2 | 0.082 | 33.8 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / digits_only | utrnet_large_w800_test_unseen_det | 99 | 54.7 | 53.9 | 50.0 | 0.290 | 62.6 |
| test_unseen / digits_only | tesseract_urd-eng_test_unseen | 99 | 27.3 | 26.9 | 41.7 | 0.188 | 69.7 |
| test_unseen / digits_only | tesseract_eng_test_unseen | 99 | 14.4 | 13.5 | 31.5 | 0.140 | 73.7 |
| test_unseen / digits_only | hybrid_final_test_unseen | 99 | 14.4 | 13.5 | 31.5 | 0.140 | 73.7 |
| test_unseen / digits_only | original_gold | 99 | 6.1 | 6.2 | 8.3 | 0.010 | 96.0 |
| test_unseen / latin_only | utrnet_large_w800_test_unseen_det | 13 | 83.3 | 82.4 | 226.7 | 0.791 | 0.0 |
| test_unseen / latin_only | tesseract_urd-eng_test_unseen | 13 | 4.2 | 4.2 | 33.3 | 0.125 | 61.5 |
| test_unseen / latin_only | tesseract_eng_test_unseen | 13 | 4.2 | 4.2 | 33.3 | 0.125 | 61.5 |
| test_unseen / latin_only | hybrid_final_test_unseen | 13 | 3.8 | 3.8 | 33.3 | 0.100 | 61.5 |
| test_unseen / latin_only | original_gold | 13 | 3.3 | 3.4 | 13.3 | 0.023 | 84.6 |
| test_unseen / other | utrnet_large_w800_test_unseen_det | 1 | 66.7 | 66.7 | 100.0 | 0.500 | 0.0 |
| test_unseen / other | tesseract_urd-eng_test_unseen | 1 | 33.3 | 33.3 | 100.0 | 0.333 | 0.0 |
| test_unseen / other | tesseract_eng_test_unseen | 1 | 33.3 | 33.3 | 100.0 | 0.333 | 0.0 |
| test_unseen / other | hybrid_final_test_unseen | 1 | 66.7 | 66.7 | 100.0 | 0.500 | 0.0 |
| test_unseen / other | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| test_unseen / urdu+digits | utrnet_large_w800_test_unseen_det | 67 | 14.5 | 12.1 | 39.7 | 0.175 | 1.5 |
| test_unseen / urdu+digits | tesseract_urd-eng_test_unseen | 67 | 62.1 | 63.8 | 90.4 | 0.581 | 0.0 |
| test_unseen / urdu+digits | tesseract_eng_test_unseen | 67 | 86.8 | 92.6 | 98.9 | 0.824 | 0.0 |
| test_unseen / urdu+digits | hybrid_final_test_unseen | 67 | 14.6 | 12.1 | 39.9 | 0.179 | 1.5 |
| test_unseen / urdu+digits | original_gold | 67 | 9.9 | 7.9 | 29.1 | 0.140 | 13.4 |
| test_unseen / urdu+latin | utrnet_large_w800_test_unseen_det | 176 | 25.6 | 24.5 | 47.6 | 0.210 | 0.0 |
| test_unseen / urdu+latin | tesseract_urd-eng_test_unseen | 176 | 64.7 | 68.2 | 89.3 | 0.626 | 0.0 |
| test_unseen / urdu+latin | tesseract_eng_test_unseen | 176 | 87.5 | 94.0 | 97.7 | 0.868 | 0.0 |
| test_unseen / urdu+latin | hybrid_final_test_unseen | 176 | 26.2 | 25.0 | 48.7 | 0.220 | 0.0 |
| test_unseen / urdu+latin | original_gold | 176 | 15.4 | 14.9 | 31.8 | 0.099 | 31.2 |
| test_unseen / urdu_only | utrnet_large_w800_test_unseen_det | 467 | 4.3 | 1.9 | 24.0 | 0.036 | 55.2 |
| test_unseen / urdu_only | tesseract_urd-eng_test_unseen | 467 | 70.0 | 73.1 | 94.5 | 0.713 | 0.9 |
| test_unseen / urdu_only | tesseract_eng_test_unseen | 467 | 92.7 | 99.4 | 100.2 | 0.940 | 0.0 |
| test_unseen / urdu_only | hybrid_final_test_unseen | 467 | 4.3 | 1.9 | 24.0 | 0.036 | 55.2 |
| test_unseen / urdu_only | original_gold | 467 | 5.2 | 3.4 | 27.3 | 0.068 | 37.7 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / 12.5-25 | utrnet_large_w800_test_unseen_det | 146 | 11.0 | 9.4 | 34.1 | 0.118 | 10.3 |
| test_unseen / 12.5-25 | tesseract_urd-eng_test_unseen | 146 | 62.2 | 66.0 | 89.7 | 0.617 | 0.0 |
| test_unseen / 12.5-25 | tesseract_eng_test_unseen | 146 | 86.9 | 94.7 | 97.9 | 0.865 | 0.0 |
| test_unseen / 12.5-25 | hybrid_final_test_unseen | 146 | 11.5 | 9.8 | 34.9 | 0.126 | 10.3 |
| test_unseen / 12.5-25 | original_gold | 146 | 7.5 | 6.0 | 27.1 | 0.077 | 15.8 |
| test_unseen / <=12.5 | utrnet_large_w800_test_unseen_det | 667 | 16.8 | 14.8 | 36.7 | 0.128 | 45.9 |
| test_unseen / <=12.5 | tesseract_urd-eng_test_unseen | 667 | 69.1 | 71.2 | 92.2 | 0.610 | 12.1 |
| test_unseen / <=12.5 | tesseract_eng_test_unseen | 667 | 90.0 | 95.0 | 97.7 | 0.794 | 12.1 |
| test_unseen / <=12.5 | hybrid_final_test_unseen | 667 | 15.4 | 13.1 | 35.9 | 0.095 | 48.7 |
| test_unseen / <=12.5 | original_gold | 667 | 10.9 | 9.6 | 30.3 | 0.072 | 48.3 |
| test_unseen / >25 | utrnet_large_w800_test_unseen_det | 10 | 16.9 | 17.9 | 28.6 | 0.239 | 0.0 |
| test_unseen / >25 | tesseract_urd-eng_test_unseen | 10 | 55.0 | 60.0 | 85.9 | 0.536 | 0.0 |
| test_unseen / >25 | tesseract_eng_test_unseen | 10 | 77.5 | 84.5 | 99.0 | 0.707 | 0.0 |
| test_unseen / >25 | hybrid_final_test_unseen | 10 | 11.8 | 12.1 | 24.0 | 0.144 | 0.0 |
| test_unseen / >25 | original_gold | 10 | 7.7 | 7.4 | 19.3 | 0.085 | 20.0 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / num_latin / <=12.5 | utrnet_large_w800_test_unseen_det | 111 | 64.7 | 64.2 | 62.8 | 0.344 | 55.9 |
| test_unseen / num_latin / <=12.5 | tesseract_urd-eng_test_unseen | 111 | 12.2 | 12.1 | 31.9 | 0.177 | 69.4 |
| test_unseen / num_latin / <=12.5 | tesseract_eng_test_unseen | 111 | 8.2 | 8.2 | 27.4 | 0.139 | 73.0 |
| test_unseen / num_latin / <=12.5 | hybrid_final_test_unseen | 111 | 8.2 | 8.2 | 27.4 | 0.138 | 73.0 |
| test_unseen / num_latin / <=12.5 | original_gold | 111 | 3.1 | 3.1 | 4.4 | 0.010 | 95.5 |
| test_unseen / num_latin / >25 | utrnet_large_w800_test_unseen_det | 2 | 69.3 | 67.6 | 163.6 | 0.672 | 0.0 |
| test_unseen / num_latin / >25 | tesseract_urd-eng_test_unseen | 2 | 48.2 | 49.5 | 136.4 | 0.481 | 0.0 |
| test_unseen / num_latin / >25 | tesseract_eng_test_unseen | 2 | 21.9 | 19.0 | 81.8 | 0.200 | 0.0 |
| test_unseen / num_latin / >25 | hybrid_final_test_unseen | 2 | 21.9 | 19.0 | 81.8 | 0.200 | 0.0 |
| test_unseen / num_latin / >25 | original_gold | 2 | 14.0 | 15.2 | 54.5 | 0.123 | 50.0 |
| test_unseen / urdu / 12.5-25 | utrnet_large_w800_test_unseen_det | 146 | 11.0 | 9.4 | 34.1 | 0.118 | 10.3 |
| test_unseen / urdu / 12.5-25 | tesseract_urd-eng_test_unseen | 146 | 62.2 | 66.0 | 89.7 | 0.617 | 0.0 |
| test_unseen / urdu / 12.5-25 | tesseract_eng_test_unseen | 146 | 86.9 | 94.7 | 97.9 | 0.865 | 0.0 |
| test_unseen / urdu / 12.5-25 | hybrid_final_test_unseen | 146 | 11.5 | 9.8 | 34.9 | 0.126 | 10.3 |
| test_unseen / urdu / 12.5-25 | original_gold | 146 | 7.5 | 6.0 | 27.1 | 0.077 | 15.8 |
| test_unseen / urdu / <=12.5 | utrnet_large_w800_test_unseen_det | 556 | 15.4 | 13.1 | 35.9 | 0.085 | 43.9 |
| test_unseen / urdu / <=12.5 | tesseract_urd-eng_test_unseen | 556 | 70.7 | 73.3 | 94.0 | 0.697 | 0.7 |
| test_unseen / urdu / <=12.5 | tesseract_eng_test_unseen | 556 | 92.3 | 98.0 | 99.8 | 0.924 | 0.0 |
| test_unseen / urdu / <=12.5 | hybrid_final_test_unseen | 556 | 15.6 | 13.2 | 36.1 | 0.086 | 43.9 |
| test_unseen / urdu / <=12.5 | original_gold | 556 | 11.1 | 9.8 | 31.1 | 0.084 | 38.8 |
| test_unseen / urdu / >25 | utrnet_large_w800_test_unseen_det | 8 | 10.6 | 11.2 | 20.4 | 0.131 | 0.0 |
| test_unseen / urdu / >25 | tesseract_urd-eng_test_unseen | 8 | 55.8 | 61.5 | 82.9 | 0.550 | 0.0 |
| test_unseen / urdu / >25 | tesseract_eng_test_unseen | 8 | 84.2 | 93.4 | 100.0 | 0.833 | 0.0 |
| test_unseen / urdu / >25 | hybrid_final_test_unseen | 8 | 10.6 | 11.2 | 20.4 | 0.131 | 0.0 |
| test_unseen / urdu / >25 | original_gold | 8 | 6.9 | 6.4 | 17.1 | 0.075 | 12.5 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / num_latin / digital | utrnet_large_w800_test_unseen_det | 113 | 65.5 | 64.8 | 71.8 | 0.350 | 54.9 |
| test_unseen / num_latin / digital | tesseract_urd-eng_test_unseen | 113 | 18.7 | 18.3 | 41.1 | 0.182 | 68.1 |
| test_unseen / num_latin / digital | tesseract_eng_test_unseen | 113 | 10.7 | 10.0 | 32.3 | 0.140 | 71.7 |
| test_unseen / num_latin / digital | hybrid_final_test_unseen | 113 | 10.7 | 10.0 | 32.3 | 0.139 | 71.7 |
| test_unseen / num_latin / digital | original_gold | 113 | 5.0 | 5.1 | 8.9 | 0.012 | 94.7 |
| test_unseen / urdu / digital | utrnet_large_w800_test_unseen_det | 710 | 13.6 | 11.7 | 34.8 | 0.092 | 36.5 |
| test_unseen / urdu / digital | tesseract_urd-eng_test_unseen | 710 | 67.1 | 70.2 | 92.1 | 0.679 | 0.6 |
| test_unseen / urdu / digital | tesseract_eng_test_unseen | 710 | 90.0 | 96.6 | 99.1 | 0.911 | 0.0 |
| test_unseen / urdu / digital | hybrid_final_test_unseen | 710 | 13.9 | 11.9 | 35.2 | 0.095 | 36.5 |
| test_unseen / urdu / digital | original_gold | 710 | 9.6 | 8.3 | 29.2 | 0.082 | 33.8 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| test_unseen / digits_only | utrnet_large_w800_test_unseen_det | 99 | 395 | 4.0 | 3.8 | 54.7 | 44.3 | 7.1 | 3.3 |
| test_unseen / digits_only | tesseract_urd-eng_test_unseen | 99 | 395 | 4.0 | 3.9 | 27.3 | 15.9 | 6.8 | 4.6 |
| test_unseen / digits_only | tesseract_eng_test_unseen | 99 | 395 | 4.0 | 3.9 | 14.4 | 8.9 | 4.1 | 1.5 |
| test_unseen / digits_only | hybrid_final_test_unseen | 99 | 395 | 4.0 | 3.9 | 14.4 | 8.9 | 4.1 | 1.5 |
| test_unseen / digits_only | original_gold | 99 | 395 | 4.0 | 3.9 | 6.1 | 2.5 | 2.5 | 1.0 |
| test_unseen / latin_only | utrnet_large_w800_test_unseen_det | 13 | 240 | 18.5 | 16.2 | 83.3 | 65.0 | 15.4 | 2.9 |
| test_unseen / latin_only | tesseract_urd-eng_test_unseen | 13 | 240 | 18.5 | 18.2 | 4.2 | 2.1 | 1.7 | 0.4 |
| test_unseen / latin_only | tesseract_eng_test_unseen | 13 | 240 | 18.5 | 18.2 | 4.2 | 2.1 | 1.7 | 0.4 |
| test_unseen / latin_only | hybrid_final_test_unseen | 13 | 240 | 18.5 | 18.4 | 3.8 | 2.5 | 0.8 | 0.4 |
| test_unseen / latin_only | original_gold | 13 | 240 | 18.5 | 19.1 | 3.3 | 0.0 | 0.0 | 3.3 |
| test_unseen / other | utrnet_large_w800_test_unseen_det | 1 | 3 | 3.0 | 4.0 | 66.7 | 33.3 | 0.0 | 33.3 |
| test_unseen / other | tesseract_urd-eng_test_unseen | 1 | 3 | 3.0 | 3.0 | 33.3 | 33.3 | 0.0 | 0.0 |
| test_unseen / other | tesseract_eng_test_unseen | 1 | 3 | 3.0 | 3.0 | 33.3 | 33.3 | 0.0 | 0.0 |
| test_unseen / other | hybrid_final_test_unseen | 1 | 3 | 3.0 | 4.0 | 66.7 | 33.3 | 0.0 | 33.3 |
| test_unseen / other | original_gold | 1 | 3 | 3.0 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| test_unseen / urdu+digits | utrnet_large_w800_test_unseen_det | 67 | 3381 | 50.5 | 46.4 | 14.5 | 4.6 | 9.0 | 0.9 |
| test_unseen / urdu+digits | tesseract_urd-eng_test_unseen | 67 | 3381 | 50.5 | 30.3 | 62.1 | 17.7 | 42.2 | 2.2 |
| test_unseen / urdu+digits | tesseract_eng_test_unseen | 67 | 3381 | 50.5 | 21.9 | 86.8 | 28.3 | 57.5 | 0.9 |
| test_unseen / urdu+digits | hybrid_final_test_unseen | 67 | 3381 | 50.5 | 46.3 | 14.6 | 4.6 | 9.1 | 0.9 |
| test_unseen / urdu+digits | original_gold | 67 | 3381 | 50.5 | 49.9 | 9.9 | 3.3 | 3.8 | 2.8 |
| test_unseen / urdu+latin | utrnet_large_w800_test_unseen_det | 176 | 12039 | 68.4 | 57.3 | 25.6 | 8.6 | 16.6 | 0.4 |
| test_unseen / urdu+latin | tesseract_urd-eng_test_unseen | 176 | 12039 | 68.4 | 39.5 | 64.7 | 20.2 | 43.4 | 1.2 |
| test_unseen / urdu+latin | tesseract_eng_test_unseen | 176 | 12039 | 68.4 | 29.4 | 87.5 | 29.6 | 57.5 | 0.5 |
| test_unseen / urdu+latin | hybrid_final_test_unseen | 176 | 12039 | 68.4 | 57.3 | 26.2 | 8.5 | 16.9 | 0.8 |
| test_unseen / urdu+latin | original_gold | 176 | 12039 | 68.4 | 68.2 | 15.4 | 8.1 | 3.8 | 3.5 |
| test_unseen / urdu_only | utrnet_large_w800_test_unseen_det | 467 | 15754 | 33.7 | 32.7 | 4.3 | 0.6 | 3.4 | 0.4 |
| test_unseen / urdu_only | tesseract_urd-eng_test_unseen | 467 | 15754 | 33.7 | 17.2 | 70.0 | 18.8 | 50.1 | 1.0 |
| test_unseen / urdu_only | tesseract_eng_test_unseen | 467 | 15754 | 33.7 | 10.6 | 92.7 | 24.1 | 68.5 | 0.0 |
| test_unseen / urdu_only | hybrid_final_test_unseen | 467 | 15754 | 33.7 | 32.7 | 4.3 | 0.6 | 3.4 | 0.4 |
| test_unseen / urdu_only | original_gold | 467 | 15754 | 33.7 | 33.9 | 5.2 | 2.0 | 1.4 | 1.8 |

### Top character confusions on Urdu lines: utrnet_large_w800_test_unseen_det

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 1080 |
| ا | ∅ | 152 |
| ی | ∅ | 147 |
| | | ∅ | 101 |
| ن | ∅ | 100 |
| ∅ |   | 85 |
| ر | ∅ | 84 |
| I | ∅ | 79 |
| ک | ∅ | 59 |
| ، | ∅ | 59 |
| و | ∅ | 52 |
| س | ∅ | 51 |
| ( | ∅ | 47 |
| I | 0 | 45 |
| 2 | ∅ | 43 |
| ) | ∅ | 39 |
| ل | ∅ | 38 |
| د | ∅ | 37 |
| ٹ | ∅ | 35 |
| م | ∅ | 33 |

### Top confusions on digit / Latin characters: utrnet_large_w800_test_unseen_det

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| I | ∅ | 79 |
| 2 | ∅ | 48 |
| I | 0 | 45 |
| 1 | 0 | 33 |
| I | 1 | 30 |
| 1 | ∅ | 27 |
| 1 | . | 26 |
| 0 | ∅ | 25 |
| 4 | ∅ | 25 |
| 9 | 0 | 23 |
| 5 | ∅ | 21 |
| R | ∅ | 21 |
| 3 | ∅ | 20 |
| 2 | 0 | 20 |
| 0 | . | 18 |
| 5 | 4 | 17 |
| P | ∅ | 16 |
| 0 | 1 | 16 |
| A | 4 | 16 |
| 0 | 2 | 15 |

### Worst 15 lines: utrnet_large_w800_test_unseen_det

| CER | crop | gold | pred |
|---|---|---|---|
| 1.00 | lines/FBR_0683_p10_L34.png | ایڈیشنل ڈائریکٹر-II، انٹیلی جنس اینڈ انویسٹی گیشن (IR)، فیصل آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / (I) ایسے تمام افراد یا افراد کے طبقات جو ریجنل ٹیکس آفس سرگودھا کی حدود میں کاروبار کر رہے ہوں۔ |  |
| 1.00 | lines/FBR_0683_p10_L26.png | 45(1) | (445 |
| 1.00 | lines/FBR_0683_p09_L26.png | 45(1) | (445 |
| 1.00 | lines/FBR_0683_p09_L02.png | 45(1) | (4445 |
| 1.00 | lines/FBR_0683_p07_L29.png | 45(1) | (4450 |
| 1.00 | lines/FBR_0683_p06_L29.png | ایڈیشنل ڈائریکٹر- III، انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / ڈائریکٹر انٹیلی جنس اینڈ انویسٹی گیشن اسلام آباد کی طرف سے ان افراد کے لیے مقرر کیا جائے جن کی تخصیص سیریل نمبر 3 میں |  |
| 1.00 | lines/FBR_0683_p06_L22.png | 45(1) | (4450 |
| 1.00 | lines/FBR_0683_p06_L06.png | 45(1) | (4442 |
| 1.00 | lines/FBR_0683_p05_L23.png | 45(1) | (4452 |
| 1.00 | lines/FBR_0683_p04_L18.png | 45(1) | (4452 |
| 1.00 | lines/FBR_0683_p03_L33.png | 45(1) | (4440 |
| 1.00 | lines/FBR_0683_p03_L18.png | 45(1) | (4450 |
| 1.00 | lines/FBR_0683_p02_L29.png | 45(1) | (440 |
| 1.00 | lines/FBR_0673_p01_L25.png | _2 | 2۔ |
| 0.92 | lines/FBR_0682_p01_L14.png | [C.No.5(85)2018-EB/2006] | 26001 / 68 462(80)6...] |

### Top character confusions on Urdu lines: tesseract_urd-eng_test_unseen

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 2089 |
| ی | ∅ | 1474 |
| ا | ∅ | 1171 |
| ر | ∅ | 704 |
| ن | ∅ | 695 |
| ک | ∅ | 686 |
| و | ∅ | 637 |
| م | ∅ | 523 |
| ہ | ∅ | 382 |
| ل | ∅ | 375 |
| س | ∅ | 375 |
| د | ∅ | 339 |
| ت | ∅ | 325 |
| ے | ∅ | 320 |
| ، | ∅ | 303 |
| ب | ∅ | 253 |
| ٹ | ∅ | 249 |
| ش | ∅ | 233 |
| گ | ∅ | 219 |
| ج | ∅ | 195 |

### Top confusions on digit / Latin characters: tesseract_urd-eng_test_unseen

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 2 | ∅ | 110 |
| I | ∅ | 105 |
| 1 | ∅ | 53 |
| 0 | ∅ | 43 |
| I | 1 | 38 |
| R | ∅ | 32 |
| 3 | ∅ | 26 |
| 5 | ∅ | 23 |
| i | ∅ | 22 |
| 6 | ∅ | 21 |
| 4 | ∅ | 19 |
| 9 | ∅ | 18 |
| A | ∅ | 15 |
| O | 0 | 13 |
| a | ∅ | 10 |
| S | ∅ | 9 |
| P | ∅ | 9 |
| v | ∅ | 9 |
| 1 |   | 8 |
| 8 | ∅ | 8 |

### Worst 15 lines: tesseract_urd-eng_test_unseen

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/FBR_0683_p02_L42.png | 2 | ر27 |
| 1.50 | lines/FBR_0683_p09_L22.png | 22 | by) |
| 1.33 | lines/FBR_0683_p02_L22.png | (2) | )وو( |
| 1.00 | lines/FBR_0684_p01_L16.png | زاہد بیگ | yy |
| 1.00 | lines/FBR_0684_p01_L14.png | کے اندر فروخت کے لیے تیار نہیں کیے گئے" |  |
| 1.00 | lines/FBR_0684_p01_L12.png | "شرط یہ ہے کہ بورڈ پاکستان سے باہر برآمد کیے جانے والے سگریٹ کے پیکٹس پر کوڈ شائع کرنے کی شرط کو ان کیسز میں ہٹا سکتا ہے اگر درآمد کنندہ |  |
| 1.00 | lines/FBR_0684_p01_L09.png | خوشی محسوس کرتا ہے، یعنی:- |  |
| 1.00 | lines/FBR_0684_p01_L05.png | نوٹیفکیشن |  |
| 1.00 | lines/FBR_0683_p10_L34.png | ایڈیشنل ڈائریکٹر-II، انٹیلی جنس اینڈ انویسٹی گیشن (IR)، فیصل آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / (I) ایسے تمام افراد یا افراد کے طبقات جو ریجنل ٹیکس آفس سرگودھا کی حدود میں کاروبار کر رہے ہوں۔ |  |
| 1.00 | lines/FBR_0683_p10_L32.png | رہے ہیں جن کی تخصیص (I) میں | NOS |
| 1.00 | lines/FBR_0683_p10_L28.png | رہے ہوں۔ | “Uy |
| 1.00 | lines/FBR_0683_p10_L27.png | آباد | aT |
| 1.00 | lines/FBR_0683_p10_L18.png | لاہور | vl |
| 1.00 | lines/FBR_0683_p10_L04.png | لاہور | vl |
| 1.00 | lines/FBR_0683_p09_L33.png | 9 | 0 |

### Top character confusions on Urdu lines: tesseract_eng_test_unseen

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 2677 |
| ا | ∅ | 1926 |
| ی | ∅ | 1814 |
| و | ∅ | 1063 |
| ر | ∅ | 1055 |
| ک | ∅ | 973 |
| ن | ∅ | 848 |
| م | ∅ | 703 |
| ل | ∅ | 528 |
| ہ | ∅ | 515 |
| د | ∅ | 464 |
| س | ∅ | 447 |
| ت | ∅ | 445 |
| ے | ∅ | 404 |
| ب | ∅ | 320 |
| ف | ∅ | 302 |
| ٹ | ∅ | 293 |
| ش | ∅ | 288 |
| ج | ∅ | 286 |
| ، | ∅ | 281 |

### Top confusions on digit / Latin characters: tesseract_eng_test_unseen

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 2 | ∅ | 184 |
| I | ∅ | 115 |
| 0 | ∅ | 80 |
| 1 | ∅ | 56 |
| 3 | ∅ | 42 |
| 4 | ∅ | 38 |
| R | ∅ | 35 |
| i | ∅ | 34 |
| 5 | ∅ | 33 |
| 6 | ∅ | 28 |
| 9 | ∅ | 19 |
| S | ∅ | 17 |
| 8 | ∅ | 17 |
| A | ∅ | 15 |
| I | S | 15 |
| O | ∅ | 11 |
| P | ∅ | 10 |
| 0 |   | 9 |
| a | ∅ | 9 |
| 3 | 1 | 8 |

### Worst 15 lines: tesseract_eng_test_unseen

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/FBR_0683_p02_L05.png | 2 | b) |
| 1.50 | lines/FBR_0683_p09_L22.png | 22 | by) |
| 1.00 | lines/FBR_0684_p01_L16.png | زاہد بیگ | yy |
| 1.00 | lines/FBR_0684_p01_L14.png | کے اندر فروخت کے لیے تیار نہیں کیے گئے" |  |
| 1.00 | lines/FBR_0684_p01_L12.png | "شرط یہ ہے کہ بورڈ پاکستان سے باہر برآمد کیے جانے والے سگریٹ کے پیکٹس پر کوڈ شائع کرنے کی شرط کو ان کیسز میں ہٹا سکتا ہے اگر درآمد کنندہ |  |
| 1.00 | lines/FBR_0684_p01_L09.png | خوشی محسوس کرتا ہے، یعنی:- |  |
| 1.00 | lines/FBR_0684_p01_L05.png | نوٹیفکیشن |  |
| 1.00 | lines/FBR_0684_p01_L01.png | حکومت پاکستان | Iles? |
| 1.00 | lines/FBR_0683_p10_L34.png | ایڈیشنل ڈائریکٹر-II، انٹیلی جنس اینڈ انویسٹی گیشن (IR)، فیصل آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / (I) ایسے تمام افراد یا افراد کے طبقات جو ریجنل ٹیکس آفس سرگودھا کی حدود میں کاروبار کر رہے ہوں۔ |  |
| 1.00 | lines/FBR_0683_p10_L33.png | کی گئی ہے۔ | JY |
| 1.00 | lines/FBR_0683_p10_L32.png | رہے ہیں جن کی تخصیص (I) میں | NOS |
| 1.00 | lines/FBR_0683_p10_L28.png | رہے ہوں۔ | “Uy |
| 1.00 | lines/FBR_0683_p10_L27.png | آباد | aT |
| 1.00 | lines/FBR_0683_p10_L18.png | لاہور | vl |
| 1.00 | lines/FBR_0683_p10_L11.png | کی گئی ہے۔ | 5S |

### Top character confusions on Urdu lines: hybrid_final_test_unseen

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 1091 |
| ا | ∅ | 156 |
| ی | ∅ | 147 |
| ن | ∅ | 100 |
| ∅ |   | 98 |
| | | ∅ | 97 |
| ر | ∅ | 84 |
| I | ∅ | 79 |
| ، | ∅ | 71 |
| ک | ∅ | 60 |
| و | ∅ | 55 |
| 2 | ∅ | 55 |
| س | ∅ | 51 |
| ( | ∅ | 47 |
| I | 0 | 45 |
| ) | ∅ | 40 |
| ل | ∅ | 38 |
| د | ∅ | 37 |
| ٹ | ∅ | 35 |
| م | ∅ | 33 |

### Top confusions on digit / Latin characters: hybrid_final_test_unseen

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| I | ∅ | 79 |
| 2 | ∅ | 56 |
| I | 0 | 45 |
| 1 | 0 | 31 |
| I | 1 | 30 |
| 1 | . | 26 |
| 1 | ∅ | 24 |
| 0 | ∅ | 23 |
| 9 | 0 | 22 |
| 3 | ∅ | 22 |
| 4 | ∅ | 22 |
| R | ∅ | 21 |
| 5 | ∅ | 20 |
| P | ∅ | 16 |
| A | 4 | 16 |
| 0 | . | 15 |
| 9 | 6 | 14 |
| 2 | 0 | 14 |
| 6 | 9 | 13 |
| 0 | 1 | 13 |

### Worst 15 lines: hybrid_final_test_unseen

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/FBR_0683_p02_L05.png | 2 | b) |
| 1.50 | lines/FBR_0683_p09_L22.png | 22 | by) |
| 1.00 | lines/FBR_0683_p10_L34.png | ایڈیشنل ڈائریکٹر-II، انٹیلی جنس اینڈ انویسٹی گیشن (IR)، فیصل آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / (I) ایسے تمام افراد یا افراد کے طبقات جو ریجنل ٹیکس آفس سرگودھا کی حدود میں کاروبار کر رہے ہوں۔ |  |
| 1.00 | lines/FBR_0683_p09_L33.png | 9 | O |
| 1.00 | lines/FBR_0683_p08_L35.png | 8 | Q |
| 1.00 | lines/FBR_0683_p06_L29.png | ایڈیشنل ڈائریکٹر- III، انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / ڈائریکٹر انٹیلی جنس اینڈ انویسٹی گیشن اسلام آباد کی طرف سے ان افراد کے لیے مقرر کیا جائے جن کی تخصیص سیریل نمبر 3 میں |  |
| 1.00 | lines/FBR_0683_p05_L19.png | 9 | Q |
| 1.00 | lines/FBR_0683_p05_L06.png | 8 | Q |
| 1.00 | lines/FBR_0683_p02_L32.png | 2 | J |
| 0.92 | lines/FBR_0683_p05_L30.png | ایڈیشنل ڈائریکٹر- ہیڈکوارٹرز، انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / ڈائریکٹر جنرل انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد طرف سے پاکستان کی علاقائی | وبل اررا کورارووچ مرد ید ک |
| 0.90 | lines/FBR_0683_p03_L16.png | 24، 25، 26، 30 اور / Taxpayers Unit(I) اور | ssl Taxpayers Unit(D) / ssl 30 26 25 24 |
| 0.90 | lines/FBR_0683_p04_L29.png | 24، 25، 26، 30 اور 45(1) / طبقات جو پشاور اور ایبٹ آباد کے ریجنل ٹیکس آفسز کی حدود میں کاروبار کر رہے ہوں۔ | ل تلن اھری صودیں |
| 0.85 | lines/FBR_0676_p07_L22.png | (1701.9990 کے | 4999. 1771 کے) |
| 0.85 | lines/FBR_0683_p08_L30.png | افراد یا افراد کے طبقات کے لیے مقرر کیا جائے جن کی تخصیص سیریل نمبر 4 میں کی گئی ہے۔ | نرریاہاے من ی متصی |
| 0.83 | lines/FBR_0683_p09_L29.png | طبقات جن کا الگ سے ذکر نہیں کیا گیا اگر وہ ان علاقوں میں رہ رہے ہیں جن کی تخصیص (I) میں | سا ا جیا کاک اتے اکرایں |

### Top character confusions on Urdu lines: original_gold

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 388 |
| ∅ |   | 320 |
| ∅ | ی | 61 |
| | | ∅ | 51 |
| پ | ی | 43 |
| ∅ | ا | 42 |
| ن | ∅ | 36 |
| ی | ∅ | 32 |
| م | ∅ | 28 |
| ∅ | ( | 28 |
| ی |   | 26 |
| ∅ | ک | 24 |
| ∅ | 2 | 21 |
| ا | ∅ | 21 |
| ۔ | ∅ | 20 |
| پ | ب | 19 |
| ∅ | ن | 19 |
| ∅ | ب | 17 |
|   | ی | 16 |
| ∅ | 1 | 16 |

### Top confusions on digit / Latin characters: original_gold

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| I | 1 | 13 |
| 1 | ∅ | 13 |
| 2 | ∅ | 12 |
| 2 | ی | 10 |
| 2 | ا | 9 |
| 0 | ∅ | 7 |
| 4 | ∅ | 6 |
| 4 | ن | 6 |
| 2 |   | 5 |
| R | ∅ | 5 |
| I | ∅ | 5 |
| 5 | ∅ | 5 |
| 2 | س | 5 |
| 2 | ن | 5 |
| 9 | 1 | 4 |
| 3 | ∅ | 4 |
| 3 | ن | 4 |
| 2 | ج | 4 |
| 0 | ی | 4 |
| 6 | و | 4 |

### Worst 15 lines: original_gold

| CER | crop | gold | pred |
|---|---|---|---|
| 1.00 | lines/FBR_0676_p09_L29.png | ہو۔ | -5% |
| 1.00 | lines/FBR_0676_p06_L04.png | 0809.3000 کے)۔ | (\(\( \le 0809.3000\) |
| 1.00 | lines/FBR_0676_p05_L31.png | 0808.1000 کے)۔ | (\(\( \) 0808.1000 |
| 1.00 | lines/FBR_0676_p04_L20.png | بستہ۔ | لیستنہر– |
| 0.97 | lines/FBR_0676_p05_L14.png | کیلے بشمول بہشتی کیلے، تازہ یا خشک شدہ۔ | م میری بیشنی سیلی، تازہ یاخشک شدہ۔میلی بشمول بہشتی سیلی، تازہ یاخشک شدہ۔ |
| 0.89 | lines/FBR_0677_p01_L15.png | "1 تا 34۔ | "_34t"1 |
| 0.87 | lines/FBR_0683_p03_L31.png | 24، 25، 26، 30 اور / Taxpayers Unit لاہور اور | Taxpayers Unit / לוזפר ופר 30 י26 י25 י26 |
| 0.83 | lines/FBR_0683_p03_L16.png | 24، 25، 26، 30 اور / Taxpayers Unit(I) اور | Taxpayers Unit(I) / 100 26 25 24 |
| 0.78 | lines/FBR_0683_p06_L03.png | ایڈیشنل ڈائریکٹر-I، انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور / (I) ایسے تمام افراد یا افراد کے طبقات جو ریجنل ٹیکس آفس | ایڈیشنل ڈائر کیٹر – 1، انٹیلی جنس ایڈیشنل کمشنر (ان لینڈ دفعہ 21A، 22، 23، (I) ایسے تمام افراد یا افراد کے ایڈیشنل ڈائر کیٹر – 1، انٹیل جنس انٹر انویسٹی گلیشن (IR) اسلام ریونیو) اینڈ انویسٹی گلیشن (IR) اسلام ریونیو) |
| 0.75 | lines/FBR_0676_p05_L24.png | دیگر | و گیر |
| 0.75 | lines/FBR_0676_p04_L21.png | دیگر | و گیر |
| 0.75 | lines/FBR_0676_p01_L29.png | دیگر | و گیر |
| 0.74 | lines/FBR_0683_p08_L33.png | ایڈیشنل ڈائریکٹر-I، انٹیلی جنس اینڈ انویسٹی گیشن (IR)، حیدر / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور / (I) ایسے تمام افراد یا افراد کے طبقات جو ریجنل ٹیکس آفس حیدر | ایڈیشنل ڈائر کیٹر -I، انٹیلی جنس ایڈیشنل کمشنر (ان لینڈ دفعہ 21A، 22، 23، (I) ایسے تمام افراد یا افراد کے ایڈیشنل ڈائر کیٹر -I، انٹیلی جنس (اینڈ انویسٹی گیشن (IR)، حیدر ریونیو) اینڈ انویسٹی گیشن (IR)، حیدر ریونیو) |
| 0.71 | lines/FBR_0683_p07_L15.png | جنس اینڈ انویسٹی گیشن (IR)، / ریونیو) / 24، 25، 26، 30 اور / طبقات جو ریجنل ٹیکس آفس | ا جنس اینڈ انویسٹی گیشن (IR)، اربونیو) اینٹر انویسٹی گیشن (IR)، اربونیو) جنس اینڈ انویسٹی گیشن (IR)، اربونیو |
| 0.69 | lines/FBR_0683_p09_L10.png | ایڈیشنل ڈائریکٹر – II، انٹیلی جنس اینڈ انویسٹی گیشن (IR)، / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور / (I) ایسے تمام افراد یا افراد کے طبقات جو ریجنل ٹیکس آفس سکھر | ایڈیشنل ڈائر کیٹر۔ II، انٹیلی ایڈیشنل کمشنر(ان لینڈ دفعہ 21A، 22، 23، (I) ایسے تمام افراد یا افراد کے جنس ایڈ انویسٹی گیشن(IR)، ریونیو) مشنر(ان کیٹر کا کا کا کا کا کا کا کا کا کا کا کا کا |
