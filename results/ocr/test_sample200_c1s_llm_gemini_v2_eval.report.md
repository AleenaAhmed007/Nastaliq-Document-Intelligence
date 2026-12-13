# OCR evaluation

Systems: test_sample200_c1s, test_sample200_c1s_llm_gemini_v2_raw, test_sample200_c1s_llm_gemini_v2_guarded, original_gold  
Reference: human-verified text (data/annotations/verified_lines.tsv): 4399 usable lines, 64 excluded/illegible  
Lines scored: 265 (crops present in every prediction file, minus 0 with an empty reference)  
Line accounting: 265 lines in every prediction file = 265 scored + 0 empty reference + 0 suspect reference (excluded by heuristic, awaiting human correction)  
CER / WER = total edits (S+D+I) / total reference characters / words over all lines (micro); NED = mean of per-line edit / max(len(ref), len(pred)); can exceed 100% when the OCR inserts text  
Normalisation: full (see eval_ocr.py docstring)

### Review coverage (every line of the split is accounted for)

| split | lines | gold_ok | utrnet_ok | corrected | exclude | illegible | conflict | unreviewed | scored here |
|---|---|---|---|---|---|---|---|---|---|
| test | 2546 | 671 | 289 | 1535 | 43 | 8 | 0 | 0 | 265 |

`original_gold` row = the original annotation scored against the verified text (annotation error rate, Evaluation A). Other rows = OCR error rate (Evaluation B).

