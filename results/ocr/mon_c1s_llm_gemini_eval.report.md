# OCR evaluation

Systems: mon_route_c1s, mon_c1s_llm_gemini_raw, mon_c1s_llm_gemini_guarded, original_gold  
Reference: human-verified text (data/annotations/verified_lines.tsv): 4399 usable lines, 64 excluded/illegible  
Lines scored: 257 (crops present in every prediction file, minus 0 with an empty reference)  
Line accounting: 257 lines in every prediction file = 257 scored + 0 empty reference + 0 suspect reference (excluded by heuristic, awaiting human correction)  
CER / WER = total edits (S+D+I) / total reference characters / words over all lines (micro); NED = mean of per-line edit / max(len(ref), len(pred)); can exceed 100% when the OCR inserts text  
Normalisation: full (see eval_ocr.py docstring)

### Review coverage (every line of the split is accounted for)

| split | lines | gold_ok | utrnet_ok | corrected | exclude | illegible | conflict | unreviewed | scored here |
|---|---|---|---|---|---|---|---|---|---|
| val | 1437 | 171 | 75 | 835 | 7 | 6 | 0 | 343 | 257 |

`original_gold` row = the original annotation scored against the verified text (annotation error rate, Evaluation A). Other rows = OCR error rate (Evaluation B).

