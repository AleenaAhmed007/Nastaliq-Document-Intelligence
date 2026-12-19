# OCR evaluation

Systems: final_ft_c1s_test, final_ft_c1s_test_llm_gemini_v2_1_raw, final_ft_c1s_test_llm_gemini_v2_1_guarded, original_gold  
Reference: human-verified text (data/annotations/verified_lines.tsv): 4399 usable lines, 64 excluded/illegible  
Lines scored: 2495 (crops present in every prediction file, minus 0 with an empty reference)  
Line accounting: 2495 lines in every prediction file = 2495 scored + 0 empty reference + 0 suspect reference (excluded by heuristic, awaiting human correction)  
CER / WER = total edits (S+D+I) / total reference characters / words over all lines (micro); NED = mean of per-line edit / max(len(ref), len(pred)); can exceed 100% when the OCR inserts text  
Normalisation: full (see eval_ocr.py docstring)

### Review coverage (every line of the split is accounted for)

| split | lines | gold_ok | utrnet_ok | corrected | exclude | illegible | conflict | unreviewed | scored here |
|---|---|---|---|---|---|---|---|---|---|
| test | 2546 | 671 | 289 | 1535 | 43 | 8 | 0 | 0 | 2495 |

`original_gold` row = the original annotation scored against the verified text (annotation error rate, Evaluation A). Other rows = OCR error rate (Evaluation B).

