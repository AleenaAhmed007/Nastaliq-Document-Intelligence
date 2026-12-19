# OCR evaluation

Systems: final_finetuned_test, final_finetuned_test_serialrule, original_gold  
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
| all | final_finetuned_test | 2495 | 9.5 | 8.5 | 30.3 | 0.154 | 26.7 |
| all | final_finetuned_test_serialrule | 2495 | 9.3 | 8.3 | 29.5 | 0.145 | 29.9 |
| all | original_gold | 2495 | 18.0 | 16.1 | 57.0 | 0.164 | 27.9 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test | final_finetuned_test | 2495 | 9.5 | 8.5 | 30.3 | 0.154 | 26.7 |
| test | final_finetuned_test_serialrule | 2495 | 9.3 | 8.3 | 29.5 | 0.145 | 29.9 |
| test | original_gold | 2495 | 18.0 | 16.1 | 57.0 | 0.164 | 27.9 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / photo | final_finetuned_test | 1088 | 6.4 | 5.4 | 25.5 | 0.124 | 25.6 |
| test / photo | final_finetuned_test_serialrule | 1088 | 6.2 | 5.2 | 24.9 | 0.118 | 28.1 |
| test / photo | original_gold | 1088 | 15.1 | 12.8 | 55.6 | 0.162 | 22.2 |
| test / scan | final_finetuned_test | 1407 | 11.9 | 10.9 | 34.0 | 0.178 | 27.6 |
| test / scan | final_finetuned_test_serialrule | 1407 | 11.7 | 10.8 | 33.1 | 0.166 | 31.2 |
| test / scan | original_gold | 1407 | 20.3 | 18.6 | 58.0 | 0.166 | 32.4 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field | final_finetuned_test | 162 | 7.0 | 6.4 | 22.3 | 0.110 | 22.2 |
| test / hw_field | final_finetuned_test_serialrule | 162 | 7.0 | 6.4 | 22.3 | 0.110 | 22.2 |
| test / hw_field | original_gold | 162 | 13.1 | 11.9 | 41.2 | 0.153 | 21.0 |
| test / num_latin | final_finetuned_test | 568 | 51.2 | 49.1 | 77.2 | 0.412 | 31.3 |
| test / num_latin | final_finetuned_test_serialrule | 568 | 50.2 | 48.0 | 71.8 | 0.378 | 38.7 |
| test / num_latin | original_gold | 568 | 5.0 | 5.0 | 14.4 | 0.125 | 81.9 |
| test / urdu | final_finetuned_test | 1765 | 8.2 | 7.0 | 29.4 | 0.076 | 25.6 |
| test / urdu | final_finetuned_test_serialrule | 1765 | 8.1 | 6.9 | 28.7 | 0.073 | 27.7 |
| test / urdu | original_gold | 1765 | 19.0 | 17.0 | 60.3 | 0.178 | 11.2 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / digits_only | final_finetuned_test | 490 | 29.0 | 28.9 | 69.1 | 0.386 | 31.2 |
| test / digits_only | final_finetuned_test_serialrule | 490 | 27.3 | 27.2 | 60.6 | 0.347 | 39.8 |
| test / digits_only | original_gold | 490 | 7.1 | 6.9 | 19.9 | 0.140 | 81.2 |
| test / latin_only | final_finetuned_test | 104 | 78.4 | 76.9 | 87.8 | 0.492 | 38.5 |
| test / latin_only | final_finetuned_test_serialrule | 104 | 78.4 | 76.9 | 87.8 | 0.492 | 38.5 |
| test / latin_only | original_gold | 104 | 1.8 | 1.8 | 5.2 | 0.023 | 88.5 |
| test / urdu+digits | final_finetuned_test | 722 | 7.9 | 6.5 | 31.9 | 0.095 | 6.4 |
| test / urdu+digits | final_finetuned_test_serialrule | 722 | 7.6 | 6.2 | 30.5 | 0.090 | 11.5 |
| test / urdu+digits | original_gold | 722 | 21.1 | 19.3 | 65.0 | 0.216 | 2.5 |
| test / urdu+latin | final_finetuned_test | 285 | 13.6 | 13.5 | 30.8 | 0.122 | 1.1 |
| test / urdu+latin | final_finetuned_test_serialrule | 285 | 13.5 | 13.4 | 30.5 | 0.120 | 1.1 |
| test / urdu+latin | original_gold | 285 | 18.7 | 16.9 | 55.5 | 0.180 | 1.8 |
| test / urdu_only | final_finetuned_test | 894 | 4.0 | 2.5 | 23.3 | 0.046 | 47.4 |
| test / urdu_only | final_finetuned_test_serialrule | 894 | 4.0 | 2.5 | 23.3 | 0.046 | 47.4 |
| test / urdu_only | original_gold | 894 | 15.1 | 13.0 | 53.1 | 0.148 | 20.6 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / 12.5-25 | final_finetuned_test | 621 | 7.2 | 6.0 | 28.1 | 0.089 | 5.6 |
| test / 12.5-25 | final_finetuned_test_serialrule | 621 | 7.2 | 5.9 | 27.7 | 0.088 | 6.1 |
| test / 12.5-25 | original_gold | 621 | 16.7 | 14.6 | 57.1 | 0.163 | 5.5 |
| test / <=12.5 | final_finetuned_test | 1704 | 13.7 | 12.6 | 39.5 | 0.182 | 36.7 |
| test / <=12.5 | final_finetuned_test_serialrule | 1704 | 13.3 | 12.1 | 37.5 | 0.169 | 41.3 |
| test / <=12.5 | original_gold | 1704 | 22.7 | 20.3 | 65.3 | 0.168 | 38.1 |
| test / >25 | final_finetuned_test | 170 | 8.4 | 8.0 | 22.3 | 0.119 | 2.9 |
| test / >25 | final_finetuned_test_serialrule | 170 | 8.4 | 8.0 | 22.3 | 0.119 | 2.4 |
| test / >25 | original_gold | 170 | 13.9 | 12.7 | 44.8 | 0.132 | 7.6 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field / 12.5-25 | final_finetuned_test | 71 | 4.6 | 3.8 | 18.7 | 0.050 | 7.0 |
| test / hw_field / 12.5-25 | final_finetuned_test_serialrule | 71 | 4.6 | 3.7 | 18.7 | 0.050 | 7.0 |
| test / hw_field / 12.5-25 | original_gold | 71 | 10.9 | 9.6 | 38.9 | 0.119 | 5.6 |
| test / hw_field / <=12.5 | final_finetuned_test | 75 | 14.1 | 13.4 | 38.1 | 0.156 | 41.3 |
| test / hw_field / <=12.5 | final_finetuned_test_serialrule | 75 | 14.1 | 13.4 | 38.1 | 0.156 | 41.3 |
| test / hw_field / <=12.5 | original_gold | 75 | 23.8 | 22.2 | 54.1 | 0.191 | 37.3 |
| test / hw_field / >25 | final_finetuned_test | 16 | 9.9 | 9.7 | 23.7 | 0.159 | 0.0 |
| test / hw_field / >25 | final_finetuned_test_serialrule | 16 | 9.9 | 9.7 | 23.7 | 0.159 | 0.0 |
| test / hw_field / >25 | original_gold | 16 | 12.5 | 11.2 | 40.5 | 0.120 | 12.5 |
| test / num_latin / 12.5-25 | final_finetuned_test | 18 | 82.5 | 82.4 | 98.7 | 0.816 | 0.0 |
| test / num_latin / 12.5-25 | final_finetuned_test_serialrule | 18 | 82.5 | 82.4 | 98.7 | 0.816 | 0.0 |
| test / num_latin / 12.5-25 | original_gold | 18 | 0.5 | 0.5 | 2.6 | 0.004 | 94.4 |
| test / num_latin / <=12.5 | final_finetuned_test | 540 | 35.9 | 35.1 | 69.6 | 0.390 | 33.0 |
| test / num_latin / <=12.5 | final_finetuned_test_serialrule | 540 | 34.5 | 33.6 | 62.3 | 0.355 | 40.7 |
| test / num_latin / <=12.5 | original_gold | 540 | 7.1 | 7.0 | 19.0 | 0.131 | 81.1 |
| test / num_latin / >25 | final_finetuned_test | 10 | 85.3 | 83.6 | 100.0 | 0.859 | 0.0 |
| test / num_latin / >25 | final_finetuned_test_serialrule | 10 | 85.3 | 83.6 | 100.0 | 0.859 | 0.0 |
| test / num_latin / >25 | original_gold | 10 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| test / urdu / 12.5-25 | final_finetuned_test | 532 | 6.8 | 5.4 | 28.9 | 0.070 | 5.6 |
| test / urdu / 12.5-25 | final_finetuned_test_serialrule | 532 | 6.7 | 5.3 | 28.5 | 0.068 | 6.2 |
| test / urdu / 12.5-25 | original_gold | 532 | 17.7 | 15.5 | 60.3 | 0.174 | 2.4 |
| test / urdu / <=12.5 | final_finetuned_test | 1089 | 11.9 | 10.5 | 36.8 | 0.081 | 38.3 |
| test / urdu / <=12.5 | final_finetuned_test_serialrule | 1089 | 11.5 | 10.0 | 35.2 | 0.077 | 41.5 |
| test / urdu / <=12.5 | original_gold | 1089 | 23.9 | 21.5 | 70.1 | 0.185 | 16.9 |
| test / urdu / >25 | final_finetuned_test | 144 | 5.9 | 5.3 | 20.0 | 0.063 | 3.5 |
| test / urdu / >25 | final_finetuned_test_serialrule | 144 | 5.9 | 5.3 | 20.0 | 0.063 | 2.8 |
| test / urdu / >25 | original_gold | 144 | 14.4 | 13.2 | 46.4 | 0.143 | 0.7 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test / hw_field / photo | final_finetuned_test | 95 | 5.3 | 4.6 | 19.5 | 0.081 | 22.1 |
| test / hw_field / photo | final_finetuned_test_serialrule | 95 | 5.3 | 4.6 | 19.5 | 0.081 | 22.1 |
| test / hw_field / photo | original_gold | 95 | 12.5 | 11.4 | 41.0 | 0.141 | 18.9 |
| test / hw_field / scan | final_finetuned_test | 67 | 10.0 | 9.5 | 27.8 | 0.150 | 22.4 |
| test / hw_field / scan | final_finetuned_test_serialrule | 67 | 10.0 | 9.4 | 27.6 | 0.149 | 22.4 |
| test / hw_field / scan | original_gold | 67 | 14.3 | 12.8 | 41.6 | 0.169 | 23.9 |
| test / num_latin / photo | final_finetuned_test | 192 | 35.5 | 34.1 | 68.8 | 0.356 | 35.9 |
| test / num_latin / photo | final_finetuned_test_serialrule | 192 | 34.6 | 33.3 | 63.8 | 0.330 | 41.7 |
| test / num_latin / photo | original_gold | 192 | 6.5 | 6.4 | 22.0 | 0.155 | 76.6 |
| test / num_latin / scan | final_finetuned_test | 376 | 58.2 | 56.1 | 80.5 | 0.440 | 29.0 |
| test / num_latin / scan | final_finetuned_test_serialrule | 376 | 57.2 | 54.9 | 75.0 | 0.403 | 37.2 |
| test / num_latin / scan | original_gold | 376 | 4.3 | 4.4 | 11.4 | 0.109 | 84.6 |
| test / urdu / photo | final_finetuned_test | 801 | 5.8 | 4.6 | 25.5 | 0.074 | 23.5 |
| test / urdu / photo | final_finetuned_test_serialrule | 801 | 5.6 | 4.4 | 24.8 | 0.071 | 25.6 |
| test / urdu / photo | original_gold | 801 | 15.7 | 13.2 | 58.9 | 0.166 | 9.5 |
| test / urdu / scan | final_finetuned_test | 964 | 10.0 | 8.8 | 32.2 | 0.077 | 27.4 |
| test / urdu / scan | final_finetuned_test_serialrule | 964 | 9.8 | 8.7 | 31.6 | 0.075 | 29.5 |
| test / urdu / scan | original_gold | 964 | 21.4 | 19.7 | 61.3 | 0.188 | 12.7 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| test / digits_only | final_finetuned_test | 490 | 2498 | 5.1 | 4.9 | 29.0 | 22.9 | 4.6 | 1.5 |
| test / digits_only | final_finetuned_test_serialrule | 490 | 2498 | 5.1 | 4.9 | 27.3 | 21.2 | 4.6 | 1.5 |
| test / digits_only | original_gold | 490 | 2498 | 5.1 | 5.1 | 7.1 | 5.3 | 0.6 | 1.2 |
| test / latin_only | final_finetuned_test | 104 | 2067 | 19.9 | 11.6 | 78.4 | 35.9 | 42.2 | 0.3 |
| test / latin_only | final_finetuned_test_serialrule | 104 | 2067 | 19.9 | 11.6 | 78.4 | 35.9 | 42.2 | 0.3 |
| test / latin_only | original_gold | 104 | 2067 | 19.9 | 19.7 | 1.8 | 0.7 | 1.0 | 0.0 |
| test / urdu+digits | final_finetuned_test | 722 | 52776 | 73.1 | 71.4 | 7.9 | 2.9 | 3.7 | 1.3 |
| test / urdu+digits | final_finetuned_test_serialrule | 722 | 52776 | 73.1 | 71.4 | 7.6 | 2.6 | 3.7 | 1.3 |
| test / urdu+digits | original_gold | 722 | 52776 | 73.1 | 70.6 | 21.1 | 10.3 | 7.1 | 3.7 |
| test / urdu+latin | final_finetuned_test | 285 | 31796 | 111.6 | 104.8 | 13.6 | 5.5 | 7.0 | 1.0 |
| test / urdu+latin | final_finetuned_test_serialrule | 285 | 31796 | 111.6 | 104.8 | 13.5 | 5.4 | 7.0 | 1.0 |
| test / urdu+latin | original_gold | 285 | 31796 | 111.6 | 107.1 | 18.7 | 8.9 | 6.9 | 2.9 |
| test / urdu_only | final_finetuned_test | 894 | 43406 | 48.6 | 48.3 | 4.0 | 1.1 | 1.6 | 1.2 |
| test / urdu_only | final_finetuned_test_serialrule | 894 | 43406 | 48.6 | 48.3 | 4.0 | 1.1 | 1.6 | 1.2 |
| test / urdu_only | original_gold | 894 | 43406 | 48.6 | 47.6 | 15.1 | 7.8 | 4.6 | 2.6 |

