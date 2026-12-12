# OCR evaluation

Systems: mon_route_c0, mon_route_c1, mon_route_c2, mon_route_c3, mon_route_c4, utrnet_large_w800_val_det, hybrid_final_val, original_gold  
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
| all | mon_route_c0 | 257 | 11.4 | 10.6 | 31.9 | 0.150 | 26.8 |
| all | mon_route_c1 | 257 | 11.2 | 10.4 | 32.1 | 0.206 | 22.6 |
| all | mon_route_c2 | 257 | 11.2 | 10.4 | 32.1 | 0.206 | 22.6 |
| all | mon_route_c3 | 257 | 11.4 | 10.6 | 32.2 | 0.209 | 22.6 |
| all | mon_route_c4 | 257 | 11.2 | 10.4 | 32.1 | 0.206 | 22.6 |
| all | utrnet_large_w800_val_det | 257 | 18.4 | 14.6 | 61.2 | 0.236 | 15.2 |
| all | hybrid_final_val | 257 | 17.4 | 13.6 | 61.1 | 0.259 | 11.7 |
| all | original_gold | 257 | 23.2 | 20.7 | 64.3 | 0.311 | 10.1 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val | mon_route_c0 | 257 | 11.4 | 10.6 | 31.9 | 0.150 | 26.8 |
| val | mon_route_c1 | 257 | 11.2 | 10.4 | 32.1 | 0.206 | 22.6 |
| val | mon_route_c2 | 257 | 11.2 | 10.4 | 32.1 | 0.206 | 22.6 |
| val | mon_route_c3 | 257 | 11.4 | 10.6 | 32.2 | 0.209 | 22.6 |
| val | mon_route_c4 | 257 | 11.2 | 10.4 | 32.1 | 0.206 | 22.6 |
| val | utrnet_large_w800_val_det | 257 | 18.4 | 14.6 | 61.2 | 0.236 | 15.2 |
| val | hybrid_final_val | 257 | 17.4 | 13.6 | 61.1 | 0.259 | 11.7 |
| val | original_gold | 257 | 23.2 | 20.7 | 64.3 | 0.311 | 10.1 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / photo | mon_route_c0 | 188 | 12.9 | 11.9 | 35.0 | 0.159 | 24.5 |
| val / photo | mon_route_c1 | 188 | 12.7 | 11.7 | 35.4 | 0.223 | 18.1 |
| val / photo | mon_route_c2 | 188 | 12.7 | 11.7 | 35.4 | 0.223 | 18.1 |
| val / photo | mon_route_c3 | 188 | 12.7 | 11.7 | 35.4 | 0.223 | 18.1 |
| val / photo | mon_route_c4 | 188 | 12.7 | 11.7 | 35.4 | 0.223 | 18.1 |
| val / photo | utrnet_large_w800_val_det | 188 | 19.1 | 15.3 | 62.8 | 0.247 | 12.8 |
| val / photo | hybrid_final_val | 188 | 18.2 | 14.4 | 62.4 | 0.265 | 10.6 |
| val / photo | original_gold | 188 | 24.2 | 21.9 | 63.4 | 0.315 | 8.5 |
| val / scan | mon_route_c0 | 69 | 4.7 | 4.5 | 18.0 | 0.125 | 33.3 |
| val / scan | mon_route_c1 | 69 | 4.9 | 4.7 | 17.8 | 0.161 | 34.8 |
| val / scan | mon_route_c2 | 69 | 4.9 | 4.7 | 17.8 | 0.161 | 34.8 |
| val / scan | mon_route_c3 | 69 | 5.6 | 5.4 | 18.2 | 0.172 | 34.8 |
| val / scan | mon_route_c4 | 69 | 4.9 | 4.7 | 17.8 | 0.161 | 34.8 |
| val / scan | utrnet_large_w800_val_det | 69 | 15.2 | 11.7 | 54.2 | 0.205 | 21.7 |
| val / scan | hybrid_final_val | 69 | 13.9 | 10.0 | 55.4 | 0.243 | 14.5 |
| val / scan | original_gold | 69 | 18.8 | 15.4 | 68.1 | 0.302 | 14.5 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field | mon_route_c0 | 14 | 7.0 | 5.9 | 25.3 | 0.161 | 7.1 |
| val / hw_field | mon_route_c1 | 14 | 6.6 | 5.4 | 24.7 | 0.130 | 14.3 |
| val / hw_field | mon_route_c2 | 14 | 6.6 | 5.4 | 24.7 | 0.130 | 14.3 |
| val / hw_field | mon_route_c3 | 14 | 8.4 | 7.4 | 25.9 | 0.179 | 14.3 |
| val / hw_field | mon_route_c4 | 14 | 6.6 | 5.4 | 24.7 | 0.130 | 14.3 |
| val / hw_field | utrnet_large_w800_val_det | 14 | 17.4 | 12.8 | 60.6 | 0.293 | 7.1 |
| val / hw_field | hybrid_final_val | 14 | 16.6 | 11.8 | 60.0 | 0.237 | 14.3 |
| val / hw_field | original_gold | 14 | 10.0 | 8.0 | 34.7 | 0.143 | 21.4 |
| val / num_latin | mon_route_c0 | 57 | 44.6 | 43.4 | 69.7 | 0.334 | 35.1 |
| val / num_latin | mon_route_c1 | 57 | 40.4 | 40.3 | 78.8 | 0.596 | 14.0 |
| val / num_latin | mon_route_c2 | 57 | 40.4 | 40.3 | 78.8 | 0.596 | 14.0 |
| val / num_latin | mon_route_c3 | 57 | 40.4 | 40.3 | 78.8 | 0.596 | 14.0 |
| val / num_latin | mon_route_c4 | 57 | 40.4 | 40.3 | 78.8 | 0.596 | 14.0 |
| val / num_latin | utrnet_large_w800_val_det | 57 | 72.5 | 71.1 | 87.9 | 0.469 | 31.6 |
| val / num_latin | hybrid_final_val | 57 | 43.7 | 42.8 | 86.4 | 0.609 | 14.0 |
| val / num_latin | original_gold | 57 | 29.4 | 28.6 | 72.7 | 0.629 | 24.6 |
| val / urdu | mon_route_c0 | 186 | 10.8 | 9.9 | 31.2 | 0.092 | 25.8 |
| val / urdu | mon_route_c1 | 186 | 10.8 | 9.9 | 31.2 | 0.092 | 25.8 |
| val / urdu | mon_route_c2 | 186 | 10.8 | 9.9 | 31.2 | 0.092 | 25.8 |
| val / urdu | mon_route_c3 | 186 | 10.8 | 9.9 | 31.2 | 0.092 | 25.8 |
| val / urdu | mon_route_c4 | 186 | 10.8 | 9.9 | 31.2 | 0.092 | 25.8 |
| val / urdu | utrnet_large_w800_val_det | 186 | 17.0 | 13.0 | 60.5 | 0.160 | 10.8 |
| val / urdu | hybrid_final_val | 186 | 16.8 | 12.8 | 60.4 | 0.153 | 10.8 |
| val / urdu | original_gold | 186 | 24.0 | 21.4 | 66.4 | 0.227 | 4.8 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / digits_only | mon_route_c0 | 56 | 29.8 | 29.8 | 64.3 | 0.315 | 35.7 |
| val / digits_only | mon_route_c1 | 56 | 48.2 | 46.5 | 91.1 | 0.602 | 14.3 |
| val / digits_only | mon_route_c2 | 56 | 48.2 | 46.5 | 91.1 | 0.602 | 14.3 |
| val / digits_only | mon_route_c3 | 56 | 48.2 | 46.5 | 91.1 | 0.602 | 14.3 |
| val / digits_only | mon_route_c4 | 56 | 48.2 | 46.5 | 91.1 | 0.602 | 14.3 |
| val / digits_only | utrnet_large_w800_val_det | 56 | 65.3 | 62.9 | 83.9 | 0.457 | 32.1 |
| val / digits_only | hybrid_final_val | 56 | 53.9 | 51.0 | 101.8 | 0.618 | 14.3 |
| val / digits_only | original_gold | 56 | 38.8 | 37.1 | 82.1 | 0.639 | 25.0 |
| val / latin_only | mon_route_c0 | 3 | 84.0 | 83.5 | 100.0 | 0.871 | 0.0 |
| val / latin_only | mon_route_c1 | 3 | 21.0 | 23.1 | 16.7 | 0.347 | 33.3 |
| val / latin_only | mon_route_c2 | 3 | 21.0 | 23.1 | 16.7 | 0.347 | 33.3 |
| val / latin_only | mon_route_c3 | 3 | 21.0 | 23.1 | 16.7 | 0.347 | 33.3 |
| val / latin_only | mon_route_c4 | 3 | 21.0 | 23.1 | 16.7 | 0.347 | 33.3 |
| val / latin_only | utrnet_large_w800_val_det | 3 | 94.0 | 97.8 | 116.7 | 0.956 | 0.0 |
| val / latin_only | hybrid_final_val | 3 | 21.0 | 23.1 | 16.7 | 0.347 | 33.3 |
| val / latin_only | original_gold | 3 | 1.0 | 0.0 | 16.7 | 0.016 | 66.7 |
| val / urdu+digits | mon_route_c0 | 83 | 9.0 | 7.7 | 29.0 | 0.089 | 18.1 |
| val / urdu+digits | mon_route_c1 | 83 | 9.0 | 7.7 | 29.0 | 0.089 | 18.1 |
| val / urdu+digits | mon_route_c2 | 83 | 9.0 | 7.7 | 29.0 | 0.089 | 18.1 |
| val / urdu+digits | mon_route_c3 | 83 | 9.2 | 8.0 | 29.1 | 0.097 | 18.1 |
| val / urdu+digits | mon_route_c4 | 83 | 9.0 | 7.7 | 29.0 | 0.089 | 18.1 |
| val / urdu+digits | utrnet_large_w800_val_det | 83 | 16.1 | 11.8 | 59.8 | 0.188 | 2.4 |
| val / urdu+digits | hybrid_final_val | 83 | 15.6 | 11.2 | 59.7 | 0.173 | 2.4 |
| val / urdu+digits | original_gold | 83 | 19.0 | 16.1 | 61.1 | 0.216 | 2.4 |
| val / urdu+latin | mon_route_c0 | 24 | 12.1 | 12.0 | 29.2 | 0.110 | 0.0 |
| val / urdu+latin | mon_route_c1 | 24 | 12.1 | 12.0 | 29.2 | 0.110 | 0.0 |
| val / urdu+latin | mon_route_c2 | 24 | 12.1 | 12.0 | 29.2 | 0.110 | 0.0 |
| val / urdu+latin | mon_route_c3 | 24 | 12.1 | 12.0 | 29.2 | 0.110 | 0.0 |
| val / urdu+latin | mon_route_c4 | 24 | 12.1 | 12.0 | 29.2 | 0.110 | 0.0 |
| val / urdu+latin | utrnet_large_w800_val_det | 24 | 20.6 | 16.5 | 65.2 | 0.200 | 0.0 |
| val / urdu+latin | hybrid_final_val | 24 | 20.6 | 16.5 | 65.2 | 0.200 | 0.0 |
| val / urdu+latin | original_gold | 24 | 27.3 | 25.3 | 62.6 | 0.247 | 0.0 |
| val / urdu_only | mon_route_c0 | 91 | 11.6 | 10.6 | 34.2 | 0.090 | 37.4 |
| val / urdu_only | mon_route_c1 | 91 | 11.6 | 10.6 | 34.2 | 0.090 | 37.4 |
| val / urdu_only | mon_route_c2 | 91 | 11.6 | 10.6 | 34.2 | 0.090 | 37.4 |
| val / urdu_only | mon_route_c3 | 91 | 11.6 | 10.6 | 34.2 | 0.090 | 37.4 |
| val / urdu_only | mon_route_c4 | 91 | 11.6 | 10.6 | 34.2 | 0.090 | 37.4 |
| val / urdu_only | utrnet_large_w800_val_det | 91 | 16.0 | 12.3 | 58.3 | 0.130 | 20.9 |
| val / urdu_only | hybrid_final_val | 91 | 16.0 | 12.3 | 58.3 | 0.130 | 20.9 |
| val / urdu_only | original_gold | 91 | 26.1 | 23.7 | 69.4 | 0.223 | 8.8 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / 12.5-25 | mon_route_c0 | 71 | 10.3 | 9.2 | 32.4 | 0.106 | 11.3 |
| val / 12.5-25 | mon_route_c1 | 71 | 10.0 | 8.9 | 32.2 | 0.094 | 11.3 |
| val / 12.5-25 | mon_route_c2 | 71 | 10.0 | 8.9 | 32.2 | 0.094 | 11.3 |
| val / 12.5-25 | mon_route_c3 | 71 | 10.0 | 8.9 | 32.2 | 0.094 | 11.3 |
| val / 12.5-25 | mon_route_c4 | 71 | 10.0 | 8.9 | 32.2 | 0.094 | 11.3 |
| val / 12.5-25 | utrnet_large_w800_val_det | 71 | 17.2 | 13.1 | 62.4 | 0.189 | 1.4 |
| val / 12.5-25 | hybrid_final_val | 71 | 16.7 | 12.6 | 62.3 | 0.170 | 1.4 |
| val / 12.5-25 | original_gold | 71 | 24.8 | 22.4 | 67.3 | 0.239 | 1.4 |
| val / <=12.5 | mon_route_c0 | 175 | 14.2 | 13.4 | 36.6 | 0.169 | 34.3 |
| val / <=12.5 | mon_route_c1 | 175 | 15.1 | 14.4 | 38.4 | 0.261 | 27.4 |
| val / <=12.5 | mon_route_c2 | 175 | 15.1 | 14.4 | 38.4 | 0.261 | 27.4 |
| val / <=12.5 | mon_route_c3 | 175 | 15.4 | 14.8 | 38.6 | 0.265 | 27.4 |
| val / <=12.5 | mon_route_c4 | 175 | 15.1 | 14.4 | 38.4 | 0.261 | 27.4 |
| val / <=12.5 | utrnet_large_w800_val_det | 175 | 21.5 | 18.3 | 61.2 | 0.257 | 21.7 |
| val / <=12.5 | hybrid_final_val | 175 | 20.6 | 17.3 | 62.3 | 0.304 | 16.0 |
| val / <=12.5 | original_gold | 175 | 25.4 | 22.8 | 72.2 | 0.354 | 13.7 |
| val / >25 | mon_route_c0 | 11 | 7.8 | 7.6 | 18.3 | 0.128 | 9.1 |
| val / >25 | mon_route_c1 | 11 | 5.3 | 4.9 | 15.9 | 0.057 | 18.2 |
| val / >25 | mon_route_c2 | 11 | 5.3 | 4.9 | 15.9 | 0.057 | 18.2 |
| val / >25 | mon_route_c3 | 11 | 5.3 | 4.9 | 15.9 | 0.057 | 18.2 |
| val / >25 | mon_route_c4 | 11 | 5.3 | 4.9 | 15.9 | 0.057 | 18.2 |
| val / >25 | utrnet_large_w800_val_det | 11 | 14.4 | 9.9 | 56.9 | 0.197 | 0.0 |
| val / >25 | hybrid_final_val | 11 | 11.5 | 6.6 | 54.0 | 0.114 | 9.1 |
| val / >25 | original_gold | 11 | 10.3 | 7.3 | 34.2 | 0.092 | 9.1 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / 12.5-25 | mon_route_c0 | 7 | 4.9 | 3.3 | 22.4 | 0.061 | 0.0 |
| val / hw_field / 12.5-25 | mon_route_c1 | 7 | 4.9 | 3.3 | 22.4 | 0.061 | 0.0 |
| val / hw_field / 12.5-25 | mon_route_c2 | 7 | 4.9 | 3.3 | 22.4 | 0.061 | 0.0 |
| val / hw_field / 12.5-25 | mon_route_c3 | 7 | 4.9 | 3.3 | 22.4 | 0.061 | 0.0 |
| val / hw_field / 12.5-25 | mon_route_c4 | 7 | 4.9 | 3.3 | 22.4 | 0.061 | 0.0 |
| val / hw_field / 12.5-25 | utrnet_large_w800_val_det | 7 | 14.1 | 8.8 | 57.2 | 0.159 | 0.0 |
| val / hw_field / 12.5-25 | hybrid_final_val | 7 | 14.1 | 8.8 | 57.2 | 0.159 | 0.0 |
| val / hw_field / 12.5-25 | original_gold | 7 | 7.6 | 5.3 | 30.9 | 0.101 | 0.0 |
| val / hw_field / <=12.5 | mon_route_c0 | 7 | 21.6 | 22.0 | 50.0 | 0.262 | 14.3 |
| val / hw_field / <=12.5 | mon_route_c1 | 7 | 18.0 | 18.0 | 44.4 | 0.198 | 28.6 |
| val / hw_field / <=12.5 | mon_route_c2 | 7 | 18.0 | 18.0 | 44.4 | 0.198 | 28.6 |
| val / hw_field / <=12.5 | mon_route_c3 | 7 | 32.4 | 33.0 | 55.6 | 0.298 | 28.6 |
| val / hw_field / <=12.5 | mon_route_c4 | 7 | 18.0 | 18.0 | 44.4 | 0.198 | 28.6 |
| val / hw_field / <=12.5 | utrnet_large_w800_val_det | 7 | 40.5 | 38.0 | 88.9 | 0.427 | 14.3 |
| val / hw_field / <=12.5 | hybrid_final_val | 7 | 34.2 | 31.0 | 83.3 | 0.316 | 28.6 |
| val / hw_field / <=12.5 | original_gold | 7 | 26.1 | 25.0 | 66.7 | 0.184 | 42.9 |
| val / num_latin / 12.5-25 | mon_route_c0 | 1 | 88.0 | 87.0 | 100.0 | 0.880 | 0.0 |
| val / num_latin / 12.5-25 | mon_route_c1 | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | mon_route_c2 | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | mon_route_c3 | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | mon_route_c4 | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | utrnet_large_w800_val_det | 1 | 96.0 | 95.7 | 100.0 | 0.960 | 0.0 |
| val / num_latin / 12.5-25 | hybrid_final_val | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / <=12.5 | mon_route_c0 | 55 | 32.8 | 32.8 | 63.6 | 0.316 | 36.4 |
| val / num_latin / <=12.5 | mon_route_c1 | 55 | 53.0 | 51.4 | 92.7 | 0.617 | 12.7 |
| val / num_latin / <=12.5 | mon_route_c2 | 55 | 53.0 | 51.4 | 92.7 | 0.617 | 12.7 |
| val / num_latin / <=12.5 | mon_route_c3 | 55 | 53.0 | 51.4 | 92.7 | 0.617 | 12.7 |
| val / num_latin / <=12.5 | mon_route_c4 | 55 | 53.0 | 51.4 | 92.7 | 0.617 | 12.7 |
| val / num_latin / <=12.5 | utrnet_large_w800_val_det | 55 | 66.0 | 63.6 | 81.8 | 0.452 | 32.7 |
| val / num_latin / <=12.5 | hybrid_final_val | 55 | 57.5 | 54.7 | 101.8 | 0.631 | 12.7 |
| val / num_latin / <=12.5 | original_gold | 55 | 38.9 | 36.8 | 87.3 | 0.651 | 21.8 |
| val / num_latin / >25 | mon_route_c0 | 1 | 78.2 | 77.1 | 100.0 | 0.782 | 0.0 |
| val / num_latin / >25 | mon_route_c1 | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | mon_route_c2 | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | mon_route_c3 | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | mon_route_c4 | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | utrnet_large_w800_val_det | 1 | 90.9 | 97.9 | 125.0 | 0.909 | 0.0 |
| val / num_latin / >25 | hybrid_final_val | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / urdu / 12.5-25 | mon_route_c0 | 63 | 10.7 | 9.6 | 33.7 | 0.099 | 12.7 |
| val / urdu / 12.5-25 | mon_route_c1 | 63 | 10.7 | 9.6 | 33.7 | 0.099 | 12.7 |
| val / urdu / 12.5-25 | mon_route_c2 | 63 | 10.7 | 9.6 | 33.7 | 0.099 | 12.7 |
| val / urdu / 12.5-25 | mon_route_c3 | 63 | 10.7 | 9.6 | 33.7 | 0.099 | 12.7 |
| val / urdu / 12.5-25 | mon_route_c4 | 63 | 10.7 | 9.6 | 33.7 | 0.099 | 12.7 |
| val / urdu / 12.5-25 | utrnet_large_w800_val_det | 63 | 17.3 | 13.3 | 63.1 | 0.181 | 1.6 |
| val / urdu / 12.5-25 | hybrid_final_val | 63 | 17.1 | 13.1 | 63.1 | 0.173 | 1.6 |
| val / urdu / 12.5-25 | original_gold | 63 | 27.1 | 24.6 | 72.9 | 0.258 | 0.0 |
| val / urdu / <=12.5 | mon_route_c0 | 113 | 12.9 | 11.9 | 34.4 | 0.091 | 34.5 |
| val / urdu / <=12.5 | mon_route_c1 | 113 | 12.9 | 11.9 | 34.4 | 0.091 | 34.5 |
| val / urdu / <=12.5 | mon_route_c2 | 113 | 12.9 | 11.9 | 34.4 | 0.091 | 34.5 |
| val / urdu / <=12.5 | mon_route_c3 | 113 | 12.9 | 11.9 | 34.4 | 0.091 | 34.5 |
| val / urdu / <=12.5 | mon_route_c4 | 113 | 12.9 | 11.9 | 34.4 | 0.091 | 34.5 |
| val / urdu / <=12.5 | utrnet_large_w800_val_det | 113 | 18.5 | 14.9 | 59.1 | 0.152 | 16.8 |
| val / urdu / <=12.5 | hybrid_final_val | 113 | 18.2 | 14.5 | 59.0 | 0.145 | 16.8 |
| val / urdu / <=12.5 | original_gold | 113 | 24.7 | 21.9 | 71.2 | 0.220 | 8.0 |
| val / urdu / >25 | mon_route_c0 | 10 | 5.4 | 5.1 | 16.3 | 0.063 | 10.0 |
| val / urdu / >25 | mon_route_c1 | 10 | 5.4 | 5.1 | 16.3 | 0.063 | 10.0 |
| val / urdu / >25 | mon_route_c2 | 10 | 5.4 | 5.1 | 16.3 | 0.063 | 10.0 |
| val / urdu / >25 | mon_route_c3 | 10 | 5.4 | 5.1 | 16.3 | 0.063 | 10.0 |
| val / urdu / >25 | mon_route_c4 | 10 | 5.4 | 5.1 | 16.3 | 0.063 | 10.0 |
| val / urdu / >25 | utrnet_large_w800_val_det | 10 | 11.9 | 6.8 | 55.3 | 0.125 | 0.0 |
| val / urdu / >25 | hybrid_final_val | 10 | 11.9 | 6.8 | 55.3 | 0.125 | 0.0 |
| val / urdu / >25 | original_gold | 10 | 10.6 | 7.6 | 35.0 | 0.102 | 0.0 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / photo | mon_route_c0 | 10 | 6.0 | 5.0 | 21.9 | 0.153 | 10.0 |
| val / hw_field / photo | mon_route_c1 | 10 | 6.0 | 5.0 | 21.9 | 0.153 | 10.0 |
| val / hw_field / photo | mon_route_c2 | 10 | 6.0 | 5.0 | 21.9 | 0.153 | 10.0 |
| val / hw_field / photo | mon_route_c3 | 10 | 6.0 | 5.0 | 21.9 | 0.153 | 10.0 |
| val / hw_field / photo | mon_route_c4 | 10 | 6.0 | 5.0 | 21.9 | 0.153 | 10.0 |
| val / hw_field / photo | utrnet_large_w800_val_det | 10 | 15.3 | 10.0 | 59.6 | 0.267 | 0.0 |
| val / hw_field / photo | hybrid_final_val | 10 | 15.3 | 10.0 | 59.6 | 0.267 | 0.0 |
| val / hw_field / photo | original_gold | 10 | 8.3 | 6.3 | 30.1 | 0.125 | 20.0 |
| val / hw_field / scan | mon_route_c0 | 4 | 12.3 | 10.3 | 45.8 | 0.181 | 0.0 |
| val / hw_field / scan | mon_route_c1 | 4 | 9.6 | 7.1 | 41.7 | 0.070 | 25.0 |
| val / hw_field / scan | mon_route_c2 | 4 | 9.6 | 7.1 | 41.7 | 0.070 | 25.0 |
| val / hw_field / scan | mon_route_c3 | 4 | 20.5 | 19.0 | 50.0 | 0.244 | 25.0 |
| val / hw_field / scan | mon_route_c4 | 4 | 9.6 | 7.1 | 41.7 | 0.070 | 25.0 |
| val / hw_field / scan | utrnet_large_w800_val_det | 4 | 28.1 | 26.2 | 66.7 | 0.356 | 25.0 |
| val / hw_field / scan | hybrid_final_val | 4 | 23.3 | 20.6 | 62.5 | 0.162 | 50.0 |
| val / hw_field / scan | original_gold | 4 | 18.5 | 15.9 | 62.5 | 0.187 | 25.0 |
| val / num_latin / photo | mon_route_c0 | 39 | 54.2 | 52.9 | 64.6 | 0.332 | 43.6 |
| val / num_latin / photo | mon_route_c1 | 39 | 44.1 | 44.5 | 77.1 | 0.640 | 12.8 |
| val / num_latin / photo | mon_route_c2 | 39 | 44.1 | 44.5 | 77.1 | 0.640 | 12.8 |
| val / num_latin / photo | mon_route_c3 | 39 | 44.1 | 44.5 | 77.1 | 0.640 | 12.8 |
| val / num_latin / photo | mon_route_c4 | 39 | 44.1 | 44.5 | 77.1 | 0.640 | 12.8 |
| val / num_latin / photo | utrnet_large_w800_val_det | 39 | 78.0 | 77.5 | 95.8 | 0.537 | 23.1 |
| val / num_latin / photo | hybrid_final_val | 39 | 44.9 | 44.9 | 81.2 | 0.642 | 12.8 |
| val / num_latin / photo | original_gold | 39 | 27.1 | 26.4 | 70.8 | 0.625 | 23.1 |
| val / num_latin / scan | mon_route_c0 | 18 | 19.8 | 19.8 | 83.3 | 0.337 | 16.7 |
| val / num_latin / scan | mon_route_c1 | 18 | 30.8 | 29.7 | 83.3 | 0.502 | 16.7 |
| val / num_latin / scan | mon_route_c2 | 18 | 30.8 | 29.7 | 83.3 | 0.502 | 16.7 |
| val / num_latin / scan | mon_route_c3 | 18 | 30.8 | 29.7 | 83.3 | 0.502 | 16.7 |
| val / num_latin / scan | mon_route_c4 | 18 | 30.8 | 29.7 | 83.3 | 0.502 | 16.7 |
| val / num_latin / scan | utrnet_large_w800_val_det | 18 | 58.2 | 54.9 | 66.7 | 0.322 | 50.0 |
| val / num_latin / scan | hybrid_final_val | 18 | 40.7 | 37.4 | 100.0 | 0.538 | 16.7 |
| val / num_latin / scan | original_gold | 18 | 35.2 | 34.1 | 77.8 | 0.636 | 27.8 |
| val / urdu / photo | mon_route_c0 | 139 | 12.4 | 11.3 | 35.3 | 0.110 | 20.1 |
| val / urdu / photo | mon_route_c1 | 139 | 12.4 | 11.3 | 35.3 | 0.110 | 20.1 |
| val / urdu / photo | mon_route_c2 | 139 | 12.4 | 11.3 | 35.3 | 0.110 | 20.1 |
| val / urdu / photo | mon_route_c3 | 139 | 12.4 | 11.3 | 35.3 | 0.110 | 20.1 |
| val / urdu / photo | mon_route_c4 | 139 | 12.4 | 11.3 | 35.3 | 0.110 | 20.1 |
| val / urdu / photo | utrnet_large_w800_val_det | 139 | 18.0 | 14.0 | 62.2 | 0.164 | 10.8 |
| val / urdu / photo | hybrid_final_val | 139 | 17.8 | 13.8 | 62.1 | 0.159 | 10.8 |
| val / urdu / photo | original_gold | 139 | 25.3 | 22.9 | 66.1 | 0.241 | 3.6 |
| val / urdu / scan | mon_route_c0 | 47 | 3.6 | 3.4 | 13.4 | 0.039 | 42.6 |
| val / urdu / scan | mon_route_c1 | 47 | 3.6 | 3.4 | 13.4 | 0.039 | 42.6 |
| val / urdu / scan | mon_route_c2 | 47 | 3.6 | 3.4 | 13.4 | 0.039 | 42.6 |
| val / urdu / scan | mon_route_c3 | 47 | 3.6 | 3.4 | 13.4 | 0.039 | 42.6 |
| val / urdu / scan | mon_route_c4 | 47 | 3.6 | 3.4 | 13.4 | 0.039 | 42.6 |
| val / urdu / scan | utrnet_large_w800_val_det | 47 | 12.7 | 8.7 | 52.9 | 0.147 | 10.6 |
| val / urdu / scan | hybrid_final_val | 47 | 12.2 | 8.1 | 52.9 | 0.137 | 10.6 |
| val / urdu / scan | original_gold | 47 | 18.2 | 14.5 | 68.0 | 0.184 | 8.5 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| val / digits_only | mon_route_c0 | 56 | 245 | 4.4 | 4.1 | 29.8 | 22.4 | 7.3 | 0.0 |
| val / digits_only | mon_route_c1 | 56 | 245 | 4.4 | 3.9 | 48.2 | 27.8 | 15.9 | 4.5 |
| val / digits_only | mon_route_c2 | 56 | 245 | 4.4 | 3.9 | 48.2 | 27.8 | 15.9 | 4.5 |
| val / digits_only | mon_route_c3 | 56 | 245 | 4.4 | 3.9 | 48.2 | 27.8 | 15.9 | 4.5 |
| val / digits_only | mon_route_c4 | 56 | 245 | 4.4 | 3.9 | 48.2 | 27.8 | 15.9 | 4.5 |
| val / digits_only | utrnet_large_w800_val_det | 56 | 245 | 4.4 | 3.7 | 65.3 | 44.1 | 18.0 | 3.3 |
| val / digits_only | hybrid_final_val | 56 | 245 | 4.4 | 3.8 | 53.9 | 31.0 | 17.6 | 5.3 |
| val / digits_only | original_gold | 56 | 245 | 4.4 | 4.6 | 38.8 | 26.5 | 3.3 | 9.0 |
| val / latin_only | mon_route_c0 | 3 | 100 | 33.3 | 18.3 | 84.0 | 39.0 | 45.0 | 0.0 |
| val / latin_only | mon_route_c1 | 3 | 100 | 33.3 | 26.3 | 21.0 | 0.0 | 21.0 | 0.0 |
| val / latin_only | mon_route_c2 | 3 | 100 | 33.3 | 26.3 | 21.0 | 0.0 | 21.0 | 0.0 |
| val / latin_only | mon_route_c3 | 3 | 100 | 33.3 | 26.3 | 21.0 | 0.0 | 21.0 | 0.0 |
| val / latin_only | mon_route_c4 | 3 | 100 | 33.3 | 26.3 | 21.0 | 0.0 | 21.0 | 0.0 |
| val / latin_only | utrnet_large_w800_val_det | 3 | 100 | 33.3 | 21.7 | 94.0 | 59.0 | 35.0 | 0.0 |
| val / latin_only | hybrid_final_val | 3 | 100 | 33.3 | 26.3 | 21.0 | 0.0 | 21.0 | 0.0 |
| val / latin_only | original_gold | 3 | 100 | 33.3 | 33.7 | 1.0 | 0.0 | 0.0 | 1.0 |
| val / urdu+digits | mon_route_c0 | 83 | 6081 | 73.3 | 70.4 | 9.0 | 2.8 | 5.1 | 1.1 |
| val / urdu+digits | mon_route_c1 | 83 | 6081 | 73.3 | 70.4 | 9.0 | 2.8 | 5.1 | 1.1 |
| val / urdu+digits | mon_route_c2 | 83 | 6081 | 73.3 | 70.4 | 9.0 | 2.8 | 5.1 | 1.1 |
| val / urdu+digits | mon_route_c3 | 83 | 6081 | 73.3 | 70.3 | 9.2 | 3.0 | 5.1 | 1.1 |
| val / urdu+digits | mon_route_c4 | 83 | 6081 | 73.3 | 70.4 | 9.0 | 2.8 | 5.1 | 1.1 |
| val / urdu+digits | utrnet_large_w800_val_det | 83 | 6081 | 73.3 | 67.5 | 16.1 | 5.9 | 9.0 | 1.1 |
| val / urdu+digits | hybrid_final_val | 83 | 6081 | 73.3 | 67.6 | 15.6 | 5.7 | 8.8 | 1.1 |
| val / urdu+digits | original_gold | 83 | 6081 | 73.3 | 70.3 | 19.0 | 8.2 | 7.4 | 3.4 |
| val / urdu+latin | mon_route_c0 | 24 | 2621 | 109.2 | 102.7 | 12.1 | 4.9 | 6.6 | 0.6 |
| val / urdu+latin | mon_route_c1 | 24 | 2621 | 109.2 | 102.7 | 12.1 | 4.9 | 6.6 | 0.6 |
| val / urdu+latin | mon_route_c2 | 24 | 2621 | 109.2 | 102.7 | 12.1 | 4.9 | 6.6 | 0.6 |
| val / urdu+latin | mon_route_c3 | 24 | 2621 | 109.2 | 102.7 | 12.1 | 4.9 | 6.6 | 0.6 |
| val / urdu+latin | mon_route_c4 | 24 | 2621 | 109.2 | 102.7 | 12.1 | 4.9 | 6.6 | 0.6 |
| val / urdu+latin | utrnet_large_w800_val_det | 24 | 2621 | 109.2 | 99.2 | 20.6 | 9.7 | 10.0 | 0.9 |
| val / urdu+latin | hybrid_final_val | 24 | 2621 | 109.2 | 99.2 | 20.6 | 9.7 | 10.0 | 0.9 |
| val / urdu+latin | original_gold | 24 | 2621 | 109.2 | 106.5 | 27.3 | 13.9 | 7.9 | 5.5 |
| val / urdu_only | mon_route_c0 | 91 | 4463 | 49.0 | 47.0 | 11.6 | 5.4 | 5.2 | 0.9 |
| val / urdu_only | mon_route_c1 | 91 | 4463 | 49.0 | 47.0 | 11.6 | 5.4 | 5.2 | 0.9 |
| val / urdu_only | mon_route_c2 | 91 | 4463 | 49.0 | 47.0 | 11.6 | 5.4 | 5.2 | 0.9 |
| val / urdu_only | mon_route_c3 | 91 | 4463 | 49.0 | 47.0 | 11.6 | 5.4 | 5.2 | 0.9 |
| val / urdu_only | mon_route_c4 | 91 | 4463 | 49.0 | 47.0 | 11.6 | 5.4 | 5.2 | 0.9 |
| val / urdu_only | utrnet_large_w800_val_det | 91 | 4463 | 49.0 | 46.0 | 16.0 | 7.7 | 7.2 | 1.1 |
| val / urdu_only | hybrid_final_val | 91 | 4463 | 49.0 | 46.0 | 16.0 | 7.7 | 7.2 | 1.1 |
| val / urdu_only | original_gold | 91 | 4463 | 49.0 | 46.4 | 26.1 | 15.8 | 7.8 | 2.4 |