### Overall

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| all | final_ft_c1s_test | 2495 | 8.2 | 7.2 | 28.7 | 0.124 | 33.3 |
| all | final_ft_c1s_test_llm_gemini_v2_1_raw | 2495 | 7.8 | 6.9 | 24.3 | 0.121 | 36.3 |
| all | final_ft_c1s_test_llm_gemini_v2_1_guarded | 2495 | 7.8 | 6.9 | 25.8 | 0.121 | 35.7 |
| all | original_gold | 2495 | 18.0 | 16.1 | 57.0 | 0.164 | 27.9 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test | final_ft_c1s_test | 2495 | 8.2 | 7.2 | 28.7 | 0.124 | 33.3 |
| test | final_ft_c1s_test_llm_gemini_v2_1_raw | 2495 | 7.8 | 6.9 | 24.3 | 0.121 | 36.3 |
| test | final_ft_c1s_test_llm_gemini_v2_1_guarded | 2495 | 7.8 | 6.9 | 25.8 | 0.121 | 35.7 |
| test | original_gold | 2495 | 18.0 | 16.1 | 57.0 | 0.164 | 27.9 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / photo | final_ft_c1s_test | 1088 | 6.1 | 5.1 | 25.4 | 0.122 | 28.7 |
| test / photo | final_ft_c1s_test_llm_gemini_v2_1_raw | 1088 | 6.0 | 5.1 | 22.4 | 0.121 | 31.5 |
| test / photo | final_ft_c1s_test_llm_gemini_v2_1_guarded | 1088 | 5.9 | 5.0 | 23.2 | 0.120 | 31.1 |
| test / photo | original_gold | 1088 | 15.1 | 12.8 | 55.6 | 0.162 | 22.2 |
| test / scan | final_ft_c1s_test | 1407 | 9.8 | 8.8 | 31.3 | 0.126 | 37.0 |
| test / scan | final_ft_c1s_test_llm_gemini_v2_1_raw | 1407 | 9.3 | 8.3 | 25.7 | 0.122 | 39.9 |
| test / scan | final_ft_c1s_test_llm_gemini_v2_1_guarded | 1407 | 9.3 | 8.3 | 27.8 | 0.121 | 39.3 |
| test / scan | original_gold | 1407 | 20.3 | 18.6 | 58.0 | 0.166 | 32.4 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field | final_ft_c1s_test | 162 | 6.0 | 5.3 | 21.5 | 0.096 | 24.1 |
| test / hw_field | final_ft_c1s_test_llm_gemini_v2_1_raw | 162 | 5.6 | 5.1 | 18.0 | 0.092 | 29.0 |
| test / hw_field | final_ft_c1s_test_llm_gemini_v2_1_guarded | 162 | 5.7 | 5.1 | 19.5 | 0.092 | 26.5 |
| test / hw_field | original_gold | 162 | 13.1 | 11.9 | 41.2 | 0.153 | 21.0 |
| test / num_latin | final_ft_c1s_test | 568 | 18.2 | 18.1 | 44.4 | 0.283 | 53.9 |
| test / num_latin | final_ft_c1s_test_llm_gemini_v2_1_raw | 568 | 18.2 | 18.1 | 44.4 | 0.283 | 53.9 |
| test / num_latin | final_ft_c1s_test_llm_gemini_v2_1_guarded | 568 | 18.2 | 18.1 | 44.4 | 0.283 | 53.9 |
| test / num_latin | original_gold | 568 | 5.0 | 5.0 | 14.4 | 0.125 | 81.9 |
| test / urdu | final_ft_c1s_test | 1765 | 8.1 | 6.9 | 28.9 | 0.075 | 27.6 |
| test / urdu | final_ft_c1s_test_llm_gemini_v2_1_raw | 1765 | 7.7 | 6.7 | 24.2 | 0.072 | 31.3 |
| test / urdu | final_ft_c1s_test_llm_gemini_v2_1_guarded | 1765 | 7.7 | 6.6 | 25.8 | 0.071 | 30.7 |
| test / urdu | original_gold | 1765 | 19.0 | 17.0 | 60.3 | 0.178 | 11.2 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / digits_only | final_ft_c1s_test | 490 | 19.1 | 18.4 | 53.5 | 0.288 | 54.5 |
| test / digits_only | final_ft_c1s_test_llm_gemini_v2_1_raw | 490 | 19.1 | 18.4 | 53.5 | 0.288 | 54.5 |
| test / digits_only | final_ft_c1s_test_llm_gemini_v2_1_guarded | 490 | 19.1 | 18.4 | 53.5 | 0.288 | 54.5 |
| test / digits_only | original_gold | 490 | 7.1 | 6.9 | 19.9 | 0.140 | 81.2 |
| test / latin_only | final_ft_c1s_test | 104 | 15.9 | 16.1 | 28.4 | 0.227 | 54.8 |
| test / latin_only | final_ft_c1s_test_llm_gemini_v2_1_raw | 104 | 15.9 | 16.1 | 28.4 | 0.227 | 54.8 |
| test / latin_only | final_ft_c1s_test_llm_gemini_v2_1_guarded | 104 | 15.9 | 16.1 | 28.4 | 0.227 | 54.8 |
| test / latin_only | original_gold | 104 | 1.8 | 1.8 | 5.2 | 0.023 | 88.5 |
| test / urdu+digits | final_ft_c1s_test | 722 | 7.7 | 6.2 | 30.9 | 0.092 | 11.2 |
| test / urdu+digits | final_ft_c1s_test_llm_gemini_v2_1_raw | 722 | 7.3 | 6.1 | 26.9 | 0.087 | 15.1 |
| test / urdu+digits | final_ft_c1s_test_llm_gemini_v2_1_guarded | 722 | 7.3 | 6.0 | 27.8 | 0.089 | 14.3 |
| test / urdu+digits | original_gold | 722 | 21.1 | 19.3 | 65.0 | 0.216 | 2.5 |
| test / urdu+latin | final_ft_c1s_test | 285 | 13.6 | 13.5 | 30.5 | 0.122 | 1.1 |
| test / urdu+latin | final_ft_c1s_test_llm_gemini_v2_1_raw | 285 | 13.3 | 13.3 | 25.0 | 0.118 | 4.2 |
| test / urdu+latin | final_ft_c1s_test_llm_gemini_v2_1_guarded | 285 | 13.5 | 13.4 | 29.9 | 0.120 | 1.1 |
| test / urdu+latin | original_gold | 285 | 18.7 | 16.9 | 55.5 | 0.180 | 1.8 |
| test / urdu_only | final_ft_c1s_test | 894 | 4.0 | 2.5 | 23.4 | 0.049 | 47.4 |
| test / urdu_only | final_ft_c1s_test_llm_gemini_v2_1_raw | 894 | 3.5 | 2.1 | 18.7 | 0.046 | 51.5 |
| test / urdu_only | final_ft_c1s_test_llm_gemini_v2_1_guarded | 894 | 3.3 | 1.9 | 18.6 | 0.043 | 51.6 |
| test / urdu_only | original_gold | 894 | 15.1 | 13.0 | 53.1 | 0.148 | 20.6 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / 12.5-25 | final_ft_c1s_test | 621 | 6.4 | 5.2 | 27.4 | 0.066 | 7.6 |
| test / 12.5-25 | final_ft_c1s_test_llm_gemini_v2_1_raw | 621 | 6.0 | 4.9 | 22.6 | 0.061 | 11.1 |
| test / 12.5-25 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 621 | 6.0 | 4.9 | 24.3 | 0.062 | 10.3 |
| test / 12.5-25 | original_gold | 621 | 16.7 | 14.6 | 57.1 | 0.163 | 5.5 |
| test / <=12.5 | final_ft_c1s_test | 1704 | 12.7 | 11.4 | 37.2 | 0.151 | 45.4 |
| test / <=12.5 | final_ft_c1s_test_llm_gemini_v2_1_raw | 1704 | 12.6 | 11.4 | 33.8 | 0.150 | 48.0 |
| test / <=12.5 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 1704 | 12.3 | 11.1 | 34.8 | 0.149 | 47.7 |
| test / <=12.5 | original_gold | 1704 | 22.7 | 20.3 | 65.3 | 0.168 | 38.1 |
| test / >25 | final_ft_c1s_test | 170 | 5.7 | 5.1 | 19.6 | 0.059 | 6.5 |
| test / >25 | final_ft_c1s_test_llm_gemini_v2_1_raw | 170 | 5.0 | 4.6 | 14.6 | 0.052 | 10.6 |
| test / >25 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 170 | 5.2 | 4.8 | 16.4 | 0.055 | 8.8 |
| test / >25 | original_gold | 170 | 13.9 | 12.7 | 44.8 | 0.132 | 7.6 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field / 12.5-25 | final_ft_c1s_test | 71 | 4.6 | 3.7 | 18.7 | 0.050 | 7.0 |
| test / hw_field / 12.5-25 | final_ft_c1s_test_llm_gemini_v2_1_raw | 71 | 4.2 | 3.4 | 16.4 | 0.045 | 9.9 |
| test / hw_field / 12.5-25 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 71 | 4.4 | 3.7 | 17.9 | 0.048 | 7.0 |
| test / hw_field / 12.5-25 | original_gold | 71 | 10.9 | 9.6 | 38.9 | 0.119 | 5.6 |
| test / hw_field / <=12.5 | final_ft_c1s_test | 75 | 13.4 | 12.6 | 38.4 | 0.148 | 42.7 |
| test / hw_field / <=12.5 | final_ft_c1s_test_llm_gemini_v2_1_raw | 75 | 13.1 | 12.8 | 30.0 | 0.145 | 49.3 |
| test / hw_field / <=12.5 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 75 | 12.8 | 12.3 | 32.6 | 0.142 | 46.7 |
| test / hw_field / <=12.5 | original_gold | 75 | 23.8 | 22.2 | 54.1 | 0.191 | 37.3 |
| test / hw_field / >25 | final_ft_c1s_test | 16 | 5.1 | 4.4 | 19.4 | 0.053 | 12.5 |
| test / hw_field / >25 | final_ft_c1s_test_llm_gemini_v2_1_raw | 16 | 4.7 | 4.3 | 14.8 | 0.052 | 18.8 |
| test / hw_field / >25 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 16 | 4.7 | 4.2 | 15.7 | 0.052 | 18.8 |
| test / hw_field / >25 | original_gold | 16 | 12.5 | 11.2 | 40.5 | 0.120 | 12.5 |
| test / num_latin / 12.5-25 | final_ft_c1s_test | 18 | 4.9 | 5.0 | 22.1 | 0.042 | 55.6 |
| test / num_latin / 12.5-25 | final_ft_c1s_test_llm_gemini_v2_1_raw | 18 | 4.9 | 5.0 | 22.1 | 0.042 | 55.6 |
| test / num_latin / 12.5-25 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 18 | 4.9 | 5.0 | 22.1 | 0.042 | 55.6 |
| test / num_latin / 12.5-25 | original_gold | 18 | 0.5 | 0.5 | 2.6 | 0.004 | 94.4 |
| test / num_latin / <=12.5 | final_ft_c1s_test | 540 | 25.3 | 24.2 | 55.5 | 0.296 | 53.9 |
| test / num_latin / <=12.5 | final_ft_c1s_test_llm_gemini_v2_1_raw | 540 | 25.3 | 24.2 | 55.5 | 0.296 | 53.9 |
| test / num_latin / <=12.5 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 540 | 25.3 | 24.2 | 55.5 | 0.296 | 53.9 |
| test / num_latin / <=12.5 | original_gold | 540 | 7.1 | 7.0 | 19.0 | 0.131 | 81.1 |
| test / num_latin / >25 | final_ft_c1s_test | 10 | 1.2 | 1.5 | 5.7 | 0.012 | 50.0 |
| test / num_latin / >25 | final_ft_c1s_test_llm_gemini_v2_1_raw | 10 | 1.2 | 1.5 | 5.7 | 0.012 | 50.0 |
| test / num_latin / >25 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 10 | 1.2 | 1.5 | 5.7 | 0.012 | 50.0 |
| test / num_latin / >25 | original_gold | 10 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| test / urdu / 12.5-25 | final_ft_c1s_test | 532 | 6.7 | 5.4 | 28.8 | 0.069 | 6.0 |
| test / urdu / 12.5-25 | final_ft_c1s_test_llm_gemini_v2_1_raw | 532 | 6.2 | 5.1 | 23.5 | 0.064 | 9.8 |
| test / urdu / 12.5-25 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 532 | 6.2 | 5.0 | 25.3 | 0.064 | 9.2 |
| test / urdu / 12.5-25 | original_gold | 532 | 17.7 | 15.5 | 60.3 | 0.174 | 2.4 |
| test / urdu / <=12.5 | final_ft_c1s_test | 1089 | 11.6 | 10.1 | 35.5 | 0.080 | 41.4 |
| test / urdu / <=12.5 | final_ft_c1s_test_llm_gemini_v2_1_raw | 1089 | 11.5 | 10.1 | 31.9 | 0.079 | 45.0 |
| test / urdu / <=12.5 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 1089 | 11.3 | 9.9 | 33.0 | 0.077 | 44.6 |
| test / urdu / <=12.5 | original_gold | 1089 | 23.9 | 21.5 | 70.1 | 0.185 | 16.9 |
| test / urdu / >25 | final_ft_c1s_test | 144 | 5.9 | 5.3 | 20.0 | 0.063 | 2.8 |
| test / urdu / >25 | final_ft_c1s_test_llm_gemini_v2_1_raw | 144 | 5.1 | 4.7 | 14.8 | 0.055 | 6.9 |
| test / urdu / >25 | final_ft_c1s_test_llm_gemini_v2_1_guarded | 144 | 5.4 | 5.0 | 16.7 | 0.058 | 4.9 |
| test / urdu / >25 | original_gold | 144 | 14.4 | 13.2 | 46.4 | 0.143 | 0.7 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field / photo | final_ft_c1s_test | 95 | 5.3 | 4.6 | 19.7 | 0.093 | 20.0 |
| test / hw_field / photo | final_ft_c1s_test_llm_gemini_v2_1_raw | 95 | 4.9 | 4.4 | 16.2 | 0.088 | 28.4 |
| test / hw_field / photo | final_ft_c1s_test_llm_gemini_v2_1_guarded | 95 | 5.0 | 4.4 | 17.6 | 0.086 | 25.3 |
| test / hw_field / photo | original_gold | 95 | 12.5 | 11.4 | 41.0 | 0.141 | 18.9 |
| test / hw_field / scan | final_ft_c1s_test | 67 | 7.2 | 6.5 | 24.9 | 0.099 | 29.9 |
| test / hw_field / scan | final_ft_c1s_test_llm_gemini_v2_1_raw | 67 | 6.8 | 6.3 | 21.3 | 0.098 | 29.9 |
| test / hw_field / scan | final_ft_c1s_test_llm_gemini_v2_1_guarded | 67 | 7.1 | 6.4 | 23.1 | 0.100 | 28.4 |
| test / hw_field / scan | original_gold | 67 | 14.3 | 12.8 | 41.6 | 0.169 | 23.9 |
| test / num_latin / photo | final_ft_c1s_test | 192 | 31.6 | 29.7 | 74.8 | 0.345 | 46.9 |
| test / num_latin / photo | final_ft_c1s_test_llm_gemini_v2_1_raw | 192 | 31.6 | 29.7 | 74.8 | 0.345 | 46.9 |
| test / num_latin / photo | final_ft_c1s_test_llm_gemini_v2_1_guarded | 192 | 31.6 | 29.7 | 74.8 | 0.345 | 46.9 |
| test / num_latin / photo | original_gold | 192 | 6.5 | 6.4 | 22.0 | 0.155 | 76.6 |
| test / num_latin / scan | final_ft_c1s_test | 376 | 12.3 | 12.6 | 32.6 | 0.251 | 57.4 |
| test / num_latin / scan | final_ft_c1s_test_llm_gemini_v2_1_raw | 376 | 12.3 | 12.6 | 32.6 | 0.251 | 57.4 |
| test / num_latin / scan | final_ft_c1s_test_llm_gemini_v2_1_guarded | 376 | 12.3 | 12.6 | 32.6 | 0.251 | 57.4 |
| test / num_latin / scan | original_gold | 376 | 4.3 | 4.4 | 11.4 | 0.109 | 84.6 |
| test / urdu / photo | final_ft_c1s_test | 801 | 5.6 | 4.4 | 25.1 | 0.072 | 25.3 |
| test / urdu / photo | final_ft_c1s_test_llm_gemini_v2_1_raw | 801 | 5.5 | 4.5 | 22.2 | 0.071 | 28.2 |
| test / urdu / photo | final_ft_c1s_test_llm_gemini_v2_1_guarded | 801 | 5.4 | 4.3 | 22.8 | 0.070 | 28.0 |
| test / urdu / photo | original_gold | 801 | 15.7 | 13.2 | 58.9 | 0.166 | 9.5 |
| test / urdu / scan | final_ft_c1s_test | 964 | 9.9 | 8.7 | 31.6 | 0.079 | 29.5 |
| test / urdu / scan | final_ft_c1s_test_llm_gemini_v2_1_raw | 964 | 9.3 | 8.2 | 25.6 | 0.073 | 33.8 |
| test / urdu / scan | final_ft_c1s_test_llm_gemini_v2_1_guarded | 964 | 9.3 | 8.2 | 27.9 | 0.072 | 33.0 |
| test / urdu / scan | original_gold | 964 | 21.4 | 19.7 | 61.3 | 0.188 | 12.7 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| test / digits_only | final_ft_c1s_test | 490 | 2498 | 5.1 | 4.8 | 19.1 | 9.2 | 7.4 | 2.4 |
| test / digits_only | final_ft_c1s_test_llm_gemini_v2_1_raw | 490 | 2498 | 5.1 | 4.8 | 19.1 | 9.2 | 7.4 | 2.4 |
| test / digits_only | final_ft_c1s_test_llm_gemini_v2_1_guarded | 490 | 2498 | 5.1 | 4.8 | 19.1 | 9.2 | 7.4 | 2.4 |
| test / digits_only | original_gold | 490 | 2498 | 5.1 | 5.1 | 7.1 | 5.3 | 0.6 | 1.2 |
| test / latin_only | final_ft_c1s_test | 104 | 2067 | 19.9 | 17.4 | 15.9 | 3.5 | 12.4 | 0.0 |
| test / latin_only | final_ft_c1s_test_llm_gemini_v2_1_raw | 104 | 2067 | 19.9 | 17.4 | 15.9 | 3.5 | 12.4 | 0.0 |
| test / latin_only | final_ft_c1s_test_llm_gemini_v2_1_guarded | 104 | 2067 | 19.9 | 17.4 | 15.9 | 3.5 | 12.4 | 0.0 |
| test / latin_only | original_gold | 104 | 2067 | 19.9 | 19.7 | 1.8 | 0.7 | 1.0 | 0.0 |
| test / urdu+digits | final_ft_c1s_test | 722 | 52776 | 73.1 | 71.3 | 7.7 | 2.6 | 3.7 | 1.3 |
| test / urdu+digits | final_ft_c1s_test_llm_gemini_v2_1_raw | 722 | 52776 | 73.1 | 71.6 | 7.3 | 2.4 | 3.5 | 1.5 |
| test / urdu+digits | final_ft_c1s_test_llm_gemini_v2_1_guarded | 722 | 52776 | 73.1 | 71.6 | 7.3 | 2.5 | 3.5 | 1.4 |
| test / urdu+digits | original_gold | 722 | 52776 | 73.1 | 70.6 | 21.1 | 10.3 | 7.1 | 3.7 |
| test / urdu+latin | final_ft_c1s_test | 285 | 31796 | 111.6 | 104.8 | 13.6 | 5.4 | 7.1 | 1.0 |
| test / urdu+latin | final_ft_c1s_test_llm_gemini_v2_1_raw | 285 | 31796 | 111.6 | 104.9 | 13.3 | 4.2 | 7.5 | 1.6 |
| test / urdu+latin | final_ft_c1s_test_llm_gemini_v2_1_guarded | 285 | 31796 | 111.6 | 104.8 | 13.5 | 5.3 | 7.1 | 1.0 |
| test / urdu+latin | original_gold | 285 | 31796 | 111.6 | 107.1 | 18.7 | 8.9 | 6.9 | 2.9 |
| test / urdu_only | final_ft_c1s_test | 894 | 43406 | 48.6 | 48.4 | 4.0 | 1.2 | 1.6 | 1.2 |
| test / urdu_only | final_ft_c1s_test_llm_gemini_v2_1_raw | 894 | 43406 | 48.6 | 48.6 | 3.5 | 0.8 | 1.3 | 1.4 |
| test / urdu_only | final_ft_c1s_test_llm_gemini_v2_1_guarded | 894 | 43406 | 48.6 | 48.6 | 3.3 | 0.7 | 1.2 | 1.3 |
| test / urdu_only | original_gold | 894 | 43406 | 48.6 | 47.6 | 15.1 | 7.8 | 4.6 | 2.6 |