### Overall

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| all | test_sample200_c1s | 265 | 7.9 | 6.5 | 30.7 | 0.167 | 19.6 |
| all | test_sample200_c1s_llm_gemini_v2_raw | 265 | 7.1 | 6.0 | 25.2 | 0.162 | 25.3 |
| all | test_sample200_c1s_llm_gemini_v2_guarded | 265 | 7.1 | 5.9 | 26.0 | 0.162 | 24.2 |
| all | original_gold | 265 | 17.4 | 15.3 | 58.1 | 0.178 | 21.5 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test | test_sample200_c1s | 265 | 7.9 | 6.5 | 30.7 | 0.167 | 19.6 |
| test | test_sample200_c1s_llm_gemini_v2_raw | 265 | 7.1 | 6.0 | 25.2 | 0.162 | 25.3 |
| test | test_sample200_c1s_llm_gemini_v2_guarded | 265 | 7.1 | 5.9 | 26.0 | 0.162 | 24.2 |
| test | original_gold | 265 | 17.4 | 15.3 | 58.1 | 0.178 | 21.5 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / photo | test_sample200_c1s | 120 | 6.6 | 5.5 | 28.6 | 0.151 | 15.8 |
| test / photo | test_sample200_c1s_llm_gemini_v2_raw | 120 | 5.4 | 4.5 | 20.7 | 0.140 | 23.3 |
| test / photo | test_sample200_c1s_llm_gemini_v2_guarded | 120 | 5.5 | 4.5 | 21.9 | 0.140 | 22.5 |
| test / photo | original_gold | 120 | 16.2 | 14.5 | 55.2 | 0.170 | 24.2 |
| test / scan | test_sample200_c1s | 145 | 9.2 | 7.6 | 33.4 | 0.181 | 22.8 |
| test / scan | test_sample200_c1s_llm_gemini_v2_raw | 145 | 9.0 | 7.5 | 30.8 | 0.180 | 26.9 |
| test / scan | test_sample200_c1s_llm_gemini_v2_guarded | 145 | 9.0 | 7.4 | 31.0 | 0.179 | 25.5 |
| test / scan | original_gold | 145 | 18.8 | 16.2 | 61.6 | 0.185 | 19.3 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field | test_sample200_c1s | 13 | 10.0 | 9.2 | 29.6 | 0.165 | 7.7 |
| test / hw_field | test_sample200_c1s_llm_gemini_v2_raw | 13 | 10.1 | 9.7 | 27.6 | 0.163 | 7.7 |
| test / hw_field | test_sample200_c1s_llm_gemini_v2_guarded | 13 | 10.2 | 9.8 | 27.6 | 0.164 | 7.7 |
| test / hw_field | original_gold | 13 | 14.6 | 13.1 | 45.4 | 0.186 | 15.4 |
| test / num_latin | test_sample200_c1s | 60 | 37.0 | 36.0 | 78.8 | 0.515 | 23.3 |
| test / num_latin | test_sample200_c1s_llm_gemini_v2_raw | 60 | 37.0 | 36.0 | 78.8 | 0.515 | 23.3 |
| test / num_latin | test_sample200_c1s_llm_gemini_v2_guarded | 60 | 37.0 | 36.0 | 78.8 | 0.515 | 23.3 |
| test / num_latin | original_gold | 60 | 12.2 | 12.1 | 25.8 | 0.200 | 73.3 |
| test / urdu | test_sample200_c1s | 192 | 7.3 | 5.8 | 29.7 | 0.059 | 19.3 |
| test / urdu | test_sample200_c1s_llm_gemini_v2_raw | 192 | 6.5 | 5.2 | 23.9 | 0.051 | 27.1 |
| test / urdu | test_sample200_c1s_llm_gemini_v2_guarded | 192 | 6.5 | 5.2 | 24.8 | 0.051 | 25.5 |
| test / urdu | original_gold | 192 | 17.7 | 15.5 | 59.5 | 0.171 | 5.7 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / digits_only | test_sample200_c1s | 50 | 47.8 | 46.2 | 92.3 | 0.590 | 12.0 |
| test / digits_only | test_sample200_c1s_llm_gemini_v2_raw | 50 | 47.8 | 46.2 | 92.3 | 0.590 | 12.0 |
| test / digits_only | test_sample200_c1s_llm_gemini_v2_guarded | 50 | 47.8 | 46.2 | 92.3 | 0.590 | 12.0 |
| test / digits_only | original_gold | 50 | 16.8 | 16.5 | 30.8 | 0.234 | 70.0 |
| test / latin_only | test_sample200_c1s | 12 | 14.6 | 14.3 | 29.4 | 0.159 | 75.0 |
| test / latin_only | test_sample200_c1s_llm_gemini_v2_raw | 12 | 14.6 | 14.3 | 29.4 | 0.159 | 75.0 |
| test / latin_only | test_sample200_c1s_llm_gemini_v2_guarded | 12 | 14.6 | 14.3 | 29.4 | 0.159 | 75.0 |
| test / latin_only | original_gold | 12 | 2.1 | 2.2 | 5.9 | 0.024 | 91.7 |
| test / urdu+digits | test_sample200_c1s | 72 | 9.0 | 7.4 | 33.4 | 0.075 | 5.6 |
| test / urdu+digits | test_sample200_c1s_llm_gemini_v2_raw | 72 | 8.7 | 7.2 | 28.2 | 0.070 | 16.7 |
| test / urdu+digits | test_sample200_c1s_llm_gemini_v2_guarded | 72 | 8.6 | 7.2 | 28.8 | 0.070 | 15.3 |
| test / urdu+digits | original_gold | 72 | 21.9 | 20.6 | 62.8 | 0.227 | 0.0 |
| test / urdu+latin | test_sample200_c1s | 42 | 9.9 | 9.2 | 30.1 | 0.108 | 4.8 |
| test / urdu+latin | test_sample200_c1s_llm_gemini_v2_raw | 42 | 9.1 | 8.5 | 25.0 | 0.099 | 7.1 |
| test / urdu+latin | test_sample200_c1s_llm_gemini_v2_guarded | 42 | 9.1 | 8.5 | 26.7 | 0.100 | 4.8 |
| test / urdu+latin | original_gold | 42 | 16.9 | 14.5 | 60.9 | 0.178 | 0.0 |
| test / urdu_only | test_sample200_c1s | 89 | 4.0 | 2.0 | 25.8 | 0.033 | 34.8 |
| test / urdu_only | test_sample200_c1s_llm_gemini_v2_raw | 89 | 2.9 | 1.3 | 19.3 | 0.025 | 41.6 |
| test / urdu_only | test_sample200_c1s_llm_gemini_v2_guarded | 89 | 2.9 | 1.3 | 19.8 | 0.025 | 40.4 |
| test / urdu_only | original_gold | 89 | 13.5 | 10.7 | 53.4 | 0.127 | 12.4 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / 12.5-25 | test_sample200_c1s | 86 | 5.7 | 4.2 | 27.9 | 0.058 | 2.3 |
| test / 12.5-25 | test_sample200_c1s_llm_gemini_v2_raw | 86 | 5.0 | 3.8 | 22.0 | 0.051 | 9.3 |
| test / 12.5-25 | test_sample200_c1s_llm_gemini_v2_guarded | 86 | 5.0 | 3.7 | 23.1 | 0.051 | 5.8 |
| test / 12.5-25 | original_gold | 86 | 14.9 | 13.0 | 54.4 | 0.151 | 2.3 |
| test / <=12.5 | test_sample200_c1s | 162 | 12.3 | 10.8 | 40.2 | 0.233 | 30.2 |
| test / <=12.5 | test_sample200_c1s_llm_gemini_v2_raw | 162 | 11.2 | 10.0 | 33.9 | 0.228 | 35.2 |
| test / <=12.5 | test_sample200_c1s_llm_gemini_v2_guarded | 162 | 11.2 | 10.0 | 34.5 | 0.228 | 35.2 |
| test / <=12.5 | original_gold | 162 | 25.9 | 23.2 | 73.5 | 0.199 | 34.0 |
| test / >25 | test_sample200_c1s | 17 | 7.7 | 6.7 | 24.5 | 0.090 | 5.9 |
| test / >25 | test_sample200_c1s_llm_gemini_v2_raw | 17 | 7.4 | 6.3 | 21.9 | 0.087 | 11.8 |
| test / >25 | test_sample200_c1s_llm_gemini_v2_guarded | 17 | 7.6 | 6.5 | 22.4 | 0.089 | 11.8 |
| test / >25 | original_gold | 17 | 10.9 | 8.3 | 44.3 | 0.114 | 0.0 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field / 12.5-25 | test_sample200_c1s | 5 | 5.8 | 5.2 | 21.1 | 0.068 | 0.0 |
| test / hw_field / 12.5-25 | test_sample200_c1s_llm_gemini_v2_raw | 5 | 4.5 | 4.1 | 17.9 | 0.053 | 0.0 |
| test / hw_field / 12.5-25 | test_sample200_c1s_llm_gemini_v2_guarded | 5 | 4.7 | 4.3 | 17.9 | 0.056 | 0.0 |
| test / hw_field / 12.5-25 | original_gold | 5 | 8.8 | 7.4 | 37.9 | 0.088 | 0.0 |
| test / hw_field / <=12.5 | test_sample200_c1s | 6 | 24.3 | 22.4 | 71.4 | 0.256 | 16.7 |
| test / hw_field / <=12.5 | test_sample200_c1s_llm_gemini_v2_raw | 6 | 22.6 | 22.4 | 50.0 | 0.249 | 16.7 |
| test / hw_field / <=12.5 | test_sample200_c1s_llm_gemini_v2_guarded | 6 | 22.6 | 22.4 | 50.0 | 0.249 | 16.7 |
| test / hw_field / <=12.5 | original_gold | 6 | 33.9 | 32.7 | 71.4 | 0.266 | 33.3 |
| test / hw_field / >25 | test_sample200_c1s | 2 | 12.6 | 11.0 | 34.9 | 0.135 | 0.0 |
| test / hw_field / >25 | test_sample200_c1s_llm_gemini_v2_raw | 2 | 17.1 | 16.0 | 41.9 | 0.180 | 0.0 |
| test / hw_field / >25 | test_sample200_c1s_llm_gemini_v2_guarded | 2 | 17.1 | 16.0 | 41.9 | 0.180 | 0.0 |
| test / hw_field / >25 | original_gold | 2 | 18.5 | 15.5 | 53.5 | 0.192 | 0.0 |
| test / num_latin / 12.5-25 | test_sample200_c1s | 2 | 4.4 | 4.7 | 16.7 | 0.058 | 50.0 |
| test / num_latin / 12.5-25 | test_sample200_c1s_llm_gemini_v2_raw | 2 | 4.4 | 4.7 | 16.7 | 0.058 | 50.0 |
| test / num_latin / 12.5-25 | test_sample200_c1s_llm_gemini_v2_guarded | 2 | 4.4 | 4.7 | 16.7 | 0.058 | 50.0 |
| test / num_latin / 12.5-25 | original_gold | 2 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| test / num_latin / <=12.5 | test_sample200_c1s | 58 | 48.0 | 46.0 | 85.0 | 0.531 | 22.4 |
| test / num_latin / <=12.5 | test_sample200_c1s_llm_gemini_v2_raw | 58 | 48.0 | 46.0 | 85.0 | 0.531 | 22.4 |
| test / num_latin / <=12.5 | test_sample200_c1s_llm_gemini_v2_guarded | 58 | 48.0 | 46.0 | 85.0 | 0.531 | 22.4 |
| test / num_latin / <=12.5 | original_gold | 58 | 16.3 | 16.0 | 28.3 | 0.207 | 72.4 |
| test / urdu / 12.5-25 | test_sample200_c1s | 79 | 5.7 | 4.1 | 28.3 | 0.058 | 1.3 |
| test / urdu / 12.5-25 | test_sample200_c1s_llm_gemini_v2_raw | 79 | 5.1 | 3.8 | 22.3 | 0.051 | 8.9 |
| test / urdu / 12.5-25 | test_sample200_c1s_llm_gemini_v2_guarded | 79 | 5.0 | 3.7 | 23.4 | 0.051 | 5.1 |
| test / urdu / 12.5-25 | original_gold | 79 | 15.4 | 13.4 | 55.5 | 0.159 | 0.0 |
| test / urdu / <=12.5 | test_sample200_c1s | 98 | 10.5 | 8.8 | 36.2 | 0.056 | 35.7 |
| test / urdu / <=12.5 | test_sample200_c1s_llm_gemini_v2_raw | 98 | 9.4 | 7.9 | 29.7 | 0.048 | 43.9 |
| test / urdu / <=12.5 | test_sample200_c1s_llm_gemini_v2_guarded | 98 | 9.4 | 7.9 | 30.3 | 0.048 | 43.9 |
| test / urdu / <=12.5 | original_gold | 98 | 26.1 | 23.3 | 77.0 | 0.190 | 11.2 |
| test / urdu / >25 | test_sample200_c1s | 15 | 7.2 | 6.3 | 23.5 | 0.084 | 6.7 |
| test / urdu / >25 | test_sample200_c1s_llm_gemini_v2_raw | 15 | 6.5 | 5.4 | 19.9 | 0.075 | 13.3 |
| test / urdu / >25 | test_sample200_c1s_llm_gemini_v2_guarded | 15 | 6.7 | 5.7 | 20.4 | 0.077 | 13.3 |
| test / urdu / >25 | original_gold | 15 | 10.2 | 7.7 | 43.4 | 0.104 | 0.0 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field / photo | test_sample200_c1s | 2 | 21.2 | 17.7 | 100.0 | 0.180 | 0.0 |
| test / hw_field / photo | test_sample200_c1s_llm_gemini_v2_raw | 2 | 18.2 | 17.7 | 66.7 | 0.160 | 0.0 |
| test / hw_field / photo | test_sample200_c1s_llm_gemini_v2_guarded | 2 | 18.2 | 17.7 | 66.7 | 0.160 | 0.0 |
| test / hw_field / photo | original_gold | 2 | 30.3 | 30.6 | 83.3 | 0.300 | 0.0 |
| test / hw_field / scan | test_sample200_c1s | 11 | 9.1 | 8.4 | 26.7 | 0.162 | 9.1 |
| test / hw_field / scan | test_sample200_c1s_llm_gemini_v2_raw | 11 | 9.5 | 9.0 | 26.0 | 0.164 | 9.1 |
| test / hw_field / scan | test_sample200_c1s_llm_gemini_v2_guarded | 11 | 9.6 | 9.1 | 26.0 | 0.165 | 9.1 |
| test / hw_field / scan | original_gold | 11 | 13.3 | 11.5 | 43.8 | 0.165 | 18.2 |
| test / num_latin / photo | test_sample200_c1s | 29 | 40.0 | 37.9 | 71.0 | 0.424 | 37.9 |
| test / num_latin / photo | test_sample200_c1s_llm_gemini_v2_raw | 29 | 40.0 | 37.9 | 71.0 | 0.424 | 37.9 |
| test / num_latin / photo | test_sample200_c1s_llm_gemini_v2_guarded | 29 | 40.0 | 37.9 | 71.0 | 0.424 | 37.9 |
| test / num_latin / photo | original_gold | 29 | 9.5 | 9.7 | 16.1 | 0.148 | 82.8 |
| test / num_latin / scan | test_sample200_c1s | 31 | 35.2 | 34.8 | 85.7 | 0.600 | 9.7 |
| test / num_latin / scan | test_sample200_c1s_llm_gemini_v2_raw | 31 | 35.2 | 34.8 | 85.7 | 0.600 | 9.7 |
| test / num_latin / scan | test_sample200_c1s_llm_gemini_v2_guarded | 31 | 35.2 | 34.8 | 85.7 | 0.600 | 9.7 |
| test / num_latin / scan | original_gold | 31 | 13.9 | 13.7 | 34.3 | 0.249 | 64.5 |
| test / urdu / photo | test_sample200_c1s | 89 | 6.2 | 4.9 | 27.5 | 0.061 | 9.0 |
| test / urdu / photo | test_sample200_c1s_llm_gemini_v2_raw | 89 | 4.9 | 4.0 | 19.6 | 0.047 | 19.1 |
| test / urdu / photo | test_sample200_c1s_llm_gemini_v2_guarded | 89 | 5.0 | 4.0 | 20.9 | 0.048 | 18.0 |
| test / urdu / photo | original_gold | 89 | 16.2 | 14.4 | 55.8 | 0.174 | 5.6 |
| test / urdu / scan | test_sample200_c1s | 103 | 8.7 | 6.8 | 32.7 | 0.056 | 28.2 |
| test / urdu / scan | test_sample200_c1s_llm_gemini_v2_raw | 103 | 8.4 | 6.7 | 29.8 | 0.055 | 34.0 |
| test / urdu / scan | test_sample200_c1s_llm_gemini_v2_guarded | 103 | 8.3 | 6.6 | 30.1 | 0.055 | 32.0 |
| test / urdu / scan | original_gold | 103 | 19.5 | 16.8 | 64.4 | 0.168 | 5.8 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| test / digits_only | test_sample200_c1s | 50 | 184 | 3.7 | 3.2 | 47.8 | 25.0 | 18.5 | 4.3 |
| test / digits_only | test_sample200_c1s_llm_gemini_v2_raw | 50 | 184 | 3.7 | 3.2 | 47.8 | 25.0 | 18.5 | 4.3 |
| test / digits_only | test_sample200_c1s_llm_gemini_v2_guarded | 50 | 184 | 3.7 | 3.2 | 47.8 | 25.0 | 18.5 | 4.3 |
| test / digits_only | original_gold | 50 | 184 | 3.7 | 3.7 | 16.8 | 13.6 | 1.1 | 2.2 |
| test / latin_only | test_sample200_c1s | 12 | 96 | 8.0 | 7.2 | 14.6 | 4.2 | 10.4 | 0.0 |
| test / latin_only | test_sample200_c1s_llm_gemini_v2_raw | 12 | 96 | 8.0 | 7.2 | 14.6 | 4.2 | 10.4 | 0.0 |
| test / latin_only | test_sample200_c1s_llm_gemini_v2_guarded | 12 | 96 | 8.0 | 7.2 | 14.6 | 4.2 | 10.4 | 0.0 |
| test / latin_only | original_gold | 12 | 96 | 8.0 | 8.0 | 2.1 | 2.1 | 0.0 | 0.0 |
| test / urdu+digits | test_sample200_c1s | 72 | 6575 | 91.3 | 88.4 | 9.0 | 2.6 | 4.8 | 1.6 |
| test / urdu+digits | test_sample200_c1s_llm_gemini_v2_raw | 72 | 6575 | 91.3 | 88.5 | 8.7 | 2.2 | 4.8 | 1.6 |
| test / urdu+digits | test_sample200_c1s_llm_gemini_v2_guarded | 72 | 6575 | 91.3 | 88.4 | 8.6 | 2.3 | 4.7 | 1.5 |
| test / urdu+digits | original_gold | 72 | 6575 | 91.3 | 88.5 | 21.9 | 9.5 | 7.7 | 4.7 |
| test / urdu+latin | test_sample200_c1s | 42 | 4689 | 111.6 | 109.7 | 9.9 | 5.6 | 3.0 | 1.3 |
| test / urdu+latin | test_sample200_c1s_llm_gemini_v2_raw | 42 | 4689 | 111.6 | 109.1 | 9.1 | 3.7 | 3.8 | 1.6 |
| test / urdu+latin | test_sample200_c1s_llm_gemini_v2_guarded | 42 | 4689 | 111.6 | 109.5 | 9.1 | 4.4 | 3.3 | 1.4 |
| test / urdu+latin | original_gold | 42 | 4689 | 111.6 | 109.5 | 16.9 | 9.0 | 4.9 | 3.0 |
| test / urdu_only | test_sample200_c1s | 89 | 6438 | 72.3 | 72.6 | 4.0 | 1.1 | 1.2 | 1.6 |
| test / urdu_only | test_sample200_c1s_llm_gemini_v2_raw | 89 | 6438 | 72.3 | 72.8 | 2.9 | 0.6 | 0.8 | 1.5 |
| test / urdu_only | test_sample200_c1s_llm_gemini_v2_guarded | 89 | 6438 | 72.3 | 72.8 | 2.9 | 0.6 | 0.9 | 1.5 |
| test / urdu_only | original_gold | 89 | 6438 | 72.3 | 71.8 | 13.5 | 7.4 | 3.4 | 2.7 |

