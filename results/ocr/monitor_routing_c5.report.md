# OCR evaluation

Systems: mon_route_c0, mon_route_c1, mon_route_c5, original_gold  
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
| all | mon_route_c5 | 257 | 11.0 | 10.1 | 31.6 | 0.148 | 26.8 |
| all | original_gold | 257 | 23.2 | 20.7 | 64.3 | 0.311 | 10.1 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val | mon_route_c0 | 257 | 11.4 | 10.6 | 31.9 | 0.150 | 26.8 |
| val | mon_route_c1 | 257 | 11.2 | 10.4 | 32.1 | 0.206 | 22.6 |
| val | mon_route_c5 | 257 | 11.0 | 10.1 | 31.6 | 0.148 | 26.8 |
| val | original_gold | 257 | 23.2 | 20.7 | 64.3 | 0.311 | 10.1 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / photo | mon_route_c0 | 188 | 12.9 | 11.9 | 35.0 | 0.159 | 24.5 |
| val / photo | mon_route_c1 | 188 | 12.7 | 11.7 | 35.4 | 0.223 | 18.1 |
| val / photo | mon_route_c5 | 188 | 12.4 | 11.4 | 34.7 | 0.157 | 24.5 |
| val / photo | original_gold | 188 | 24.2 | 21.9 | 63.4 | 0.315 | 8.5 |
| val / scan | mon_route_c0 | 69 | 4.7 | 4.5 | 18.0 | 0.125 | 33.3 |
| val / scan | mon_route_c1 | 69 | 4.9 | 4.7 | 17.8 | 0.161 | 34.8 |
| val / scan | mon_route_c5 | 69 | 4.7 | 4.5 | 18.0 | 0.125 | 33.3 |
| val / scan | original_gold | 69 | 18.8 | 15.4 | 68.1 | 0.302 | 14.5 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field | mon_route_c0 | 14 | 7.0 | 5.9 | 25.3 | 0.161 | 7.1 |
| val / hw_field | mon_route_c1 | 14 | 6.6 | 5.4 | 24.7 | 0.130 | 14.3 |
| val / hw_field | mon_route_c5 | 14 | 7.0 | 5.9 | 25.3 | 0.161 | 7.1 |
| val / hw_field | original_gold | 14 | 10.0 | 8.0 | 34.7 | 0.143 | 21.4 |
| val / num_latin | mon_route_c0 | 57 | 44.6 | 43.4 | 69.7 | 0.334 | 35.1 |
| val / num_latin | mon_route_c1 | 57 | 40.4 | 40.3 | 78.8 | 0.596 | 14.0 |
| val / num_latin | mon_route_c5 | 57 | 28.4 | 28.3 | 59.1 | 0.327 | 35.1 |
| val / num_latin | original_gold | 57 | 29.4 | 28.6 | 72.7 | 0.629 | 24.6 |
| val / urdu | mon_route_c0 | 186 | 10.8 | 9.9 | 31.2 | 0.092 | 25.8 |
| val / urdu | mon_route_c1 | 186 | 10.8 | 9.9 | 31.2 | 0.092 | 25.8 |
| val / urdu | mon_route_c5 | 186 | 10.8 | 9.9 | 31.2 | 0.092 | 25.8 |
| val / urdu | original_gold | 186 | 24.0 | 21.4 | 66.4 | 0.227 | 4.8 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / digits_only | mon_route_c0 | 56 | 29.8 | 29.8 | 64.3 | 0.315 | 35.7 |
| val / digits_only | mon_route_c1 | 56 | 48.2 | 46.5 | 91.1 | 0.602 | 14.3 |
| val / digits_only | mon_route_c5 | 56 | 34.3 | 33.1 | 69.6 | 0.337 | 33.9 |
| val / digits_only | original_gold | 56 | 38.8 | 37.1 | 82.1 | 0.639 | 25.0 |
| val / latin_only | mon_route_c0 | 3 | 84.0 | 83.5 | 100.0 | 0.871 | 0.0 |
| val / latin_only | mon_route_c1 | 3 | 21.0 | 23.1 | 16.7 | 0.347 | 33.3 |
| val / latin_only | mon_route_c5 | 3 | 20.0 | 22.0 | 16.7 | 0.330 | 33.3 |
| val / latin_only | original_gold | 3 | 1.0 | 0.0 | 16.7 | 0.016 | 66.7 |
| val / urdu+digits | mon_route_c0 | 83 | 9.0 | 7.7 | 29.0 | 0.089 | 18.1 |
| val / urdu+digits | mon_route_c1 | 83 | 9.0 | 7.7 | 29.0 | 0.089 | 18.1 |
| val / urdu+digits | mon_route_c5 | 83 | 9.0 | 7.7 | 29.0 | 0.089 | 18.1 |
| val / urdu+digits | original_gold | 83 | 19.0 | 16.1 | 61.1 | 0.216 | 2.4 |
| val / urdu+latin | mon_route_c0 | 24 | 12.1 | 12.0 | 29.2 | 0.110 | 0.0 |
| val / urdu+latin | mon_route_c1 | 24 | 12.1 | 12.0 | 29.2 | 0.110 | 0.0 |
| val / urdu+latin | mon_route_c5 | 24 | 12.1 | 12.0 | 29.2 | 0.110 | 0.0 |
| val / urdu+latin | original_gold | 24 | 27.3 | 25.3 | 62.6 | 0.247 | 0.0 |
| val / urdu_only | mon_route_c0 | 91 | 11.6 | 10.6 | 34.2 | 0.090 | 37.4 |
| val / urdu_only | mon_route_c1 | 91 | 11.6 | 10.6 | 34.2 | 0.090 | 37.4 |
| val / urdu_only | mon_route_c5 | 91 | 11.6 | 10.6 | 34.2 | 0.090 | 37.4 |
| val / urdu_only | original_gold | 91 | 26.1 | 23.7 | 69.4 | 0.223 | 8.8 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / 12.5-25 | mon_route_c0 | 71 | 10.3 | 9.2 | 32.4 | 0.106 | 11.3 |
| val / 12.5-25 | mon_route_c1 | 71 | 10.0 | 8.9 | 32.2 | 0.094 | 11.3 |
| val / 12.5-25 | mon_route_c5 | 71 | 10.0 | 8.9 | 32.2 | 0.094 | 11.3 |
| val / 12.5-25 | original_gold | 71 | 24.8 | 22.4 | 67.3 | 0.239 | 1.4 |
| val / <=12.5 | mon_route_c0 | 175 | 14.2 | 13.4 | 36.6 | 0.169 | 34.3 |
| val / <=12.5 | mon_route_c1 | 175 | 15.1 | 14.4 | 38.4 | 0.261 | 27.4 |
| val / <=12.5 | mon_route_c5 | 175 | 14.4 | 13.6 | 37.0 | 0.176 | 33.7 |
| val / <=12.5 | original_gold | 175 | 25.4 | 22.8 | 72.2 | 0.354 | 13.7 |
| val / >25 | mon_route_c0 | 11 | 7.8 | 7.6 | 18.3 | 0.128 | 9.1 |
| val / >25 | mon_route_c1 | 11 | 5.3 | 4.9 | 15.9 | 0.057 | 18.2 |
| val / >25 | mon_route_c5 | 11 | 5.3 | 4.9 | 15.9 | 0.057 | 18.2 |
| val / >25 | original_gold | 11 | 10.3 | 7.3 | 34.2 | 0.092 | 9.1 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / 12.5-25 | mon_route_c0 | 7 | 4.9 | 3.3 | 22.4 | 0.061 | 0.0 |
| val / hw_field / 12.5-25 | mon_route_c1 | 7 | 4.9 | 3.3 | 22.4 | 0.061 | 0.0 |
| val / hw_field / 12.5-25 | mon_route_c5 | 7 | 4.9 | 3.3 | 22.4 | 0.061 | 0.0 |
| val / hw_field / 12.5-25 | original_gold | 7 | 7.6 | 5.3 | 30.9 | 0.101 | 0.0 |
| val / hw_field / <=12.5 | mon_route_c0 | 7 | 21.6 | 22.0 | 50.0 | 0.262 | 14.3 |
| val / hw_field / <=12.5 | mon_route_c1 | 7 | 18.0 | 18.0 | 44.4 | 0.198 | 28.6 |
| val / hw_field / <=12.5 | mon_route_c5 | 7 | 21.6 | 22.0 | 50.0 | 0.262 | 14.3 |
| val / hw_field / <=12.5 | original_gold | 7 | 26.1 | 25.0 | 66.7 | 0.184 | 42.9 |
| val / num_latin / 12.5-25 | mon_route_c0 | 1 | 88.0 | 87.0 | 100.0 | 0.880 | 0.0 |
| val / num_latin / 12.5-25 | mon_route_c1 | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | mon_route_c5 | 1 | 4.0 | 4.3 | 33.3 | 0.040 | 0.0 |
| val / num_latin / 12.5-25 | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / <=12.5 | mon_route_c0 | 55 | 32.8 | 32.8 | 63.6 | 0.316 | 36.4 |
| val / num_latin / <=12.5 | mon_route_c1 | 55 | 53.0 | 51.4 | 92.7 | 0.617 | 12.7 |
| val / num_latin / <=12.5 | mon_route_c5 | 55 | 37.2 | 36.0 | 69.1 | 0.338 | 34.5 |
| val / num_latin / <=12.5 | original_gold | 55 | 38.9 | 36.8 | 87.3 | 0.651 | 21.8 |
| val / num_latin / >25 | mon_route_c0 | 1 | 78.2 | 77.1 | 100.0 | 0.782 | 0.0 |
| val / num_latin / >25 | mon_route_c1 | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | mon_route_c5 | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / urdu / 12.5-25 | mon_route_c0 | 63 | 10.7 | 9.6 | 33.7 | 0.099 | 12.7 |
| val / urdu / 12.5-25 | mon_route_c1 | 63 | 10.7 | 9.6 | 33.7 | 0.099 | 12.7 |
| val / urdu / 12.5-25 | mon_route_c5 | 63 | 10.7 | 9.6 | 33.7 | 0.099 | 12.7 |
| val / urdu / 12.5-25 | original_gold | 63 | 27.1 | 24.6 | 72.9 | 0.258 | 0.0 |
| val / urdu / <=12.5 | mon_route_c0 | 113 | 12.9 | 11.9 | 34.4 | 0.091 | 34.5 |
| val / urdu / <=12.5 | mon_route_c1 | 113 | 12.9 | 11.9 | 34.4 | 0.091 | 34.5 |
| val / urdu / <=12.5 | mon_route_c5 | 113 | 12.9 | 11.9 | 34.4 | 0.091 | 34.5 |
| val / urdu / <=12.5 | original_gold | 113 | 24.7 | 21.9 | 71.2 | 0.220 | 8.0 |
| val / urdu / >25 | mon_route_c0 | 10 | 5.4 | 5.1 | 16.3 | 0.063 | 10.0 |
| val / urdu / >25 | mon_route_c1 | 10 | 5.4 | 5.1 | 16.3 | 0.063 | 10.0 |
| val / urdu / >25 | mon_route_c5 | 10 | 5.4 | 5.1 | 16.3 | 0.063 | 10.0 |
| val / urdu / >25 | original_gold | 10 | 10.6 | 7.6 | 35.0 | 0.102 | 0.0 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / photo | mon_route_c0 | 10 | 6.0 | 5.0 | 21.9 | 0.153 | 10.0 |
| val / hw_field / photo | mon_route_c1 | 10 | 6.0 | 5.0 | 21.9 | 0.153 | 10.0 |
| val / hw_field / photo | mon_route_c5 | 10 | 6.0 | 5.0 | 21.9 | 0.153 | 10.0 |
| val / hw_field / photo | original_gold | 10 | 8.3 | 6.3 | 30.1 | 0.125 | 20.0 |
| val / hw_field / scan | mon_route_c0 | 4 | 12.3 | 10.3 | 45.8 | 0.181 | 0.0 |
| val / hw_field / scan | mon_route_c1 | 4 | 9.6 | 7.1 | 41.7 | 0.070 | 25.0 |
| val / hw_field / scan | mon_route_c5 | 4 | 12.3 | 10.3 | 45.8 | 0.181 | 0.0 |
| val / hw_field / scan | original_gold | 4 | 18.5 | 15.9 | 62.5 | 0.187 | 25.0 |
| val / num_latin / photo | mon_route_c0 | 39 | 54.2 | 52.9 | 64.6 | 0.332 | 43.6 |
| val / num_latin / photo | mon_route_c1 | 39 | 44.1 | 44.5 | 77.1 | 0.640 | 12.8 |
| val / num_latin / photo | mon_route_c5 | 39 | 31.4 | 31.7 | 50.0 | 0.322 | 43.6 |
| val / num_latin / photo | original_gold | 39 | 27.1 | 26.4 | 70.8 | 0.625 | 23.1 |
| val / num_latin / scan | mon_route_c0 | 18 | 19.8 | 19.8 | 83.3 | 0.337 | 16.7 |
| val / num_latin / scan | mon_route_c1 | 18 | 30.8 | 29.7 | 83.3 | 0.502 | 16.7 |
| val / num_latin / scan | mon_route_c5 | 18 | 20.9 | 19.8 | 83.3 | 0.336 | 16.7 |
| val / num_latin / scan | original_gold | 18 | 35.2 | 34.1 | 77.8 | 0.636 | 27.8 |
| val / urdu / photo | mon_route_c0 | 139 | 12.4 | 11.3 | 35.3 | 0.110 | 20.1 |
| val / urdu / photo | mon_route_c1 | 139 | 12.4 | 11.3 | 35.3 | 0.110 | 20.1 |
| val / urdu / photo | mon_route_c5 | 139 | 12.4 | 11.3 | 35.3 | 0.110 | 20.1 |
| val / urdu / photo | original_gold | 139 | 25.3 | 22.9 | 66.1 | 0.241 | 3.6 |
| val / urdu / scan | mon_route_c0 | 47 | 3.6 | 3.4 | 13.4 | 0.039 | 42.6 |
| val / urdu / scan | mon_route_c1 | 47 | 3.6 | 3.4 | 13.4 | 0.039 | 42.6 |
| val / urdu / scan | mon_route_c5 | 47 | 3.6 | 3.4 | 13.4 | 0.039 | 42.6 |
| val / urdu / scan | original_gold | 47 | 18.2 | 14.5 | 68.0 | 0.184 | 8.5 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| val / digits_only | mon_route_c0 | 56 | 245 | 4.4 | 4.1 | 29.8 | 22.4 | 7.3 | 0.0 |
| val / digits_only | mon_route_c1 | 56 | 245 | 4.4 | 3.9 | 48.2 | 27.8 | 15.9 | 4.5 |
| val / digits_only | mon_route_c5 | 56 | 245 | 4.4 | 4.3 | 34.3 | 26.5 | 4.9 | 2.9 |
| val / digits_only | original_gold | 56 | 245 | 4.4 | 4.6 | 38.8 | 26.5 | 3.3 | 9.0 |
| val / latin_only | mon_route_c0 | 3 | 100 | 33.3 | 18.3 | 84.0 | 39.0 | 45.0 | 0.0 |
| val / latin_only | mon_route_c1 | 3 | 100 | 33.3 | 26.3 | 21.0 | 0.0 | 21.0 | 0.0 |
| val / latin_only | mon_route_c5 | 3 | 100 | 33.3 | 26.7 | 20.0 | 0.0 | 20.0 | 0.0 |
| val / latin_only | original_gold | 3 | 100 | 33.3 | 33.7 | 1.0 | 0.0 | 0.0 | 1.0 |
| val / urdu+digits | mon_route_c0 | 83 | 6081 | 73.3 | 70.4 | 9.0 | 2.8 | 5.1 | 1.1 |
| val / urdu+digits | mon_route_c1 | 83 | 6081 | 73.3 | 70.4 | 9.0 | 2.8 | 5.1 | 1.1 |
| val / urdu+digits | mon_route_c5 | 83 | 6081 | 73.3 | 70.4 | 9.0 | 2.8 | 5.1 | 1.1 |
| val / urdu+digits | original_gold | 83 | 6081 | 73.3 | 70.3 | 19.0 | 8.2 | 7.4 | 3.4 |
| val / urdu+latin | mon_route_c0 | 24 | 2621 | 109.2 | 102.7 | 12.1 | 4.9 | 6.6 | 0.6 |
| val / urdu+latin | mon_route_c1 | 24 | 2621 | 109.2 | 102.7 | 12.1 | 4.9 | 6.6 | 0.6 |
| val / urdu+latin | mon_route_c5 | 24 | 2621 | 109.2 | 102.7 | 12.1 | 4.9 | 6.6 | 0.6 |
| val / urdu+latin | original_gold | 24 | 2621 | 109.2 | 106.5 | 27.3 | 13.9 | 7.9 | 5.5 |
| val / urdu_only | mon_route_c0 | 91 | 4463 | 49.0 | 47.0 | 11.6 | 5.4 | 5.2 | 0.9 |
| val / urdu_only | mon_route_c1 | 91 | 4463 | 49.0 | 47.0 | 11.6 | 5.4 | 5.2 | 0.9 |
| val / urdu_only | mon_route_c5 | 91 | 4463 | 49.0 | 47.0 | 11.6 | 5.4 | 5.2 | 0.9 |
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