### Top character confusions on Urdu lines: final_ft_c1s_test

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 1272 |
| ∅ |   | 1181 |
| ا | ∅ | 217 |
| ی | ∅ | 202 |
| ر | ∅ | 175 |
| م | ∅ | 166 |
| و | ∅ | 128 |
| ہ | ∅ | 121 |
| ک | ∅ | 104 |
| ن | ∅ | 95 |
| ت | ∅ | 92 |
| - | ۔ | 89 |
| س | ∅ | 88 |
| ب | ∅ | 83 |
| ل | ∅ | 79 |
| د | ∅ | 78 |
| پ | ∅ | 76 |
| ۔ | ∅ | 72 |
| 0 | ∅ | 68 |
| / | ∅ | 66 |

### Top confusions on digit / Latin characters: final_ft_c1s_test

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 96 |
| 1 | ∅ | 80 |
| a | ∅ | 70 |
| e | ∅ | 68 |
| 2 | ∅ | 68 |
| s | ∅ | 57 |
| 6 | ∅ | 48 |
| i | ∅ | 47 |
| 0 | 1 | 45 |
| r | ∅ | 42 |
| n | ∅ | 38 |
| t | ∅ | 32 |
| 3 | ∅ | 30 |
| 2 | - | 30 |
| 8 | ∅ | 29 |
| w | ∅ | 29 |
| l | ∅ | 26 |
| j | ∅ | 25 |
| i | e | 25 |
| A | ∅ | 24 |