### Top character confusions on Urdu lines: final_finetuned_test

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 1267 |
| ∅ |   | 1140 |
| ۔ | - | 237 |
| ا | ∅ | 218 |
| ی | ∅ | 200 |
| ر | ∅ | 177 |
| م | ∅ | 166 |
| و | ∅ | 124 |
| ہ | ∅ | 122 |
| ک | ∅ | 97 |
| ن | ∅ | 96 |
| س | ∅ | 87 |
| . | - | 85 |
| ب | ∅ | 84 |
| ت | ∅ | 81 |
| ل | ∅ | 79 |
| د | ∅ | 77 |
| پ | ∅ | 76 |
| ۔ | ∅ | 71 |
| 0 | ∅ | 69 |

### Top confusions on digit / Latin characters: final_finetuned_test

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| e | ∅ | 102 |
| 0 | ∅ | 101 |
| a | ∅ | 91 |
| 2 | ∅ | 87 |
| 1 | ∅ | 80 |
| n | ∅ | 74 |
| r | ∅ | 64 |
| s | ∅ | 62 |
| t | ∅ | 60 |
| i | ∅ | 59 |
| 1 | 0 | 47 |
| l | ∅ | 47 |
| 2 | - | 47 |
| 0 | 1 | 46 |
| 6 | ∅ | 46 |
| o | ∅ | 46 |
| c | ∅ | 41 |
| 3 | ∅ | 38 |
| d | ∅ | 38 |
| A | ∅ | 37 |