### Top character confusions on Urdu lines: test_sample200_c1s

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
| ∅ |   | 207 |
|   | ∅ | 165 |
| ی | ∅ | 26 |
| م | ∅ | 26 |
| ا | ∅ | 21 |
| ر | ∅ | 19 |
| ∅ | ی | 13 |
| و | ∅ | 13 |
| ہ | ∅ | 12 |
| گ | ک | 12 |
| ک | ∅ | 12 |
| پ | ∅ | 12 |
| ب | ∅ | 11 |
| - | ۔ | 11 |
| س | ∅ | 10 |
| ن | ∅ | 9 |
| ل | ∅ | 9 |
| ت | ∅ | 8 |
| د | و | 8 |
| / | ر | 8 |

### Top confusions on digit / Latin characters: test_sample200_c1s

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| a | ∅ | 10 |
| 1 | ∅ | 6 |
| i | ∅ | 5 |
| 2 | 5 | 5 |
| 0 | - | 5 |
| 8 | ∅ | 5 |
| s | ∅ | 4 |
| 2 | - | 4 |
| t | ∅ | 4 |
| l | a | 4 |
| d | ∅ | 4 |
| e | ∅ | 4 |
| 6 | - | 4 |
| 0 | ∅ | 4 |
| 2 | 1 | 4 |
| 6 | 0 | 4 |
| 1 | - | 4 |
| e | a | 4 |
| o | e | 4 |
| 2 | ∅ | 4 |