### Worst 15 lines: final_ft_c1s_test

| CER | crop | gold | pred |
|---|---|---|---|
| 3.00 | lines/AJK_0072_p01_L19.png | 3 | ied |
| 3.00 | lines/AJK_0013_p01_L21.png | 3 | i 1 |
| 2.00 | lines/AJK_0329_p01_L22.png | -4 | a. / |
| 2.00 | lines/AJK_0060_p01_L15.png | 4 | ud |
| 2.00 | lines/AJK_0003_p01_L01.png | 64 | py A |
| 1.67 | lines/AJK_0049_p02_L75.png | -11 | ~ § / |
| 1.50 | lines/AJK_0330_p01_L19.png | -1 | = / |
| 1.50 | lines/AJK_0330_p01_L01.png | 22 | لit |
| 1.50 | lines/AJK_0301_p01_L27.png | 4۔ | ww. |
| 1.50 | lines/AJK_0002_p01_L01.png | 65 | pil |
| 1.33 | lines/AJK_0075_p01_L110.png | جرمانہ | rE/ TEES |
| 1.17 | lines/AJK_0075_p01_L107.png | تاخیری | Sud bud |
| 1.00 | lines/AJK_0401_p02_L22.png | Office: |  |
| 1.00 | lines/AJK_0401_p01_L34.png | -12 | ob |
| 1.00 | lines/AJK_0401_p01_L23.png | _7 | i |