### Worst 15 lines: final_finetuned_test

| CER | crop | gold | pred |
|---|---|---|---|
| 1.50 | lines/AJK_0330_p01_L01.png | 22 | لit |
| 1.50 | lines/AJK_0038_p01_L01.png | 57 | 3ii |
| 1.00 | lines/AJK_0401_p02_L11.png | CHAIRMAN | a |
| 1.00 | lines/AJK_0401_p02_L07.png | NOTIFICATION | oAeop--0A |
| 1.00 | lines/AJK_0401_p02_L01.png | PUNJAB BOARDS COMMITTEE OF CHAIRMEN PBCC ESTD 1971 | eeeeesaoek |
| 1.00 | lines/AJK_0401_p01_L25.png | -8 | 8- |
| 1.00 | lines/AJK_0401_p01_L23.png | _7 | 7- |
| 1.00 | lines/AJK_0401_p01_L21.png | -6 | 6- |
| 1.00 | lines/AJK_0401_p01_L17.png | _3 | 3- |
| 1.00 | lines/AJK_0330_p01_L35.png | -9 | 9- |
| 1.00 | lines/AJK_0330_p01_L33.png | -8 | 8- |
| 1.00 | lines/AJK_0330_p01_L31.png | -7 | 7- |
| 1.00 | lines/AJK_0330_p01_L29.png | -6 | 6- |
| 1.00 | lines/AJK_0330_p01_L19.png | -1 | 1۔ |
| 1.00 | lines/AJK_0330_p01_L12.png | 10.01.23 | - |