### Top character confusions on Urdu lines: mon_route_c0

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 159 |
| ∅ |   | 88 |
| ی | ∅ | 50 |
| م | ∅ | 40 |
| ر | ∅ | 39 |
| ۔ | - | 34 |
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

### Top confusions on digit / Latin characters: mon_route_c0

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 1 | ∅ | 10 |
| n | ∅ | 9 |
| 0 | ∅ | 8 |
| a | ∅ | 7 |
| s | ∅ | 7 |
| 2 | ∅ | 7 |
| w | ∅ | 7 |
| o | ∅ | 6 |
| e | ∅ | 6 |
| i | ∅ | 5 |
| l | ∅ | 5 |
| t | ∅ | 4 |
| c | ∅ | 4 |
| 0 | 2 | 4 |
| 5 | ∅ | 4 |
| 2 | - | 4 |
| 0 | - | 4 |
| A | ∅ | 4 |
| 4 | ∅ | 4 |
| 3 | 5 | 3 |

### Worst 15 lines: mon_route_c0

| CER | crop | gold | pred |
|---|---|---|---|
| 1.00 | lines/AJK_0121_p01_L07.png | 01-08-25 | / |
| 1.00 | lines/AJK_0102_p01_L01.png | 43 | 55 |
| 0.95 | lines/AJK_0102_p01_L03.png | D/siraj/notification | i |
| 0.88 | lines/AJK_0121_p01_L28.png | D//Press Release-2025 -12 | D-15-055555555//02 |
| 0.88 | lines/AJK_0144_p01_L10.png | 21/04/25 | گ5ہ//کو |
| 0.78 | lines/AJK_0116_p02_L65.png | D/Taimoor Aslam /Online Schoulde Fee second Annual 2025 | DoE58 o2oio/iiiiaiiii o/nose eet2205 |
| 0.78 | lines/AJK_0102_p01_L26.png | 19/9/2025 | کد/////01 |
| 0.76 | lines/AJK_0102_p01_L11.png | دفتر بورڈ میں موصول ہونے کی آخری تاریخ | بازاناں حبلوٹ گلی اخاان |
| 0.70 | lines/AJK_0102_p01_L22.png | 31-10-2025 | 2-2--5 |
| 0.69 | lines/AJK_0102_p01_L14.png | تک 30-09-2025 | 33-0.-20255 تا |
| 0.62 | lines/AJK_0116_p02_L01.png | 10 داخلہ فارم کا پرنٹ/ ہارڈ کاپیز اسی وقت نکالی جائے جب کسی امیدوار کے کوائف/ مضمون یا تبدیلی گروپ کے تمام کالم مکمل فیڈ ہو چکے ہوں۔ اگر داخلہ فارم کا پرنٹ بورڈ کو بھیج دیا گیا ہو اور بعد میں گروپ/ مضامین کی تبدیلی کرنی ہو تو دوبارہ داخلہ فارم کے ہمراہ تبدیلی گروپ/ مضمون کا چالان بھیجنا ضروری ہوگا بصورت دیگر غلطی کی تمام تر ذمہ داری ادارہ/ طالب علم کی ہوگی کسی بھی قسم کا مینوئل فارم پر پین/ مارکر کا | 10 راعلہ قارہ کایرنت / یارہ کا پیز اسی دقت نکالی جائے ہ کمی امیدہ ارکے کوائل /مضمون یاجدیل کروب کے تمام کالمکل فیڈ ہو چکے ہوں ۔ اگرد اعلہ فار کا پرنٹ بورا کا نی دیا کیاہو اور بعدمیں گروب0 |
| 0.60 | lines/AJK_0102_p01_L12.png | 15-10-2025 | 1---0 |
| 0.56 | lines/AJK_0102_p01_L40.png | انچارج سکیورٹی آفیسر صاحب بورڈ ہذا | اع باسکانیسر صاحب ااہذا |
| 0.56 | lines/AJK_0116_p02_L26.png | (محمد مسعود چوہدری) 13-8-25 | (نکد مسود پوعد ری ) |
| 0.50 | lines/AJK_0478_p01_L32.png | 9۔ | 9- |