### Top character confusions on Urdu lines: final_ft_c1s_test_llm_gemini_v2_1_raw

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
| ∅ |   | 1187 |
|   | ∅ | 1089 |
| ا | ∅ | 250 |
| ی | ∅ | 221 |
| ر | ∅ | 186 |
| و | ∅ | 133 |
| م | ∅ | 130 |
| ک | ∅ | 106 |
| ہ | ∅ | 95 |
| ت | ∅ | 93 |
| / | ∅ | 93 |
| ن | ∅ | 89 |
| - | ۔ | 88 |
| ل | ∅ | 84 |
| ب | ∅ | 83 |
| 0 | ∅ | 73 |
| ۔ | ∅ | 71 |
| س | ∅ | 71 |
| ∅ | ی | 70 |
| - | ∅ | 70 |

### Top confusions on digit / Latin characters: final_ft_c1s_test_llm_gemini_v2_1_raw

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 100 |
| 1 | ∅ | 92 |
| a | ∅ | 83 |
| e | ∅ | 75 |
| 2 | ∅ | 72 |
| i | ∅ | 60 |
| s | ∅ | 57 |
| r | ∅ | 50 |
| 6 | ∅ | 47 |
| 0 | 1 | 46 |
| n | ∅ | 41 |
| j | ∅ | 37 |
| o | ∅ | 35 |
| 3 | ∅ | 34 |
| t | ∅ | 34 |
| k | ∅ | 33 |
| 8 | ∅ | 31 |
| l | ∅ | 28 |
| c | ∅ | 27 |
| D | ∅ | 24 |