### Top character confusions on Urdu lines: mon_route_c5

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

### Top confusions on digit / Latin characters: mon_route_c5

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 1 | ∅ | 8 |
| 0 | ∅ | 7 |
| w | ∅ | 7 |
| n | ∅ | 6 |
| a | ∅ | 6 |
| o | ∅ | 5 |
| i | ∅ | 5 |
| 2 | 0 | 5 |
| 2 | ∅ | 5 |
| t | ∅ | 4 |
| s | ∅ | 4 |
| l | ∅ | 4 |
| 4 | ∅ | 4 |
| e | ∅ | 4 |
| 3 | 5 | 3 |
| c | ∅ | 3 |
| j | ∅ | 3 |
| 0 | 2 | 3 |
| 5 | ∅ | 3 |
| 5 | / | 3 |

### Worst 15 lines: mon_route_c5

| CER | crop | gold | pred |
|---|---|---|---|
| 1.33 | lines/AJK_0102_p01_L55.png | 14۔ | BRT} |
| 1.00 | lines/AJK_0121_p01_L07.png | 01-08-25 | / |
| 1.00 | lines/AJK_0102_p01_L01.png | 43 | 55 |
| 0.95 | lines/AJK_0102_p01_L03.png | D/siraj/notification | i |
| 0.90 | lines/AJK_0102_p01_L12.png | 15-10-2025 | AR AO00K |
| 0.88 | lines/AJK_0144_p01_L10.png | 21/04/25 | گ5ہ//کو |
| 0.80 | lines/AJK_0102_p01_L22.png | 31-10-2025 | LO AL102008 |
| 0.78 | lines/AJK_0102_p01_L26.png | 19/9/2025 | کد/////01 |
| 0.76 | lines/AJK_0102_p01_L11.png | دفتر بورڈ میں موصول ہونے کی آخری تاریخ | بازاناں حبلوٹ گلی اخاان |
| 0.69 | lines/AJK_0102_p01_L14.png | تک 30-09-2025 | 33-0.-20255 تا |
| 0.62 | lines/AJK_0116_p02_L01.png | 10 داخلہ فارم کا پرنٹ/ ہارڈ کاپیز اسی وقت نکالی جائے جب کسی امیدوار کے کوائف/ مضمون یا تبدیلی گروپ کے تمام کالم مکمل فیڈ ہو چکے ہوں۔ اگر داخلہ فارم کا پرنٹ بورڈ کو بھیج دیا گیا ہو اور بعد میں گروپ/ مضامین کی تبدیلی کرنی ہو تو دوبارہ داخلہ فارم کے ہمراہ تبدیلی گروپ/ مضمون کا چالان بھیجنا ضروری ہوگا بصورت دیگر غلطی کی تمام تر ذمہ داری ادارہ/ طالب علم کی ہوگی کسی بھی قسم کا مینوئل فارم پر پین/ مارکر کا | 10 راعلہ قارہ کایرنت / یارہ کا پیز اسی دقت نکالی جائے ہ کمی امیدہ ارکے کوائل /مضمون یاجدیل کروب کے تمام کالمکل فیڈ ہو چکے ہوں ۔ اگرد اعلہ فار کا پرنٹ بورا کا نی دیا کیاہو اور بعدمیں گروب0 |
| 0.56 | lines/AJK_0102_p01_L40.png | انچارج سکیورٹی آفیسر صاحب بورڈ ہذا | اع باسکانیسر صاحب ااہذا |
| 0.56 | lines/AJK_0116_p02_L26.png | (محمد مسعود چوہدری) 13-8-25 | (نکد مسود پوعد ری ) |
| 0.50 | lines/AJK_0478_p01_L32.png | 9۔ | 9- |
| 0.50 | lines/AJK_0478_p01_L30.png | 8۔ | 8- |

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
