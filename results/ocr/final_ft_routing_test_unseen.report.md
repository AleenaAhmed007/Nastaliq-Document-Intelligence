# OCR evaluation

Systems: final_finetuned_test_unseen, final_ft_c1_test_unseen, final_ft_c5_test_unseen, original_gold  
Reference: human-verified text (data/annotations/verified_lines.tsv): 4399 usable lines, 64 excluded/illegible  
Lines scored: 818 (crops present in every prediction file, minus 0 with an empty reference)  
Line accounting: 818 lines in every prediction file = 818 scored + 0 empty reference + 0 suspect reference (excluded by heuristic, awaiting human correction)  
CER / WER = total edits (S+D+I) / total reference characters / words over all lines (micro); NED = mean of per-line edit / max(len(ref), len(pred)); can exceed 100% when the OCR inserts text  
Normalisation: full (see eval_ocr.py docstring)

### Review coverage (every line of the split is accounted for)

| split | lines | gold_ok | utrnet_ok | corrected | exclude | illegible | conflict | unreviewed | scored here |
|---|---|---|---|---|---|---|---|---|---|
| test_unseen | 823 | 331 | 115 | 377 | 0 | 0 | 0 | 0 | 818 |

`original_gold` row = the original annotation scored against the verified text (annotation error rate, Evaluation A). Other rows = OCR error rate (Evaluation B).