### Worst 15 lines: final_ft_c1s_test_llm_gemini_v2_1_raw

| CER | crop | gold | pred |
|---|---|---|---|
| 3.00 | lines/AJK_0072_p01_L19.png | 3 | ied |
| 3.00 | lines/AJK_0013_p01_L21.png | 3 | i 1 |
| 2.00 | lines/AJK_0329_p01_L22.png | -4 | a. / |
| 2.00 | lines/AJK_0075_p01_L67.png | روپ | پروسیسنگ |
| 2.00 | lines/AJK_0060_p01_L15.png | 4 | ud |
| 2.00 | lines/AJK_0003_p01_L01.png | 64 | py A |
| 1.67 | lines/AJK_0049_p02_L75.png | -11 | ~ § / |
| 1.50 | lines/AJK_0330_p01_L19.png | -1 | = / |
| 1.50 | lines/AJK_0330_p01_L01.png | 22 | لit |
| 1.50 | lines/AJK_0301_p01_L27.png | 4۔ | ww. |
| 1.50 | lines/AJK_0002_p01_L01.png | 65 | pil |
| 1.33 | lines/AJK_0075_p01_L110.png | جرمانہ | rE/ TEES |
| 1.17 | lines/AJK_0075_p01_L107.png | تاخیری | Sud bud |
| 1.00 | lines/AJK_0401_p02_L22.png | Office: |  |
| 1.00 | lines/AJK_0401_p01_L34.png | -12 | ob |