### Overall

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| all | mon_route_c1s | 257 | 11.0 | 10.2 | 31.0 | 0.205 | 24.5 |
| all | mon_c1s_llm_gemini_raw | 257 | 10.9 | 10.4 | 26.1 | 0.205 | 29.2 |
| all | mon_c1s_llm_gemini_guarded | 257 | 10.4 | 9.7 | 27.2 | 0.201 | 28.4 |
| all | original_gold | 257 | 23.2 | 20.7 | 64.3 | 0.311 | 10.1 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val | mon_route_c1s | 257 | 11.0 | 10.2 | 31.0 | 0.205 | 24.5 |
| val | mon_c1s_llm_gemini_raw | 257 | 10.9 | 10.4 | 26.1 | 0.205 | 29.2 |
| val | mon_c1s_llm_gemini_guarded | 257 | 10.4 | 9.7 | 27.2 | 0.201 | 28.4 |
| val | original_gold | 257 | 23.2 | 20.7 | 64.3 | 0.311 | 10.1 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / photo | mon_route_c1s | 188 | 12.4 | 11.4 | 33.6 | 0.220 | 22.9 |
| val / photo | mon_c1s_llm_gemini_raw | 188 | 12.2 | 11.6 | 28.2 | 0.219 | 27.7 |
| val / photo | mon_c1s_llm_gemini_guarded | 188 | 11.6 | 10.8 | 29.7 | 0.214 | 27.1 |
| val / photo | original_gold | 188 | 24.2 | 21.9 | 63.4 | 0.315 | 8.5 |
| val / scan | mon_route_c1s | 69 | 5.2 | 5.1 | 19.4 | 0.164 | 29.0 |
| val / scan | mon_c1s_llm_gemini_raw | 69 | 5.2 | 5.0 | 16.9 | 0.164 | 33.3 |
| val / scan | mon_c1s_llm_gemini_guarded | 69 | 5.2 | 5.0 | 16.2 | 0.163 | 31.9 |
| val / scan | original_gold | 69 | 18.8 | 15.4 | 68.1 | 0.302 | 14.5 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field | mon_route_c1s | 14 | 6.6 | 5.4 | 24.7 | 0.130 | 14.3 |
| val / hw_field | mon_c1s_llm_gemini_raw | 14 | 6.0 | 5.4 | 20.6 | 0.134 | 21.4 |
| val / hw_field | mon_c1s_llm_gemini_guarded | 14 | 6.1 | 5.4 | 21.8 | 0.127 | 14.3 |
| val / hw_field | original_gold | 14 | 10.0 | 8.0 | 34.7 | 0.143 | 21.4 |
| val / num_latin | mon_route_c1s | 57 | 40.4 | 40.3 | 78.8 | 0.596 | 14.0 |
| val / num_latin | mon_c1s_llm_gemini_raw | 57 | 40.7 | 40.6 | 78.8 | 0.599 | 14.0 |
| val / num_latin | mon_c1s_llm_gemini_guarded | 57 | 40.4 | 40.3 | 78.8 | 0.596 | 14.0 |
| val / num_latin | original_gold | 57 | 29.4 | 28.6 | 72.7 | 0.629 | 24.6 |
| val / urdu | mon_route_c1s | 186 | 10.6 | 9.6 | 30.0 | 0.090 | 28.5 |
| val / urdu | mon_c1s_llm_gemini_raw | 186 | 10.4 | 9.8 | 24.9 | 0.089 | 34.4 |
| val / urdu | mon_c1s_llm_gemini_guarded | 186 | 10.0 | 9.1 | 26.0 | 0.085 | 33.9 |
| val / urdu | original_gold | 186 | 24.0 | 21.4 | 66.4 | 0.227 | 4.8 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / digits_only | mon_route_c1s | 56 | 48.2 | 46.5 | 91.1 | 0.602 | 14.3 |
| val / digits_only | mon_c1s_llm_gemini_raw | 56 | 49.0 | 47.3 | 92.9 | 0.607 | 14.3 |
| val / digits_only | mon_c1s_llm_gemini_guarded | 56 | 48.2 | 46.5 | 91.1 | 0.602 | 14.3 |
| val / digits_only | original_gold | 56 | 38.8 | 37.1 | 82.1 | 0.639 | 25.0 |
| val / latin_only | mon_route_c1s | 3 | 21.0 | 23.1 | 16.7 | 0.347 | 33.3 |
| val / latin_only | mon_c1s_llm_gemini_raw | 3 | 21.0 | 23.1 | 16.7 | 0.347 | 33.3 |
| val / latin_only | mon_c1s_llm_gemini_guarded | 3 | 21.0 | 23.1 | 16.7 | 0.347 | 33.3 |
| val / latin_only | original_gold | 3 | 1.0 | 0.0 | 16.7 | 0.016 | 66.7 |
| val / urdu+digits | mon_route_c1s | 83 | 8.6 | 7.2 | 26.8 | 0.084 | 24.1 |
| val / urdu+digits | mon_c1s_llm_gemini_raw | 83 | 8.3 | 7.1 | 23.8 | 0.083 | 30.1 |
| val / urdu+digits | mon_c1s_llm_gemini_guarded | 83 | 8.4 | 7.1 | 25.1 | 0.082 | 27.7 |
| val / urdu+digits | original_gold | 83 | 19.0 | 16.1 | 61.1 | 0.216 | 2.4 |
| val / urdu+latin | mon_route_c1s | 24 | 12.0 | 11.9 | 28.6 | 0.109 | 0.0 |
| val / urdu+latin | mon_c1s_llm_gemini_raw | 24 | 15.0 | 15.4 | 26.2 | 0.131 | 4.2 |
| val / urdu+latin | mon_c1s_llm_gemini_guarded | 24 | 11.9 | 12.1 | 23.6 | 0.109 | 4.2 |
| val / urdu+latin | original_gold | 24 | 27.3 | 25.3 | 62.6 | 0.247 | 0.0 |
| val / urdu_only | mon_route_c1s | 91 | 11.6 | 10.6 | 34.2 | 0.090 | 37.4 |
| val / urdu_only | mon_c1s_llm_gemini_raw | 91 | 9.7 | 9.1 | 24.6 | 0.083 | 44.0 |
| val / urdu_only | mon_c1s_llm_gemini_guarded | 91 | 10.1 | 9.2 | 27.7 | 0.081 | 44.0 |
| val / urdu_only | original_gold | 91 | 26.1 | 23.7 | 69.4 | 0.223 | 8.8 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / 12.5-25 | mon_route_c1s | 71 | 9.9 | 8.8 | 31.4 | 0.093 | 11.3 |
| val / 12.5-25 | mon_c1s_llm_gemini_raw | 71 | 9.0 | 8.1 | 24.1 | 0.080 | 18.3 |
| val / 12.5-25 | mon_c1s_llm_gemini_guarded | 71 | 8.9 | 7.9 | 26.0 | 0.083 | 15.5 |
| val / 12.5-25 | original_gold | 71 | 24.8 | 22.4 | 67.3 | 0.239 | 1.4 |
| val / <=12.5 | mon_route_c1s | 175 | 14.8 | 14.0 | 36.5 | 0.259 | 30.3 |
| val / <=12.5 | mon_c1s_llm_gemini_raw | 175 | 15.4 | 15.0 | 34.6 | 0.264 | 34.3 |
| val / <=12.5 | mon_c1s_llm_gemini_guarded | 175 | 14.5 | 13.9 | 34.2 | 0.258 | 34.3 |
| val / <=12.5 | original_gold | 175 | 25.4 | 22.8 | 72.2 | 0.354 | 13.7 |
| val / >25 | mon_route_c1s | 11 | 5.3 | 4.9 | 15.9 | 0.057 | 18.2 |
| val / >25 | mon_c1s_llm_gemini_raw | 11 | 5.9 | 6.2 | 12.4 | 0.064 | 18.2 |
| val / >25 | mon_c1s_llm_gemini_guarded | 11 | 5.2 | 5.2 | 13.9 | 0.056 | 18.2 |
| val / >25 | original_gold | 11 | 10.3 | 7.3 | 34.2 | 0.092 | 9.1 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / 12.5-25 | mon_route_c1s | 7 | 4.9 | 3.3 | 22.4 | 0.061 | 0.0 |
| val / hw_field / 12.5-25 | mon_c1s_llm_gemini_raw | 7 | 4.1 | 3.2 | 17.1 | 0.053 | 14.3 |
| val / hw_field / 12.5-25 | mon_c1s_llm_gemini_guarded | 7 | 4.4 | 3.3 | 19.1 | 0.056 | 0.0 |
| val / hw_field / 12.5-25 | original_gold | 7 | 7.6 | 5.3 | 30.9 | 0.101 | 0.0 |
| val / hw_field / <=12.5 | mon_route_c1s | 7 | 18.0 | 18.0 | 44.4 | 0.198 | 28.6 |
| val / hw_field / <=12.5 | mon_c1s_llm_gemini_raw | 7 | 18.9 | 19.0 | 50.0 | 0.214 | 28.6 |
| val / hw_field / <=12.5 | mon_c1s_llm_gemini_guarded | 7 | 18.0 | 18.0 | 44.4 | 0.198 | 28.6 |
| val / hw_field / <=12.5 | original_gold | 7 | 26.1 | 25.0 | 66.7 | 0.184 | 42.9 |
| val / num_latin / 12.5-25 | mon_route_c1s | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | mon_c1s_llm_gemini_raw | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | mon_c1s_llm_gemini_guarded | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / <=12.5 | mon_route_c1s | 55 | 53.0 | 51.4 | 92.7 | 0.617 | 12.7 |
| val / num_latin / <=12.5 | mon_c1s_llm_gemini_raw | 55 | 53.4 | 51.8 | 92.7 | 0.620 | 12.7 |
| val / num_latin / <=12.5 | mon_c1s_llm_gemini_guarded | 55 | 53.0 | 51.4 | 92.7 | 0.617 | 12.7 |
| val / num_latin / <=12.5 | original_gold | 55 | 38.9 | 36.8 | 87.3 | 0.651 | 21.8 |
| val / num_latin / >25 | mon_route_c1s | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | mon_c1s_llm_gemini_raw | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | mon_c1s_llm_gemini_guarded | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / urdu / 12.5-25 | mon_route_c1s | 63 | 10.5 | 9.4 | 32.7 | 0.097 | 12.7 |
| val / urdu / 12.5-25 | mon_c1s_llm_gemini_raw | 63 | 9.6 | 8.7 | 25.0 | 0.083 | 19.0 |
| val / urdu / 12.5-25 | mon_c1s_llm_gemini_guarded | 63 | 9.5 | 8.5 | 27.0 | 0.086 | 17.5 |
| val / urdu / 12.5-25 | original_gold | 63 | 27.1 | 24.6 | 72.9 | 0.258 | 0.0 |
| val / urdu / <=12.5 | mon_route_c1s | 113 | 12.6 | 11.5 | 32.3 | 0.089 | 38.9 |
| val / urdu / <=12.5 | mon_c1s_llm_gemini_raw | 113 | 13.2 | 12.5 | 30.1 | 0.094 | 45.1 |
| val / urdu / <=12.5 | mon_c1s_llm_gemini_guarded | 113 | 12.3 | 11.3 | 29.8 | 0.086 | 45.1 |
| val / urdu / <=12.5 | original_gold | 113 | 24.7 | 21.9 | 71.2 | 0.220 | 8.0 |
| val / urdu / >25 | mon_route_c1s | 10 | 5.4 | 5.1 | 16.3 | 0.063 | 10.0 |
| val / urdu / >25 | mon_c1s_llm_gemini_raw | 10 | 6.0 | 6.4 | 12.7 | 0.070 | 10.0 |
| val / urdu / >25 | mon_c1s_llm_gemini_guarded | 10 | 5.4 | 5.3 | 14.2 | 0.062 | 10.0 |
| val / urdu / >25 | original_gold | 10 | 10.6 | 7.6 | 35.0 | 0.102 | 0.0 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / photo | mon_route_c1s | 10 | 6.0 | 5.0 | 21.9 | 0.153 | 10.0 |
| val / hw_field / photo | mon_c1s_llm_gemini_raw | 10 | 5.3 | 5.0 | 17.1 | 0.159 | 20.0 |
| val / hw_field / photo | mon_c1s_llm_gemini_guarded | 10 | 5.4 | 5.0 | 18.5 | 0.150 | 10.0 |
| val / hw_field / photo | original_gold | 10 | 8.3 | 6.3 | 30.1 | 0.125 | 20.0 |
| val / hw_field / scan | mon_route_c1s | 4 | 9.6 | 7.1 | 41.7 | 0.070 | 25.0 |
| val / hw_field / scan | mon_c1s_llm_gemini_raw | 4 | 9.6 | 7.1 | 41.7 | 0.070 | 25.0 |
| val / hw_field / scan | mon_c1s_llm_gemini_guarded | 4 | 9.6 | 7.1 | 41.7 | 0.070 | 25.0 |
| val / hw_field / scan | original_gold | 4 | 18.5 | 15.9 | 62.5 | 0.187 | 25.0 |
| val / num_latin / photo | mon_route_c1s | 39 | 44.1 | 44.5 | 77.1 | 0.640 | 12.8 |
| val / num_latin / photo | mon_c1s_llm_gemini_raw | 39 | 44.5 | 44.9 | 77.1 | 0.643 | 12.8 |
| val / num_latin / photo | mon_c1s_llm_gemini_guarded | 39 | 44.1 | 44.5 | 77.1 | 0.640 | 12.8 |
| val / num_latin / photo | original_gold | 39 | 27.1 | 26.4 | 70.8 | 0.625 | 23.1 |
| val / num_latin / scan | mon_route_c1s | 18 | 30.8 | 29.7 | 83.3 | 0.502 | 16.7 |
| val / num_latin / scan | mon_c1s_llm_gemini_raw | 18 | 30.8 | 29.7 | 83.3 | 0.502 | 16.7 |
| val / num_latin / scan | mon_c1s_llm_gemini_guarded | 18 | 30.8 | 29.7 | 83.3 | 0.502 | 16.7 |
| val / num_latin / scan | original_gold | 18 | 35.2 | 34.1 | 77.8 | 0.636 | 27.8 |
| val / urdu / photo | mon_route_c1s | 139 | 12.1 | 11.0 | 33.4 | 0.106 | 26.6 |
| val / urdu / photo | mon_c1s_llm_gemini_raw | 139 | 11.9 | 11.2 | 27.8 | 0.105 | 32.4 |
| val / urdu / photo | mon_c1s_llm_gemini_guarded | 139 | 11.3 | 10.3 | 29.3 | 0.100 | 32.4 |
| val / urdu / photo | original_gold | 139 | 25.3 | 22.9 | 66.1 | 0.241 | 3.6 |
| val / urdu / scan | mon_route_c1s | 47 | 3.9 | 3.8 | 15.1 | 0.042 | 34.0 |
| val / urdu / scan | mon_c1s_llm_gemini_raw | 47 | 3.9 | 3.7 | 12.3 | 0.043 | 40.4 |
| val / urdu / scan | mon_c1s_llm_gemini_guarded | 47 | 3.8 | 3.7 | 11.6 | 0.041 | 38.3 |
| val / urdu / scan | original_gold | 47 | 18.2 | 14.5 | 68.0 | 0.184 | 8.5 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| val / digits_only | mon_route_c1s | 56 | 245 | 4.4 | 3.9 | 48.2 | 27.8 | 15.9 | 4.5 |
| val / digits_only | mon_c1s_llm_gemini_raw | 56 | 245 | 4.4 | 3.8 | 49.0 | 26.5 | 18.0 | 4.5 |
| val / digits_only | mon_c1s_llm_gemini_guarded | 56 | 245 | 4.4 | 3.9 | 48.2 | 27.8 | 15.9 | 4.5 |
| val / digits_only | original_gold | 56 | 245 | 4.4 | 4.6 | 38.8 | 26.5 | 3.3 | 9.0 |
| val / latin_only | mon_route_c1s | 3 | 100 | 33.3 | 26.3 | 21.0 | 0.0 | 21.0 | 0.0 |
| val / latin_only | mon_c1s_llm_gemini_raw | 3 | 100 | 33.3 | 26.3 | 21.0 | 0.0 | 21.0 | 0.0 |
| val / latin_only | mon_c1s_llm_gemini_guarded | 3 | 100 | 33.3 | 26.3 | 21.0 | 0.0 | 21.0 | 0.0 |
| val / latin_only | original_gold | 3 | 100 | 33.3 | 33.7 | 1.0 | 0.0 | 0.0 | 1.0 |
| val / urdu+digits | mon_route_c1s | 83 | 6081 | 73.3 | 70.4 | 8.6 | 2.4 | 5.1 | 1.1 |
| val / urdu+digits | mon_c1s_llm_gemini_raw | 83 | 6081 | 73.3 | 70.5 | 8.3 | 2.4 | 4.8 | 1.1 |
| val / urdu+digits | mon_c1s_llm_gemini_guarded | 83 | 6081 | 73.3 | 70.4 | 8.4 | 2.4 | 4.9 | 1.0 |
| val / urdu+digits | original_gold | 83 | 6081 | 73.3 | 70.3 | 19.0 | 8.2 | 7.4 | 3.4 |
| val / urdu+latin | mon_route_c1s | 24 | 2621 | 109.2 | 102.7 | 12.0 | 4.8 | 6.6 | 0.6 |
| val / urdu+latin | mon_c1s_llm_gemini_raw | 24 | 2621 | 109.2 | 106.0 | 15.0 | 6.1 | 6.0 | 3.0 |
| val / urdu+latin | mon_c1s_llm_gemini_guarded | 24 | 2621 | 109.2 | 104.3 | 11.9 | 4.5 | 6.0 | 1.5 |
| val / urdu+latin | original_gold | 24 | 2621 | 109.2 | 106.5 | 27.3 | 13.9 | 7.9 | 5.5 |
| val / urdu_only | mon_route_c1s | 91 | 4463 | 49.0 | 47.0 | 11.6 | 5.4 | 5.2 | 0.9 |
| val / urdu_only | mon_c1s_llm_gemini_raw | 91 | 4463 | 49.0 | 47.9 | 9.7 | 3.7 | 4.1 | 1.8 |
| val / urdu_only | mon_c1s_llm_gemini_guarded | 91 | 4463 | 49.0 | 47.5 | 10.1 | 4.7 | 4.3 | 1.1 |
| val / urdu_only | original_gold | 91 | 4463 | 49.0 | 46.4 | 26.1 | 15.8 | 7.8 | 2.4 |