### Top character confusions on Urdu lines: mon_route_c1

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 159 |
| ∅ |   | 88 |
| ی | ∅ | 50 |
| م | ∅ | 40 |
| ر | ∅ | 39 |
| ۔ | - | 34 |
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

### Top confusions on digit / Latin characters: mon_route_c1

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

### Worst 15 lines: mon_route_c1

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

### Top character confusions on Urdu lines: mon_route_c2

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 159 |
| ∅ |   | 88 |
| ی | ∅ | 50 |
| م | ∅ | 40 |
| ر | ∅ | 39 |
| ۔ | - | 34 |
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

### Top confusions on digit / Latin characters: mon_route_c2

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

### Worst 15 lines: mon_route_c2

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

### Top character confusions on Urdu lines: mon_route_c3

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 159 |
| ∅ |   | 88 |
| ی | ∅ | 50 |
| م | ∅ | 40 |
| ر | ∅ | 39 |
| ۔ | - | 34 |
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

### Top confusions on digit / Latin characters: mon_route_c3

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 1 | ∅ | 9 |
| 0 | ∅ | 7 |
| w | ∅ | 7 |
| n | ∅ | 6 |
| i | ∅ | 6 |
| a | ∅ | 6 |
| 4 | ∅ | 6 |
| o | ∅ | 5 |
| 2 | 0 | 5 |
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