### Top character confusions on Urdu lines: final_finetuned_test_serialrule

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 1267 |
| ∅ |   | 1181 |
| ا | ∅ | 219 |
| ی | ∅ | 200 |
| ر | ∅ | 177 |
| م | ∅ | 166 |
| و | ∅ | 124 |
| ہ | ∅ | 122 |
| ک | ∅ | 97 |
| ن | ∅ | 96 |
| - | ۔ | 89 |
| س | ∅ | 87 |
| . | - | 85 |
| ب | ∅ | 84 |
| ت | ∅ | 81 |
| ل | ∅ | 79 |
| د | ∅ | 77 |
| پ | ∅ | 76 |
| ۔ | ∅ | 70 |
| 0 | ∅ | 69 |

### Top confusions on digit / Latin characters: final_finetuned_test_serialrule

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| e | ∅ | 102 |
| 0 | ∅ | 101 |
| a | ∅ | 91 |
| 2 | ∅ | 87 |
| 1 | ∅ | 80 |
| n | ∅ | 74 |
| r | ∅ | 64 |
| s | ∅ | 62 |
| t | ∅ | 60 |
| i | ∅ | 59 |
| 1 | 0 | 47 |
| l | ∅ | 47 |
| 0 | 1 | 46 |
| 6 | ∅ | 46 |
| o | ∅ | 46 |
| c | ∅ | 41 |
| 3 | ∅ | 38 |
| 2 | - | 38 |
| d | ∅ | 38 |
| A | ∅ | 37 |