### Top character confusions on Urdu lines: mon_route_c1s

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 159 |
| ∅ |   | 88 |
| ی | ∅ | 50 |
| م | ∅ | 40 |
| ر | ∅ | 39 |
| ا | ∅ | 28 |
| و | ∅ | 25 |
| ہ | ∅ | 24 |
| ب | ∅ | 20 |
| ج | ∅ | 19 |
| ک | ∅ | 18 |
| ن | ∅ | 14 |
| / | ∅ | 14 |
| ل | ∅ | 13 |
| ت | ∅ | 13 |
| س | ∅ | 11 |
| د | ∅ | 11 |
| ۔ | ∅ | 10 |
| ف | ل | 9 |
| پ | ∅ | 9 |

### Top confusions on digit / Latin characters: mon_route_c1s

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 1 | ∅ | 8 |
| 0 | ∅ | 7 |
| w | ∅ | 7 |
| n | ∅ | 6 |
| i | ∅ | 6 |
| a | ∅ | 6 |
| o | ∅ | 5 |
| 2 | 0 | 5 |
| 4 | ∅ | 5 |
| t | ∅ | 4 |
| s | ∅ | 4 |
| 5 | ∅ | 4 |
| 9 | ∅ | 4 |
| 3 | ∅ | 4 |
| l | ∅ | 4 |
| e | ∅ | 4 |
| c | ∅ | 3 |
| j | ∅ | 3 |
| 0 | 2 | 3 |
| 0 | - | 3 |