### Worst 15 lines: mon_route_c3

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

### Top character confusions on Urdu lines: mon_route_c4

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 159 |
| ∅ |   | 88 |
| ی | ∅ | 50 |
| م | ∅ | 40 |
| ر | ∅ | 39 |
| ۔ | - | 34 |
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

### Top confusions on digit / Latin characters: mon_route_c4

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

### Worst 15 lines: mon_route_c4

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

### Top character confusions on Urdu lines: utrnet_large_w800_val_det

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 498 |
| ∅ |   | 79 |
|   | ا | 55 |
| / | ∅ | 52 |
| / |   | 47 |
| ی | ∅ | 38 |
| م | ∅ | 37 |
| ر | ∅ | 33 |
| / | ا | 31 |
| ہ | ∅ | 24 |
| و | ∅ | 23 |
| ب | ∅ | 22 |
| ا | ∅ | 22 |
| ک | ∅ | 20 |
| ن | ∅ | 20 |
| س | ∅ | 19 |
| 0 | 2 | 19 |
| و | د | 15 |
| پ | ی | 13 |
| ت | ∅ | 13 |

### Top confusions on digit / Latin characters: utrnet_large_w800_val_det

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | 2 | 25 |
| 0 | ∅ | 21 |
| 2 | ∅ | 17 |
| 2 | 1 | 12 |
| 1 | ∅ | 12 |
| 1 | 2 | 11 |
| i | ∅ | 10 |
| n | ∅ | 9 |
| 2 | 0 | 9 |
| e | ∅ | 8 |
| 5 | ∅ | 7 |
| w | ∅ | 7 |
| 0 |   | 7 |
| 0 | 8 | 7 |
| 2 |   | 6 |
| 0 | 1 | 6 |
| o | ∅ | 5 |
| a | ∅ | 5 |
| s | ∅ | 5 |
| 1 | 3 | 5 |