### Top character confusions on Urdu lines: final_ft_c1s_test_llm_gemini_v2_1_guarded

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
| ∅ |   | 1173 |
|   | ∅ | 1083 |
| ا | ∅ | 219 |
| ی | ∅ | 205 |
| ر | ∅ | 171 |
| م | ∅ | 139 |
| و | ∅ | 128 |
| ہ | ∅ | 107 |
| ک | ∅ | 99 |
| ت | ∅ | 92 |
| - | ۔ | 91 |
| ب | ∅ | 87 |
| ن | ∅ | 86 |
| ل | ∅ | 78 |
| س | ∅ | 77 |
| / |   | 71 |
| ۔ | ∅ | 70 |
| / | ∅ | 69 |
| 0 | ∅ | 68 |
| د | ∅ | 63 |

### Top confusions on digit / Latin characters: final_ft_c1s_test_llm_gemini_v2_1_guarded

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 96 |
| 1 | ∅ | 81 |
| a | ∅ | 70 |
| 2 | ∅ | 69 |
| e | ∅ | 68 |
| s | ∅ | 57 |
| i | ∅ | 47 |
| 6 | ∅ | 47 |
| 0 | 1 | 45 |
| r | ∅ | 42 |
| n | ∅ | 38 |
| t | ∅ | 31 |
| 3 | ∅ | 29 |
| 8 | ∅ | 29 |
| 2 | - | 29 |
| w | ∅ | 29 |
| l | ∅ | 26 |
| j | ∅ | 25 |
| i | e | 25 |
| A | ∅ | 24 |