### Worst 15 lines: mon_route_c1s

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/AJK_0102_p01_L41.png | 7۔ | =r J |
| 1.33 | lines/AJK_0102_p01_L55.png | 14۔ | BRT} |
| 1.00 | lines/AJK_0478_p01_L39.png | 12۔ | L192 |
| 1.00 | lines/AJK_0478_p01_L32.png | 9۔ | _9 |
| 1.00 | lines/AJK_0478_p01_L26.png | 6۔ | “A |
| 1.00 | lines/AJK_0478_p01_L20.png | 3۔ | 2 |
| 1.00 | lines/AJK_0478_p01_L18.png | 2۔ | oa |
| 1.00 | lines/AJK_0144_p01_L34.png | 9- |  |
| 1.00 | lines/AJK_0144_p01_L32.png | 8- | _8 |
| 1.00 | lines/AJK_0144_p01_L28.png | 6- | A |
| 1.00 | lines/AJK_0144_p01_L20.png | 2- | _2 |
| 1.00 | lines/AJK_0121_p01_L07.png | 01-08-25 | be? |
| 1.00 | lines/AJK_0102_p01_L45.png | 9۔ | 0 |
| 1.00 | lines/AJK_0102_p01_L42.png | 6۔ | 5 |
| 1.00 | lines/AJK_0102_p01_L38.png | 5۔ |  |