### Overall

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| all | final_finetuned_test_unseen | 818 | 12.9 | 11.5 | 30.1 | 0.103 | 42.7 |
| all | final_ft_c1_test_unseen | 818 | 12.3 | 10.7 | 30.1 | 0.090 | 44.3 |
| all | final_ft_c5_test_unseen | 818 | 12.3 | 10.8 | 29.8 | 0.092 | 43.6 |
| all | original_gold | 818 | 9.6 | 8.3 | 29.0 | 0.073 | 42.2 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen | final_finetuned_test_unseen | 818 | 12.9 | 11.5 | 30.1 | 0.103 | 42.7 |
| test_unseen | final_ft_c1_test_unseen | 818 | 12.3 | 10.7 | 30.1 | 0.090 | 44.3 |
| test_unseen | final_ft_c5_test_unseen | 818 | 12.3 | 10.8 | 29.8 | 0.092 | 43.6 |
| test_unseen | original_gold | 818 | 9.6 | 8.3 | 29.0 | 0.073 | 42.2 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / digital | final_finetuned_test_unseen | 818 | 12.9 | 11.5 | 30.1 | 0.103 | 42.7 |
| test_unseen / digital | final_ft_c1_test_unseen | 818 | 12.3 | 10.7 | 30.1 | 0.090 | 44.3 |
| test_unseen / digital | final_ft_c5_test_unseen | 818 | 12.3 | 10.8 | 29.8 | 0.092 | 43.6 |
| test_unseen / digital | original_gold | 818 | 9.6 | 8.3 | 29.0 | 0.073 | 42.2 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / num_latin | final_finetuned_test_unseen | 113 | 55.5 | 55.3 | 50.8 | 0.252 | 60.2 |
| test_unseen / num_latin | final_ft_c1_test_unseen | 113 | 10.7 | 10.0 | 32.3 | 0.140 | 71.7 |
| test_unseen / num_latin | final_ft_c5_test_unseen | 113 | 26.2 | 25.8 | 37.1 | 0.174 | 67.3 |
| test_unseen / num_latin | original_gold | 113 | 5.0 | 5.1 | 8.9 | 0.012 | 94.7 |
| test_unseen / urdu | final_finetuned_test_unseen | 705 | 12.0 | 10.4 | 29.7 | 0.079 | 39.9 |
| test_unseen / urdu | final_ft_c1_test_unseen | 705 | 12.3 | 10.7 | 30.1 | 0.082 | 39.9 |
| test_unseen / urdu | final_ft_c5_test_unseen | 705 | 12.0 | 10.4 | 29.7 | 0.079 | 39.9 |
| test_unseen / urdu | original_gold | 705 | 9.7 | 8.4 | 29.4 | 0.083 | 33.8 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / digits_only | final_finetuned_test_unseen | 99 | 40.8 | 40.4 | 38.9 | 0.193 | 66.7 |
| test_unseen / digits_only | final_ft_c1_test_unseen | 99 | 14.4 | 13.5 | 31.5 | 0.140 | 73.7 |
| test_unseen / digits_only | final_ft_c5_test_unseen | 99 | 40.8 | 40.4 | 38.9 | 0.193 | 66.7 |
| test_unseen / digits_only | original_gold | 99 | 6.1 | 6.2 | 8.3 | 0.010 | 96.0 |
| test_unseen / latin_only | final_finetuned_test_unseen | 13 | 80.0 | 79.8 | 133.3 | 0.696 | 15.4 |
| test_unseen / latin_only | final_ft_c1_test_unseen | 13 | 4.2 | 4.2 | 33.3 | 0.125 | 61.5 |
| test_unseen / latin_only | final_ft_c5_test_unseen | 13 | 2.1 | 2.1 | 20.0 | 0.016 | 76.9 |
| test_unseen / latin_only | original_gold | 13 | 3.3 | 3.4 | 13.3 | 0.023 | 84.6 |
| test_unseen / other | final_finetuned_test_unseen | 1 | 33.3 | 33.3 | 100.0 | 0.333 | 0.0 |
| test_unseen / other | final_ft_c1_test_unseen | 1 | 33.3 | 33.3 | 100.0 | 0.333 | 0.0 |
| test_unseen / other | final_ft_c5_test_unseen | 1 | 33.3 | 33.3 | 100.0 | 0.333 | 0.0 |
| test_unseen / other | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| test_unseen / urdu+digits | final_finetuned_test_unseen | 67 | 12.8 | 10.6 | 37.6 | 0.152 | 1.5 |
| test_unseen / urdu+digits | final_ft_c1_test_unseen | 67 | 12.9 | 10.7 | 37.6 | 0.156 | 1.5 |
| test_unseen / urdu+digits | final_ft_c5_test_unseen | 67 | 12.8 | 10.6 | 37.6 | 0.152 | 1.5 |
| test_unseen / urdu+digits | original_gold | 67 | 9.9 | 7.9 | 29.1 | 0.140 | 13.4 |
| test_unseen / urdu+latin | final_finetuned_test_unseen | 174 | 22.3 | 21.6 | 40.0 | 0.171 | 10.3 |
| test_unseen / urdu+latin | final_ft_c1_test_unseen | 174 | 23.1 | 22.2 | 41.1 | 0.182 | 10.3 |
| test_unseen / urdu+latin | final_ft_c5_test_unseen | 174 | 22.3 | 21.6 | 40.0 | 0.171 | 10.3 |
| test_unseen / urdu+latin | original_gold | 174 | 15.6 | 15.1 | 32.1 | 0.100 | 31.6 |
| test_unseen / urdu_only | final_finetuned_test_unseen | 464 | 4.0 | 2.0 | 20.1 | 0.034 | 56.5 |
| test_unseen / urdu_only | final_ft_c1_test_unseen | 464 | 4.0 | 2.0 | 20.1 | 0.034 | 56.5 |
| test_unseen / urdu_only | final_ft_c5_test_unseen | 464 | 4.0 | 2.0 | 20.1 | 0.034 | 56.5 |
| test_unseen / urdu_only | original_gold | 464 | 5.2 | 3.4 | 27.3 | 0.068 | 37.5 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / 12.5-25 | final_finetuned_test_unseen | 143 | 9.2 | 7.9 | 27.7 | 0.099 | 9.1 |
| test_unseen / 12.5-25 | final_ft_c1_test_unseen | 143 | 9.8 | 8.3 | 28.6 | 0.109 | 9.1 |
| test_unseen / 12.5-25 | final_ft_c5_test_unseen | 143 | 9.2 | 7.9 | 27.7 | 0.099 | 9.1 |
| test_unseen / 12.5-25 | original_gold | 143 | 7.7 | 6.1 | 27.2 | 0.078 | 16.1 |
| test_unseen / <=12.5 | final_finetuned_test_unseen | 665 | 15.1 | 13.5 | 32.0 | 0.102 | 50.5 |
| test_unseen / <=12.5 | final_ft_c1_test_unseen | 665 | 14.0 | 12.1 | 31.6 | 0.086 | 52.5 |
| test_unseen / <=12.5 | final_ft_c5_test_unseen | 665 | 14.1 | 12.4 | 31.5 | 0.089 | 51.7 |
| test_unseen / <=12.5 | original_gold | 665 | 10.9 | 9.6 | 30.4 | 0.072 | 48.1 |
| test_unseen / >25 | final_finetuned_test_unseen | 10 | 13.0 | 14.3 | 19.8 | 0.188 | 0.0 |
| test_unseen / >25 | final_ft_c1_test_unseen | 10 | 9.0 | 9.4 | 18.8 | 0.112 | 0.0 |
| test_unseen / >25 | final_ft_c5_test_unseen | 10 | 13.0 | 14.3 | 19.8 | 0.188 | 0.0 |
| test_unseen / >25 | original_gold | 10 | 7.7 | 7.4 | 19.3 | 0.085 | 20.0 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / num_latin / <=12.5 | final_finetuned_test_unseen | 111 | 54.6 | 54.4 | 46.0 | 0.246 | 61.3 |
| test_unseen / num_latin / <=12.5 | final_ft_c1_test_unseen | 111 | 8.2 | 8.2 | 27.4 | 0.139 | 73.0 |
| test_unseen / num_latin / <=12.5 | final_ft_c5_test_unseen | 111 | 18.9 | 19.0 | 31.0 | 0.167 | 68.5 |
| test_unseen / num_latin / <=12.5 | original_gold | 111 | 3.1 | 3.1 | 4.4 | 0.010 | 95.5 |
| test_unseen / num_latin / >25 | final_finetuned_test_unseen | 2 | 59.6 | 60.0 | 100.0 | 0.579 | 0.0 |
| test_unseen / num_latin / >25 | final_ft_c1_test_unseen | 2 | 21.9 | 19.0 | 81.8 | 0.200 | 0.0 |
| test_unseen / num_latin / >25 | final_ft_c5_test_unseen | 2 | 59.6 | 60.0 | 100.0 | 0.579 | 0.0 |
| test_unseen / num_latin / >25 | original_gold | 2 | 14.0 | 15.2 | 54.5 | 0.123 | 50.0 |
| test_unseen / urdu / 12.5-25 | final_finetuned_test_unseen | 143 | 9.2 | 7.9 | 27.7 | 0.099 | 9.1 |
| test_unseen / urdu / 12.5-25 | final_ft_c1_test_unseen | 143 | 9.8 | 8.3 | 28.6 | 0.109 | 9.1 |
| test_unseen / urdu / 12.5-25 | final_ft_c5_test_unseen | 143 | 9.2 | 7.9 | 27.7 | 0.099 | 9.1 |
| test_unseen / urdu / 12.5-25 | original_gold | 143 | 7.7 | 6.1 | 27.2 | 0.078 | 16.1 |
| test_unseen / urdu / <=12.5 | final_finetuned_test_unseen | 554 | 14.0 | 12.1 | 31.5 | 0.073 | 48.4 |
| test_unseen / urdu / <=12.5 | final_ft_c1_test_unseen | 554 | 14.1 | 12.3 | 31.7 | 0.075 | 48.4 |
| test_unseen / urdu / <=12.5 | final_ft_c5_test_unseen | 554 | 14.0 | 12.1 | 31.5 | 0.073 | 48.4 |
| test_unseen / urdu / <=12.5 | original_gold | 554 | 11.1 | 9.9 | 31.2 | 0.084 | 38.6 |
| test_unseen / urdu / >25 | final_finetuned_test_unseen | 8 | 7.4 | 8.0 | 14.9 | 0.090 | 0.0 |
| test_unseen / urdu / >25 | final_ft_c1_test_unseen | 8 | 7.4 | 8.0 | 14.9 | 0.090 | 0.0 |
| test_unseen / urdu / >25 | final_ft_c5_test_unseen | 8 | 7.4 | 8.0 | 14.9 | 0.090 | 0.0 |
| test_unseen / urdu / >25 | original_gold | 8 | 6.9 | 6.4 | 17.1 | 0.075 | 12.5 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| test_unseen / num_latin / digital | final_finetuned_test_unseen | 113 | 55.5 | 55.3 | 50.8 | 0.252 | 60.2 |
| test_unseen / num_latin / digital | final_ft_c1_test_unseen | 113 | 10.7 | 10.0 | 32.3 | 0.140 | 71.7 |
| test_unseen / num_latin / digital | final_ft_c5_test_unseen | 113 | 26.2 | 25.8 | 37.1 | 0.174 | 67.3 |
| test_unseen / num_latin / digital | original_gold | 113 | 5.0 | 5.1 | 8.9 | 0.012 | 94.7 |
| test_unseen / urdu / digital | final_finetuned_test_unseen | 705 | 12.0 | 10.4 | 29.7 | 0.079 | 39.9 |
| test_unseen / urdu / digital | final_ft_c1_test_unseen | 705 | 12.3 | 10.7 | 30.1 | 0.082 | 39.9 |
| test_unseen / urdu / digital | final_ft_c5_test_unseen | 705 | 12.0 | 10.4 | 29.7 | 0.079 | 39.9 |
| test_unseen / urdu / digital | original_gold | 705 | 9.7 | 8.4 | 29.4 | 0.083 | 33.8 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| test_unseen / digits_only | final_finetuned_test_unseen | 99 | 395 | 4.0 | 3.6 | 40.8 | 22.5 | 14.4 | 3.8 |
| test_unseen / digits_only | final_ft_c1_test_unseen | 99 | 395 | 4.0 | 3.9 | 14.4 | 8.9 | 4.1 | 1.5 |
| test_unseen / digits_only | final_ft_c5_test_unseen | 99 | 395 | 4.0 | 3.6 | 40.8 | 22.5 | 14.4 | 3.8 |
| test_unseen / digits_only | original_gold | 99 | 395 | 4.0 | 3.9 | 6.1 | 2.5 | 2.5 | 1.0 |
| test_unseen / latin_only | final_finetuned_test_unseen | 13 | 240 | 18.5 | 12.7 | 80.0 | 48.8 | 31.2 | 0.0 |
| test_unseen / latin_only | final_ft_c1_test_unseen | 13 | 240 | 18.5 | 18.2 | 4.2 | 2.1 | 1.7 | 0.4 |
| test_unseen / latin_only | final_ft_c5_test_unseen | 13 | 240 | 18.5 | 18.5 | 2.1 | 1.7 | 0.0 | 0.4 |
| test_unseen / latin_only | original_gold | 13 | 240 | 18.5 | 19.1 | 3.3 | 0.0 | 0.0 | 3.3 |
| test_unseen / other | final_finetuned_test_unseen | 1 | 3 | 3.0 | 3.0 | 33.3 | 33.3 | 0.0 | 0.0 |
| test_unseen / other | final_ft_c1_test_unseen | 1 | 3 | 3.0 | 3.0 | 33.3 | 33.3 | 0.0 | 0.0 |
| test_unseen / other | final_ft_c5_test_unseen | 1 | 3 | 3.0 | 3.0 | 33.3 | 33.3 | 0.0 | 0.0 |
| test_unseen / other | original_gold | 1 | 3 | 3.0 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| test_unseen / urdu+digits | final_finetuned_test_unseen | 67 | 3381 | 50.5 | 46.6 | 12.8 | 4.2 | 8.1 | 0.5 |
| test_unseen / urdu+digits | final_ft_c1_test_unseen | 67 | 3381 | 50.5 | 46.6 | 12.9 | 4.1 | 8.2 | 0.6 |
| test_unseen / urdu+digits | final_ft_c5_test_unseen | 67 | 3381 | 50.5 | 46.6 | 12.8 | 4.2 | 8.1 | 0.5 |
| test_unseen / urdu+digits | original_gold | 67 | 3381 | 50.5 | 49.9 | 9.9 | 3.3 | 3.8 | 2.8 |
| test_unseen / urdu+latin | final_finetuned_test_unseen | 174 | 11839 | 68.0 | 57.3 | 22.3 | 5.4 | 16.4 | 0.6 |
| test_unseen / urdu+latin | final_ft_c1_test_unseen | 174 | 11839 | 68.0 | 57.4 | 23.1 | 5.5 | 16.6 | 0.9 |
| test_unseen / urdu+latin | final_ft_c5_test_unseen | 174 | 11839 | 68.0 | 57.3 | 22.3 | 5.4 | 16.4 | 0.6 |
| test_unseen / urdu+latin | original_gold | 174 | 11839 | 68.0 | 67.8 | 15.6 | 8.2 | 3.9 | 3.6 |
| test_unseen / urdu_only | final_finetuned_test_unseen | 464 | 15579 | 33.6 | 33.1 | 4.0 | 0.8 | 2.3 | 0.9 |
| test_unseen / urdu_only | final_ft_c1_test_unseen | 464 | 15579 | 33.6 | 33.1 | 4.0 | 0.8 | 2.3 | 0.9 |
| test_unseen / urdu_only | final_ft_c5_test_unseen | 464 | 15579 | 33.6 | 33.1 | 4.0 | 0.8 | 2.3 | 0.9 |
| test_unseen / urdu_only | original_gold | 464 | 15579 | 33.6 | 33.7 | 5.2 | 2.0 | 1.5 | 1.8 |