### Worst 15 lines: utrnet_large_w800_val_det

| CER | crop | gold | pred |
|---|---|---|---|
| 1.30 | lines/AJK_0478_p01_L06.png | 14-02-2021 | 221- lc ۔ سعتم |
| 1.12 | lines/AJK_0144_p01_L10.png | 21/04/25 | ارم 59/ اح |
| 1.11 | lines/AJK_0102_p01_L26.png | 19/9/2025 | کدہد191 111 |
| 1.00 | lines/AJK_0121_p01_L07.png | 01-08-25 | ہم |
| 1.00 | lines/AJK_0102_p01_L45.png | 9۔ |  |
| 1.00 | lines/AJK_0102_p01_L34.png | 3۔ | ی |
| 1.00 | lines/AJK_0102_p01_L13.png | 1 | 9 |
| 1.00 | lines/AJK_0102_p01_L03.png | D/siraj/notification | 1 |
| 1.00 | lines/AJK_0102_p01_L01.png | 43 | 8 |
| 0.96 | lines/AJK_0121_p01_L28.png | D//Press Release-2025 -12 | 2 3259868 666086 |
| 0.92 | lines/AJK_0121_p01_L10.png | 05827-960004 | 90999432884 |
| 0.91 | lines/AJK_0116_p02_L65.png | D/Taimoor Aslam /Online Schoulde Fee second Annual 2025 | 2205 اصة 00.8 465 عفایہ66 عصنام 0/ داکۂ 35p7 7/0 |
| 0.83 | lines/AJK_0478_p01_L10.png | 05827-960039 | 3399992779 |
| 0.83 | lines/AJK_0478_p01_L09.png | 05827-960006 | 6000969288 |
| 0.83 | lines/AJK_0144_p01_L13.png | 05827-960006 | 30999088 6 |