### Top character confusions on Urdu lines: mon_c1s_llm_gemini_raw

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 131 |
| ∅ |   | 100 |
| ی | ∅ | 48 |
| ر | ∅ | 37 |
| ا | ∅ | 32 |
| م | ∅ | 29 |
| و | ∅ | 28 |
| ہ | ∅ | 18 |
| ک | ∅ | 17 |
| ل | ∅ | 15 |
| ب | ∅ | 15 |
| ت | ∅ | 14 |
| ∅ | ا | 14 |
| / | ∅ | 14 |
| ن | ∅ | 14 |
| س | ∅ | 12 |
| د | ∅ | 11 |
| ∅ | ی | 11 |
| / |   | 10 |
| ∅ | و | 9 |

### Top confusions on digit / Latin characters: mon_c1s_llm_gemini_raw

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 1 | ∅ | 9 |
| i | ∅ | 8 |
| 0 | ∅ | 7 |
| w | ∅ | 7 |
| n | ∅ | 6 |
| 9 | ∅ | 6 |
| e | ∅ | 6 |
| a | ∅ | 5 |
| 0 | - | 5 |
| 4 | ∅ | 5 |
| o | ∅ | 4 |
| t | ∅ | 4 |
| 5 | ∅ | 4 |
| j | ∅ | 3 |
| r | ∅ | 3 |
| s | ∅ | 3 |
| 2 | 0 | 3 |
| 1 | 0 | 3 |
| 2 | ∅ | 3 |
| 2 |   | 3 |