### Worst 15 lines: test_sample200_c1s

| CER | crop | gold | pred |
|---|---|---|---|
| 1.67 | lines/AJK_0049_p02_L75.png | -11 | ~ § / |
| 1.50 | lines/AJK_0330_p01_L19.png | -1 | = / |
| 1.50 | lines/AJK_0330_p01_L01.png | 22 | لit |
| 1.00 | lines/AJK_0330_p01_L33.png | -8 | _B |
| 1.00 | lines/AJK_0330_p01_L29.png | -6 | I |
| 1.00 | lines/AJK_0330_p01_L27.png | 5۔ | _5 |
| 1.00 | lines/AJK_0330_p01_L23.png | 3۔ | i) |
| 1.00 | lines/AJK_0330_p01_L21.png | 2۔ | 5] |
| 1.00 | lines/AJK_0330_p01_L12.png | 10.01.23 | ol |
| 1.00 | lines/AJK_0134_p01_L30.png | -8 |  |
| 1.00 | lines/AJK_0134_p01_L18.png | -1 | 4 |
| 1.00 | lines/AJK_0049_p02_L67.png | -4 | / |
| 1.00 | lines/AJK_0049_p02_L59.png | -1 | =X |
| 1.00 | lines/AJK_0049_p02_L49.png | 9۔ | .8 |
| 1.00 | lines/AJK_0049_p02_L45.png | 8۔ | _8 |