### Worst 15 lines: final_finetuned_test_serialrule

| CER | crop | gold | pred |
|---|---|---|---|
| 1.50 | lines/AJK_0330_p01_L01.png | 22 | لit |
| 1.50 | lines/AJK_0038_p01_L01.png | 57 | 3ii |
| 1.00 | lines/AJK_0401_p02_L11.png | CHAIRMAN | a |
| 1.00 | lines/AJK_0401_p02_L07.png | NOTIFICATION | oAeop--0A |
| 1.00 | lines/AJK_0401_p02_L01.png | PUNJAB BOARDS COMMITTEE OF CHAIRMEN PBCC ESTD 1971 | eeeeesaoek |
| 1.00 | lines/AJK_0401_p01_L25.png | -8 | 8۔ |
| 1.00 | lines/AJK_0401_p01_L23.png | _7 | 7۔ |
| 1.00 | lines/AJK_0401_p01_L21.png | -6 | 6۔ |
| 1.00 | lines/AJK_0401_p01_L17.png | _3 | 3۔ |
| 1.00 | lines/AJK_0330_p01_L35.png | -9 | 9۔ |
| 1.00 | lines/AJK_0330_p01_L33.png | -8 | 8۔ |
| 1.00 | lines/AJK_0330_p01_L31.png | -7 | 7۔ |
| 1.00 | lines/AJK_0330_p01_L29.png | -6 | 6۔ |
| 1.00 | lines/AJK_0330_p01_L19.png | -1 | 1۔ |
| 1.00 | lines/AJK_0330_p01_L12.png | 10.01.23 | - |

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