### Worst 15 lines: mon_c1s_llm_gemini_raw

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/AJK_0102_p01_L41.png | 7۔ | =r J |
| 1.33 | lines/AJK_0102_p01_L55.png | 14۔ | BRT} |
| 1.00 | lines/AJK_0478_p01_L39.png | 12۔ | L192 |
| 1.00 | lines/AJK_0478_p01_L32.png | 9۔ | _9 |
| 1.00 | lines/AJK_0478_p01_L26.png | 6۔ | “A |
| 1.00 | lines/AJK_0478_p01_L20.png | 3۔ | 2 |
| 1.00 | lines/AJK_0478_p01_L18.png | 2۔ | oa |
| 1.00 | lines/AJK_0144_p01_L34.png | 9- |  |
| 1.00 | lines/AJK_0144_p01_L32.png | 8- | _8 |
| 1.00 | lines/AJK_0144_p01_L28.png | 6- | A |
| 1.00 | lines/AJK_0144_p01_L20.png | 2- | _2 |
| 1.00 | lines/AJK_0144_p01_L10.png | 21/04/25 | دستخط |
| 1.00 | lines/AJK_0121_p01_L07.png | 01-08-25 | be? |
| 1.00 | lines/AJK_0102_p01_L45.png | 9۔ | 0 |
| 1.00 | lines/AJK_0102_p01_L42.png | 6۔ | 5 |