### Top character confusions on Urdu lines: test_sample200_c1s_llm_gemini_v2_raw

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
| ∅ |   | 180 |
|   | ∅ | 148 |
| ا | ∅ | 25 |
| ی | ∅ | 25 |
| م | ∅ | 20 |
| ر | ∅ | 18 |
| / |   | 18 |
| ∅ | ی | 15 |
| و | ∅ | 13 |
| - | ∅ | 12 |
| ب | ∅ | 11 |
| ہ | ∅ | 10 |
| - | ۔ | 10 |
| ک | ∅ | 10 |
| ∅ | ا | 9 |
| ل | ∅ | 9 |
| / | ∅ | 8 |
| ∅ | ، | 8 |
| a | ∅ | 7 |
| س | ∅ | 7 |

### Top confusions on digit / Latin characters: test_sample200_c1s_llm_gemini_v2_raw

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| a | ∅ | 10 |
| 1 | ∅ | 10 |
| t | ∅ | 7 |
| e | ∅ | 7 |
| j | ∅ | 6 |
| r | ∅ | 6 |
| i | ∅ | 6 |
| 0 | ∅ | 6 |
| 2 | ∅ | 6 |
| 8 | ∅ | 6 |
| s | ∅ | 5 |
| k | ∅ | 5 |
| 0 | - | 5 |
| 7 | 5 | 4 |
| w | ∅ | 4 |
| 6 | - | 4 |
| R | ∅ | 4 |
| A | ∅ | 4 |
| M | ∅ | 4 |
| 7 | ∅ | 4 |