### Worst 15 lines: final_ft_c1s_test_llm_gemini_v2_1_guarded

| CER | crop | gold | pred |
|---|---|---|---|
| 3.00 | lines/AJK_0072_p01_L19.png | 3 | ied |
| 3.00 | lines/AJK_0013_p01_L21.png | 3 | i 1 |
| 2.00 | lines/AJK_0329_p01_L22.png | -4 | a. / |
| 2.00 | lines/AJK_0060_p01_L15.png | 4 | ud |
| 2.00 | lines/AJK_0003_p01_L01.png | 64 | py A |
| 1.67 | lines/AJK_0049_p02_L75.png | -11 | ~ § / |
| 1.50 | lines/AJK_0330_p01_L19.png | -1 | = / |
| 1.50 | lines/AJK_0330_p01_L01.png | 22 | لit |
| 1.50 | lines/AJK_0301_p01_L27.png | 4۔ | ww. |
| 1.50 | lines/AJK_0002_p01_L01.png | 65 | pil |
| 1.33 | lines/AJK_0075_p01_L110.png | جرمانہ | rE/ TEES |
| 1.17 | lines/AJK_0075_p01_L107.png | تاخیری | Sud bud |
| 1.00 | lines/AJK_0401_p02_L22.png | Office: |  |
| 1.00 | lines/AJK_0401_p01_L34.png | -12 | ob |
| 1.00 | lines/AJK_0401_p01_L23.png | _7 | i |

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
| 1 | ∅ | 46 |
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