### Top character confusions on Urdu lines: mon_c1s_llm_gemini_guarded

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 138 |
| ∅ |   | 91 |
| ی | ∅ | 49 |
| م | ∅ | 36 |
| ر | ∅ | 35 |
| ا | ∅ | 27 |
| و | ∅ | 23 |
| ہ | ∅ | 21 |
| ک | ∅ | 17 |
| ب | ∅ | 15 |
| ج | ∅ | 15 |
| ن | ∅ | 15 |
| / | ∅ | 15 |
| ل | ∅ | 13 |
| ت | ∅ | 13 |
| س | ∅ | 11 |
| د | ∅ | 10 |
| ∅ | ا | 9 |
| - | ۔ | 9 |
| ف | ل | 8 |

### Top confusions on digit / Latin characters: mon_c1s_llm_gemini_guarded

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 1 | ∅ | 8 |
| 0 | ∅ | 8 |
| w | ∅ | 7 |
| n | ∅ | 6 |
| i | ∅ | 6 |
| a | ∅ | 6 |
| 9 | ∅ | 6 |
| o | ∅ | 5 |
| 2 | 0 | 5 |
| 4 | ∅ | 5 |
| t | ∅ | 4 |
| 5 | ∅ | 4 |
| 3 | ∅ | 4 |
| e | ∅ | 4 |
| j | ∅ | 3 |
| s | ∅ | 3 |
| 0 | 2 | 3 |
| 0 | - | 3 |
| 8 | ∅ | 3 |
| 6 | ∅ | 3 |