### Worst 15 lines: test_sample200_c1s_llm_gemini_v2_raw

| CER | crop | gold | pred |
|---|---|---|---|
| 1.67 | lines/AJK_0049_p02_L75.png | -11 | ~ § / |
| 1.50 | lines/AJK_0330_p01_L19.png | -1 | = / |
| 1.50 | lines/AJK_0330_p01_L01.png | 22 | لit |
| 1.00 | lines/AJK_0330_p01_L33.png | -8 | _B |
| 1.00 | lines/AJK_0330_p01_L29.png | -6 | I |
| 1.00 | lines/AJK_0330_p01_L27.png | 5۔ | _5 |
| 1.00 | lines/AJK_0330_p01_L23.png | 3۔ | i) |
| 1.00 | lines/AJK_0330_p01_L21.png | 2۔ | 5] |
| 1.00 | lines/AJK_0330_p01_L12.png | 10.01.23 | ol |
| 1.00 | lines/AJK_0134_p01_L30.png | -8 |  |
| 1.00 | lines/AJK_0134_p01_L18.png | -1 | 4 |
| 1.00 | lines/AJK_0049_p02_L67.png | -4 | / |
| 1.00 | lines/AJK_0049_p02_L59.png | -1 | =X |
| 1.00 | lines/AJK_0049_p02_L49.png | 9۔ | .8 |
| 1.00 | lines/AJK_0049_p02_L45.png | 8۔ | _8 |