### Top character confusions on Urdu lines: final_finetuned_test_unseen

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 755 |
| ∅ |   | 179 |
| ا | ∅ | 134 |
| ی | ∅ | 130 |
| | | ∅ | 104 |
| ن | ∅ | 98 |
| ر | ∅ | 75 |
| 2 | ∅ | 68 |
| ، | ∅ | 66 |
| س | ∅ | 56 |
| I | ∅ | 54 |
| ک | ∅ | 54 |
| ( | ∅ | 53 |
| ) | ∅ | 52 |
| و | ∅ | 50 |
| ل | ∅ | 40 |
| R | ∅ | 37 |
| . | ∅ | 36 |
| ٹ | ∅ | 35 |
| ۔ | - | 33 |

### Top confusions on digit / Latin characters: final_finetuned_test_unseen

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 2 | ∅ | 75 |
| I | ∅ | 57 |
| 1 | ∅ | 53 |
| R | ∅ | 37 |
| 0 | ∅ | 32 |
| 4 | ∅ | 29 |
| 5 | ∅ | 28 |
| 0 | 2 | 23 |
| T | I | 19 |
| 3 | ∅ | 19 |
| 6 | ∅ | 18 |
| C | ∅ | 14 |
| C | I | 14 |
| 9 | 0 | 12 |
| ∅ | ( | 11 |
| I | 9 | 10 |
| P | F | 10 |
| 9 | ∅ | 10 |
| A | 4 | 10 |
| V | 9 | 9 |

### Worst 15 lines: final_finetuned_test_unseen

| CER | crop | gold | pred |
|---|---|---|---|
| 1.00 | lines/FBR_0683_p10_L34.png | ایڈیشنل ڈائریکٹر-II، انٹیلی جنس اینڈ انویسٹی گیشن (IR)، فیصل آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / (I) ایسے تمام افراد یا افراد کے طبقات جو ریجنل ٹیکس آفس سرگودھا کی حدود میں کاروبار کر رہے ہوں۔ |  |
| 1.00 | lines/FBR_0683_p06_L29.png | ایڈیشنل ڈائریکٹر- III، انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / ڈائریکٹر انٹیلی جنس اینڈ انویسٹی گیشن اسلام آباد کی طرف سے ان افراد کے لیے مقرر کیا جائے جن کی تخصیص سیریل نمبر 3 میں |  |
| 1.00 | lines/FBR_0673_p01_L25.png | _2 | 2- |
| 0.90 | lines/FBR_0680_p01_L16.png | [C.No.1(15)Mach/2004] | A4 A AD/220-20 |
| 0.88 | lines/FBR_0675_p01_L11.png | [C.No.6(2)2014-CB-Pt-III] | AAt-22-12(1/6.o |
| 0.87 | lines/FBR_0683_p04_L29.png | 24، 25، 26، 30 اور 45(1) / طبقات جو پشاور اور ایبٹ آباد کے ریجنل ٹیکس آفسز کی حدود میں کاروبار کر رہے ہوں۔ | ع نھیں آالر کی صدددہیں |
| 0.86 | lines/FBR_0684_p01_L15.png | [C.No.3/7-ST-L&P/2018] | IEo. AD/33771/6--00 |
| 0.84 | lines/FBR_0681_p01_L19.png | [C.No.1(1)/2015-CB] | I292/0-00 |
| 0.84 | lines/FBR_0683_p05_L30.png | ایڈیشنل ڈائریکٹر- ہیڈکوارٹرز، انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / ڈائریکٹر جنرل انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد طرف سے پاکستان کی علاقائی | ییل ار کر۔ نیڈ کوار اینہ ی ران ر ن مج (000 کا/ نن |
| 0.83 | lines/FBR_0677_p01_L16.png | [C.No.1(1)2-15-CB] | IRCS212.-. |
| 0.83 | lines/FBR_0678_p01_L15.png | [C.No.1(4)Tar-III/2016] | AAo. AD/012-00 |
| 0.82 | lines/FBR_0673_p01_L26.png | [C.No.3(30)TAR-1/2017] | Ioo A7/28787--01 |
| 0.80 | lines/FBR_0683_p10_L06.png | 46(2) | (422 |
| 0.80 | lines/FBR_0683_p05_L23.png | 45(1) | (45 |
| 0.80 | lines/FBR_0683_p04_L18.png | 45(1) | (45 |

### Top character confusions on Urdu lines: final_ft_c1_test_unseen

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 765 |
| ∅ |   | 192 |
| ا | ∅ | 139 |
| ی | ∅ | 130 |
| | | ∅ | 100 |
| ن | ∅ | 98 |
| 2 | ∅ | 80 |
| ، | ∅ | 78 |
| ر | ∅ | 76 |
| س | ∅ | 56 |
| ک | ∅ | 55 |
| و | ∅ | 54 |
| ( | ∅ | 53 |
| ) | ∅ | 53 |
| I | ∅ | 52 |
| ل | ∅ | 39 |
| R | ∅ | 37 |
| . | ∅ | 36 |
| ٹ | ∅ | 35 |
| 1 | ∅ | 33 |

### Top confusions on digit / Latin characters: final_ft_c1_test_unseen

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 2 | ∅ | 81 |
| I | ∅ | 52 |
| R | ∅ | 37 |
| 1 | ∅ | 33 |
| 0 | ∅ | 31 |
| 4 | ∅ | 24 |
| 5 | ∅ | 23 |
| 3 | ∅ | 21 |
| 6 | ∅ | 19 |
| T | I | 18 |
| 0 | 2 | 13 |
| C | I | 13 |
| I | 9 | 10 |
| P | F | 10 |
| A | 4 | 10 |
| V | 9 | 9 |
| I | 1 | 9 |
| O | ∅ | 9 |
| C | F | 8 |
| P | ∅ | 8 |

### Worst 15 lines: final_ft_c1_test_unseen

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
| 0.90 | lines/FBR_0683_p03_L16.png | 24، 25، 26، 30 اور / Taxpayers Unit(I) اور | ssl Taxpayers Unit(D) / ssl 30 26 25 24 |
| 0.87 | lines/FBR_0683_p04_L29.png | 24، 25، 26، 30 اور 45(1) / طبقات جو پشاور اور ایبٹ آباد کے ریجنل ٹیکس آفسز کی حدود میں کاروبار کر رہے ہوں۔ | ع نھیں آالر کی صدددہیں |
| 0.84 | lines/FBR_0683_p05_L30.png | ایڈیشنل ڈائریکٹر- ہیڈکوارٹرز، انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / ڈائریکٹر جنرل انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد طرف سے پاکستان کی علاقائی | ییل ار کر۔ نیڈ کوار اینہ ی ران ر ن مج (000 کا/ نن |
| 0.82 | lines/FBR_0683_p09_L24.png | 24، 25، 26، 30 اور / Taxpayers Unit لاہور اور | ssl swt Taxpayers Unit / ssf 30 26 25 24 / |
| 0.82 | lines/FBR_0683_p08_L18.png | 24، 25، 26، 30 اور / Taxpayers Unit-I اور II | ITs) Taxpayers Unit-I / 1 30 26 25 24 / |
| 0.80 | lines/FBR_0683_p03_L31.png | 24، 25، 26، 30 اور / Taxpayers Unit لاہور اور | IE) Taxpayers Unit / 1 30 26 25 24 / |

### Top character confusions on Urdu lines: final_ft_c5_test_unseen

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 755 |
| ∅ |   | 179 |
| ا | ∅ | 134 |
| ی | ∅ | 130 |
| | | ∅ | 104 |
| ن | ∅ | 98 |
| ر | ∅ | 75 |
| 2 | ∅ | 68 |
| ، | ∅ | 66 |
| س | ∅ | 56 |
| I | ∅ | 54 |
| ک | ∅ | 54 |
| ( | ∅ | 53 |
| ) | ∅ | 52 |
| و | ∅ | 50 |
| ل | ∅ | 40 |
| R | ∅ | 37 |
| . | ∅ | 36 |
| ٹ | ∅ | 35 |
| ۔ | - | 33 |

### Top confusions on digit / Latin characters: final_ft_c5_test_unseen

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 2 | ∅ | 73 |
| I | ∅ | 54 |
| 1 | ∅ | 45 |
| R | ∅ | 37 |
| 0 | ∅ | 30 |
| 4 | ∅ | 28 |
| 5 | ∅ | 26 |
| 0 | 2 | 22 |
| T | I | 18 |
| 3 | ∅ | 18 |
| 6 | ∅ | 17 |
| C | I | 13 |
| 9 | 0 | 12 |
| ∅ | ( | 11 |
| I | 9 | 10 |
| P | F | 10 |
| 9 | ∅ | 10 |
| A | 4 | 10 |
| V | 9 | 9 |
| I | 1 | 9 |

### Worst 15 lines: final_ft_c5_test_unseen

| CER | crop | gold | pred |
|---|---|---|---|
| 1.00 | lines/FBR_0683_p10_L34.png | ایڈیشنل ڈائریکٹر-II، انٹیلی جنس اینڈ انویسٹی گیشن (IR)، فیصل آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / (I) ایسے تمام افراد یا افراد کے طبقات جو ریجنل ٹیکس آفس سرگودھا کی حدود میں کاروبار کر رہے ہوں۔ |  |
| 1.00 | lines/FBR_0683_p06_L29.png | ایڈیشنل ڈائریکٹر- III، انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / ڈائریکٹر انٹیلی جنس اینڈ انویسٹی گیشن اسلام آباد کی طرف سے ان افراد کے لیے مقرر کیا جائے جن کی تخصیص سیریل نمبر 3 میں |  |
| 1.00 | lines/FBR_0673_p01_L25.png | _2 | 2- |
| 0.87 | lines/FBR_0683_p04_L29.png | 24، 25، 26، 30 اور 45(1) / طبقات جو پشاور اور ایبٹ آباد کے ریجنل ٹیکس آفسز کی حدود میں کاروبار کر رہے ہوں۔ | ع نھیں آالر کی صدددہیں |
| 0.84 | lines/FBR_0683_p05_L30.png | ایڈیشنل ڈائریکٹر- ہیڈکوارٹرز، انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد / ایڈیشنل کمشنر (ان لینڈ ریونیو) / دفعہ 21A، 22، 23، 24، 25، 26، 30 اور 45(1) / ڈائریکٹر جنرل انٹیلی جنس اینڈ انویسٹی گیشن (IR) اسلام آباد طرف سے پاکستان کی علاقائی | ییل ار کر۔ نیڈ کوار اینہ ی ران ر ن مج (000 کا/ نن |
| 0.80 | lines/FBR_0683_p10_L06.png | 46(2) | (422 |
| 0.80 | lines/FBR_0683_p05_L23.png | 45(1) | (45 |
| 0.80 | lines/FBR_0683_p04_L18.png | 45(1) | (45 |
| 0.80 | lines/FBR_0683_p02_L36.png | 45(1) | (45 |
| 0.80 | lines/FBR_0683_p08_L30.png | افراد یا افراد کے طبقات کے لیے مقرر کیا جائے جن کی تخصیص سیریل نمبر 4 میں کی گئی ہے۔ | نزرہ یہاماکے این کی مھی |
| 0.79 | lines/FBR_0683_p07_L31.png | (II) ایسے تمام افراد یا افراد کے طبقات جن کا الگ سے ذکر نہیں کیا گیا اگر وہ ان علاقوں میں رہ | ر ہ یہ کا اہ رنی اریود یسرے |
| 0.77 | lines/FBR_0683_p09_L29.png | طبقات جن کا الگ سے ذکر نہیں کیا گیا اگر وہ ان علاقوں میں رہ رہے ہیں جن کی تخصیص (I) میں | کیا یاہ ار و اک عا جخوں ایایرہ |
| 0.72 | lines/FBR_0683_p02_L40.png | دفعہ 21A، 22، 23، 24، 25، 26، 30 اور / (I) ایسے تمام کیسز جو Large Taxpayers Unit اسلام آباد | وفہ 00-0 ھیےتمام کیسزجو عام آباد |
| 0.66 | lines/FBR_0679_p01_L25.png | د ستخط شدہ(محمد نیر شفیق)سیکریٹری (قانون و طریقہ کار) | یک داری (م نوان وطر یزہ کار) |
| 0.65 | lines/FBR_0681_p01_L14.png | 4005.1090 3906.9020 3812.3900 3506.9110 3403.9910 | 3344.480، 3551.1010، 3888.83000 33-0022000 4880.10100 |

### Top character confusions on Urdu lines: original_gold

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 386 |
| ∅ |   | 315 |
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
| ∅ | ن | 19 |
| پ | ب | 18 |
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