### Top character confusions on Urdu lines: hybrid_final_val

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 498 |
| ∅ |   | 79 |
|   | ا | 55 |
| / | ∅ | 52 |
| / |   | 47 |
| ی | ∅ | 38 |
| م | ∅ | 37 |
| ر | ∅ | 33 |
| / | ا | 31 |
| ہ | ∅ | 24 |
| و | ∅ | 23 |
| ا | ∅ | 23 |
| ب | ∅ | 22 |
| ن | ∅ | 20 |
| ک | ∅ | 19 |
| س | ∅ | 19 |
| و | د | 15 |
| 0 | 2 | 14 |
| ت | ∅ | 14 |
| پ | ی | 13 |

### Top confusions on digit / Latin characters: hybrid_final_val

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | 2 | 16 |
| 2 | 1 | 11 |
| i | ∅ | 10 |
| 2 | ∅ | 10 |
| 0 | ∅ | 10 |
| n | ∅ | 9 |
| 2 | 0 | 8 |
| 1 | ∅ | 8 |
| 1 | 2 | 8 |
| w | ∅ | 7 |
| 0 |   | 6 |
| o | ∅ | 5 |
| a | ∅ | 5 |
| e | ∅ | 5 |
| 5 | ∅ | 4 |
| 9 | 0 | 4 |
| 2 |   | 4 |
| 3 | ∅ | 4 |
| 5 | 1 | 4 |
| 0 | 1 | 4 |