### Top character confusions on Urdu lines: test_sample200_c1s_llm_gemini_v2_guarded

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
| ∅ |   | 186 |
|   | ∅ | 142 |
| ا | ∅ | 25 |
| ی | ∅ | 25 |
| م | ∅ | 21 |
| ر | ∅ | 18 |
| / |   | 16 |
| ∅ | ی | 15 |
| ب | ∅ | 13 |
| و | ∅ | 13 |
| - | ۔ | 11 |
| ہ | ∅ | 10 |
| ک | ∅ | 10 |
| ل | ∅ | 9 |
| ∅ | ا | 8 |
| a | ∅ | 8 |
| د | ∅ | 8 |
| ∅ | ، | 8 |
| ن | ∅ | 8 |
| / | ∅ | 7 |

### Top confusions on digit / Latin characters: test_sample200_c1s_llm_gemini_v2_guarded

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| a | ∅ | 11 |
| 1 | ∅ | 7 |
| j | ∅ | 6 |
| s | ∅ | 6 |
| t | ∅ | 6 |
| e | ∅ | 6 |
| i | ∅ | 5 |
| k | ∅ | 5 |
| 2 | ∅ | 5 |
| 2 | 5 | 5 |
| 0 | - | 5 |
| 8 | ∅ | 5 |
| r | ∅ | 4 |
| w | ∅ | 4 |
| 6 | - | 4 |
| 0 | ∅ | 4 |
| 2 | 1 | 4 |
| 1 | - | 4 |
| A | ∅ | 4 |
| 7 | 5 | 3 |

### Worst 15 lines: test_sample200_c1s_llm_gemini_v2_guarded