### Worst 15 lines: mon_c1s_llm_gemini_guarded

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/AJK_0102_p01_L41.png | 7۔ | =r J |
| 1.33 | lines/AJK_0102_p01_L55.png | 14۔ | BRT} |
| 1.00 | lines/AJK_0478_p01_L39.png | 12۔ | L192 |
| 1.00 | lines/AJK_0478_p01_L32.png | 9۔ | _9 |
| 1.00 | lines/AJK_0478_p01_L26.png | 6۔ | “A |
| 1.00 | lines/AJK_0478_p01_L20.png | 3۔ | 2 |
| 1.00 | lines/AJK_0478_p01_L18.png | 2۔ | oa |
| 1.00 | lines/AJK_0144_p01_L34.png | 9- |  |
| 1.00 | lines/AJK_0144_p01_L32.png | 8- | _8 |
| 1.00 | lines/AJK_0144_p01_L28.png | 6- | A |
| 1.00 | lines/AJK_0144_p01_L20.png | 2- | _2 |
| 1.00 | lines/AJK_0121_p01_L07.png | 01-08-25 | be? |
| 1.00 | lines/AJK_0102_p01_L45.png | 9۔ | 0 |
| 1.00 | lines/AJK_0102_p01_L42.png | 6۔ | 5 |
| 1.00 | lines/AJK_0102_p01_L38.png | 5۔ |  |

### Top character confusions on Urdu lines: original_gold

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 289 |
| ∅ |   | 202 |
| ی | ∅ | 58 |
| ن | ∅ | 51 |
|   | ا | 46 |
| ∅ | ا | 44 |
| م | ∅ | 43 |
| ر | ∅ | 43 |
| / |   | 40 |
| ۔ | ∅ | 38 |
| ا | ∅ | 38 |
| ڈ | د | 33 |
| ک | ∅ | 33 |
| ہ | ∅ | 33 |
| ٹ | ∅ | 31 |
| پ | ی | 30 |
| و | ∅ | 29 |
| ر |   | 25 |
| / | ∅ | 25 |
| ∅ | ک | 24 |

### Top confusions on digit / Latin characters: original_gold

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| ∅ | - | 7 |
| 1 | - | 6 |
| 2 | - | 6 |
| 1 | ∅ | 6 |
| ∅ |   | 5 |
| 2 | ∅ | 5 |
| 4 | ∅ | 4 |
| ∅ | . | 3 |
| 0 | ر | 3 |
| 6 | - | 3 |
| 8 | - | 3 |
| P | ∅ | 3 |
| 0 | ن | 3 |
| 0 | و | 3 |
| 3 | ا | 3 |
| 1 |   | 3 |
| 1 | 0 | 3 |
| w | ∅ | 3 |
| 1 | _ | 3 |
| 0 | 1 | 3 |

### Worst 15 lines: original_gold

| CER | crop | gold | pred |
|---|---|---|---|
| 1.56 | lines/AJK_0116_p02_L26.png | (محمد مسعود چوہدری) 13-8-25 | الا . کا الا الم الا الم الم الم الم الم الم ال |
| 1.03 | lines/AJK_0116_p02_L03.png | 11 تبدیلی مرکز فیس-/3000 روپے، تبدیلی گروپ فیس-/3000 روپے اور تبدیلی مضمون-/1500 روپے فی مضمون مقرر ہے۔ تبدیلی گروپ/ مضامین کا پروسیس Online ہوگا اور داخلہ فیس جمع | عبونا ن ارتید پر میرون سرہ میرون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کارون کا |
| 1.00 | lines/AJK_0478_p01_L32.png | 9۔ | _9 |
| 1.00 | lines/AJK_0478_p01_L30.png | 8۔ | _8 |
| 1.00 | lines/AJK_0478_p01_L28.png | 7۔ | -7 |
| 1.00 | lines/AJK_0478_p01_L26.png | 6۔ | _6 |
| 1.00 | lines/AJK_0478_p01_L24.png | 5۔ | _5 |
| 1.00 | lines/AJK_0478_p01_L22.png | 4۔ | _4 |
| 1.00 | lines/AJK_0478_p01_L20.png | 3۔ | _3 |
| 1.00 | lines/AJK_0478_p01_L18.png | 2۔ | -2 |
| 1.00 | lines/AJK_0478_p01_L16.png | 1۔ | _1 |
| 1.00 | lines/AJK_0144_p01_L34.png | 9- | ~9 |
| 1.00 | lines/AJK_0144_p01_L32.png | 8- | -8 |
| 1.00 | lines/AJK_0144_p01_L30.png | 7- | _7 |
| 1.00 | lines/AJK_0144_p01_L28.png | 6- | -6 |