### Worst 15 lines: hybrid_final_val

| CER | crop | gold | pred |
|---|---|---|---|
| 2.00 | lines/AJK_0102_p01_L41.png | 7۔ | =r J |
| 1.33 | lines/AJK_0102_p01_L55.png | 14۔ | BRT} |
| 1.30 | lines/AJK_0478_p01_L06.png | 14-02-2021 | 221- lc ۔ سعتم |
| 1.12 | lines/AJK_0144_p01_L10.png | 21/04/25 | ارم 59/ اح |
| 1.11 | lines/AJK_0102_p01_L26.png | 19/9/2025 | کدہد191 111 |
| 1.00 | lines/AJK_0478_p01_L39.png | 12۔ | L192 |
| 1.00 | lines/AJK_0478_p01_L32.png | 9۔ | _9 |
| 1.00 | lines/AJK_0478_p01_L26.png | 6۔ | “A |
| 1.00 | lines/AJK_0478_p01_L20.png | 3۔ | 2 |
| 1.00 | lines/AJK_0478_p01_L18.png | 2۔ | oa |
| 1.00 | lines/AJK_0144_p01_L34.png | 9- |  |
| 1.00 | lines/AJK_0144_p01_L32.png | 8- | _8 |
| 1.00 | lines/AJK_0144_p01_L28.png | 6- | A |
| 1.00 | lines/AJK_0144_p01_L20.png | 2- | _2 |
| 1.00 | lines/AJK_0121_p01_L07.png | 01-08-25 | ہم |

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