| CER | crop | gold | pred |
|---|---|---|---|
| 1.67 | lines/AJK_0049_p02_L75.png | -11 | ~ § / |
| 1.50 | lines/AJK_0330_p01_L19.png | -1 | = / |
| 1.50 | lines/AJK_0330_p01_L01.png | 22 | لit |
| 1.00 | lines/AJK_0330_p01_L33.png | -8 | _B |
| 1.00 | lines/AJK_0330_p01_L29.png | -6 | I |
| 1.00 | lines/AJK_0330_p01_L27.png | 5۔ | _5 |
| 1.00 | lines/AJK_0330_p01_L23.png | 3۔ | i) |
| 1.00 | lines/AJK_0330_p01_L21.png | 2۔ | 5] |
| 1.00 | lines/AJK_0330_p01_L12.png | 10.01.23 | ol |
| 1.00 | lines/AJK_0134_p01_L30.png | -8 |  |
| 1.00 | lines/AJK_0134_p01_L18.png | -1 | 4 |
| 1.00 | lines/AJK_0049_p02_L67.png | -4 | / |
| 1.00 | lines/AJK_0049_p02_L59.png | -1 | =X |
| 1.00 | lines/AJK_0049_p02_L49.png | 9۔ | .8 |
| 1.00 | lines/AJK_0049_p02_L45.png | 8۔ | _8 |

### Top character confusions on Urdu lines: original_gold

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
| ∅ |   | 334 |
|   | ∅ | 243 |
| م | ∅ | 57 |
| ہ | ∅ | 51 |
| ی | ∅ | 48 |
| ∅ | ا | 48 |
| / | ا | 46 |
| ٹ | ∅ | 43 |
| ∅ | ن | 41 |
| ۔ | - | 40 |
| پ | ی | 40 |
| س | ∅ | 39 |
| ر | ∅ | 38 |
| ک | ∅ | 36 |
| ن | ∅ | 36 |
| ۔ | ∅ | 35 |
| ہ | ب | 29 |
| ڈ | د | 28 |
| ٹ | ث | 27 |
| / |   | 26 |

### Top confusions on digit / Latin characters: original_gold

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 2 | ∅ | 7 |
| 3 | ∅ | 5 |
| 1 | ∅ | 5 |
| I | 1 | 4 |
| 4 | 6 | 3 |
| 2 | - | 3 |
| 6 | 5 | 3 |
| 2 | 3 | 3 |
| 0 | ∅ | 3 |
| C | ∅ | 3 |
| 0 | 2 | 3 |
| 5 | 4 | 2 |
| 5 | - | 2 |
| D | ∅ | 2 |
| 2 | 0 | 2 |
| 5 | 9 | 2 |
| ∅ | - | 2 |
| 3 | % | 1 |
| 9 | 4 | 1 |
| 7 | 5 | 1 |

### Worst 15 lines: original_gold

| CER | crop | gold | pred |
|---|---|---|---|
| 3.41 | lines/AJK_0187_p02_L27.png | نمبر بورڈ/ثانوی امتحانات/4590-4690/2024/مورخہ 08-08-24 | نمبر بورد/ تانوی استان سام 1999-4590 / 2024/ مورد 199-08- 199/ مورد المانوی استان سام 199-08-4590 مردد المانوی استان المانون المانون المانون المانون المانون المانون المانون المانون المانون المانون المانون المانون المانون ا |
| 1.00 | lines/AJK_0330_p01_L27.png | 5۔ | -5 |
| 1.00 | lines/AJK_0330_p01_L25.png | 4۔ | -4 |
| 1.00 | lines/AJK_0330_p01_L23.png | 3۔ | _3 |
| 1.00 | lines/AJK_0330_p01_L21.png | 2۔ | -2 |
| 1.00 | lines/AJK_0049_p02_L49.png | 9۔ | -9 |
| 1.00 | lines/AJK_0049_p02_L45.png | 8۔ | -8 |
| 1.00 | lines/AJK_0049_p02_L43.png | 7۔ | -7 |
| 1.00 | lines/AJK_0049_p02_L36.png | 6۔ | -6 |
| 0.75 | lines/AJK_0330_p01_L12.png | 10.01.23 | 10.0 Liszy |
| 0.67 | lines/AJK_0330_p01_L41.png | 12۔ | -12 |
| 0.67 | lines/AJK_0330_p01_L39.png | 11۔ | _11 |
| 0.67 | lines/AJK_0330_p01_L37.png | 10۔ | -10 |
| 0.63 | lines/AJK_0049_p02_L56.png | نمبر بورڈ/رجسٹریشن/ 1116-33 | تبریورو روحریش ر 33-1116 |
| 0.61 | lines/AJK_0134_p01_L02.png | نمبر بورڈ/انٹرا/ 3604-3626/ 2025 مورخہ 12-05-2025 | غر بودد/ اترا 626-3604 3604 مودۃ 2025 مودۃ |
