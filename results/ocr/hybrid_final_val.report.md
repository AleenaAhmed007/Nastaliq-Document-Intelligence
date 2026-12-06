# OCR evaluation

Systems: hybrid_final_val, original_gold  
Reference: human-verified text (data/annotations/verified_lines.tsv): 4397 usable lines, 66 excluded/illegible  
Lines scored: 1067 (crops present in every prediction file, minus 0 with an empty reference)  
Line accounting: 1067 lines in every prediction file = 1067 scored + 0 empty reference + 0 suspect reference (excluded by heuristic, awaiting human correction)  
CER / WER = total edits (S+D+I) / total reference characters / words over all lines (micro); NED = mean of per-line edit / max(len(ref), len(pred)); can exceed 100% when the OCR inserts text  
Normalisation: full (see eval_ocr.py docstring)

### Review coverage (every line of the split is accounted for)

| split | lines | gold_ok | utrnet_ok | corrected | exclude | illegible | conflict | unreviewed | scored here |
|---|---|---|---|---|---|---|---|---|---|
| val | 1437 | 172 | 74 | 821 | 7 | 5 | 15 | 343 | 1067 |

`original_gold` row = the original annotation scored against the verified text (annotation error rate, Evaluation A). Other rows = OCR error rate (Evaluation B).

### Overall

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| all | hybrid_final_val | 1067 | 14.5 | 11.0 | 53.8 | 0.230 | 18.1 |
| all | original_gold | 1067 | 16.2 | 14.0 | 52.4 | 0.245 | 19.6 |

### By split

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val | hybrid_final_val | 1067 | 14.5 | 11.0 | 53.8 | 0.230 | 18.1 |
| val | original_gold | 1067 | 16.2 | 14.0 | 52.4 | 0.245 | 19.6 |

### By split x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / photo | hybrid_final_val | 711 | 14.0 | 10.3 | 54.5 | 0.204 | 20.5 |
| val / photo | original_gold | 711 | 15.9 | 13.6 | 51.7 | 0.224 | 21.4 |
| val / scan | hybrid_final_val | 356 | 15.6 | 12.6 | 52.4 | 0.281 | 13.2 |
| val / scan | original_gold | 356 | 17.0 | 14.7 | 54.1 | 0.288 | 16.0 |

### By category

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field | hybrid_final_val | 67 | 15.7 | 12.8 | 53.0 | 0.234 | 9.0 |
| val / hw_field | original_gold | 67 | 11.8 | 10.4 | 39.8 | 0.156 | 16.4 |
| val / num_latin | hybrid_final_val | 260 | 39.4 | 38.6 | 73.6 | 0.495 | 30.4 |
| val / num_latin | original_gold | 260 | 22.1 | 22.1 | 49.7 | 0.448 | 48.5 |
| val / urdu | hybrid_final_val | 740 | 13.7 | 10.0 | 53.3 | 0.136 | 14.6 |
| val / urdu | original_gold | 740 | 16.5 | 14.1 | 53.8 | 0.182 | 9.7 |

### By content

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / digits_only | hybrid_final_val | 218 | 40.0 | 38.4 | 81.8 | 0.530 | 28.4 |
| val / digits_only | original_gold | 218 | 30.6 | 30.0 | 63.2 | 0.539 | 39.4 |
| val / latin_only | hybrid_final_val | 51 | 42.3 | 43.1 | 57.0 | 0.355 | 39.2 |
| val / latin_only | original_gold | 51 | 2.5 | 2.4 | 7.6 | 0.020 | 92.2 |
| val / other | hybrid_final_val | 1 | 100.0 | 100.0 | 100.0 | 1.000 | 0.0 |
| val / other | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / urdu+digits | hybrid_final_val | 267 | 14.4 | 10.8 | 54.6 | 0.177 | 2.2 |
| val / urdu+digits | original_gold | 267 | 17.2 | 15.0 | 55.7 | 0.209 | 1.5 |
| val / urdu+latin | hybrid_final_val | 100 | 19.7 | 16.4 | 58.7 | 0.192 | 0.0 |
| val / urdu+latin | original_gold | 100 | 15.2 | 13.1 | 46.3 | 0.161 | 2.0 |
| val / urdu_only | hybrid_final_val | 430 | 10.4 | 6.5 | 49.2 | 0.102 | 24.4 |
| val / urdu_only | original_gold | 430 | 15.6 | 13.0 | 52.8 | 0.165 | 16.0 |

### By aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / 12.5-25 | hybrid_final_val | 276 | 13.4 | 9.7 | 53.4 | 0.141 | 0.7 |
| val / 12.5-25 | original_gold | 276 | 15.6 | 13.2 | 52.2 | 0.158 | 3.6 |
| val / <=12.5 | hybrid_final_val | 712 | 19.6 | 17.1 | 56.0 | 0.277 | 26.7 |
| val / <=12.5 | original_gold | 712 | 23.0 | 20.5 | 65.6 | 0.296 | 27.7 |
| val / >25 | hybrid_final_val | 79 | 10.5 | 5.8 | 52.1 | 0.107 | 1.3 |
| val / >25 | original_gold | 79 | 9.1 | 6.9 | 37.7 | 0.090 | 2.5 |

### By category x aspect

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / 12.5-25 | hybrid_final_val | 38 | 14.6 | 11.5 | 50.9 | 0.155 | 0.0 |
| val / hw_field / 12.5-25 | original_gold | 38 | 10.9 | 9.4 | 38.7 | 0.118 | 2.6 |
| val / hw_field / <=12.5 | hybrid_final_val | 24 | 34.8 | 33.4 | 88.5 | 0.381 | 25.0 |
| val / hw_field / <=12.5 | original_gold | 24 | 25.3 | 22.5 | 75.4 | 0.228 | 41.7 |
| val / hw_field / >25 | hybrid_final_val | 5 | 11.9 | 7.5 | 50.3 | 0.122 | 0.0 |
| val / hw_field / >25 | original_gold | 5 | 9.5 | 8.9 | 32.2 | 0.101 | 0.0 |
| val / num_latin / 12.5-25 | hybrid_final_val | 4 | 48.8 | 50.3 | 76.5 | 0.474 | 0.0 |
| val / num_latin / 12.5-25 | original_gold | 4 | 4.2 | 4.6 | 11.8 | 0.040 | 75.0 |
| val / num_latin / <=12.5 | hybrid_final_val | 255 | 40.0 | 38.6 | 75.7 | 0.497 | 30.6 |
| val / num_latin / <=12.5 | original_gold | 255 | 25.8 | 25.4 | 53.6 | 0.456 | 47.8 |
| val / num_latin / >25 | hybrid_final_val | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / num_latin / >25 | original_gold | 1 | 0.0 | 0.0 | 0.0 | 0.000 | 100.0 |
| val / urdu / 12.5-25 | hybrid_final_val | 234 | 13.0 | 9.1 | 53.8 | 0.133 | 0.9 |
| val / urdu / 12.5-25 | original_gold | 234 | 16.5 | 13.9 | 54.6 | 0.167 | 2.6 |
| val / urdu / <=12.5 | hybrid_final_val | 433 | 17.7 | 14.8 | 53.4 | 0.142 | 24.5 |
| val / urdu / <=12.5 | original_gold | 433 | 22.7 | 20.0 | 66.5 | 0.205 | 15.0 |
| val / urdu / >25 | hybrid_final_val | 73 | 10.4 | 5.7 | 52.4 | 0.108 | 0.0 |
| val / urdu / >25 | original_gold | 73 | 9.1 | 6.8 | 38.2 | 0.090 | 1.4 |

### By category x type

| group | system | lines | CER % | CER_nosp % | WER % | NED | exact % |
|---|---|---|---|---|---|---|---|
| val / hw_field / photo | hybrid_final_val | 51 | 14.8 | 11.7 | 52.2 | 0.219 | 0.0 |
| val / hw_field / photo | original_gold | 51 | 11.5 | 10.2 | 39.2 | 0.147 | 9.8 |
| val / hw_field / scan | hybrid_final_val | 16 | 23.4 | 21.2 | 60.6 | 0.281 | 37.5 |
| val / hw_field / scan | original_gold | 16 | 14.2 | 12.0 | 45.7 | 0.184 | 37.5 |
| val / num_latin / photo | hybrid_final_val | 172 | 35.3 | 34.8 | 65.1 | 0.422 | 37.8 |
| val / num_latin / photo | original_gold | 172 | 16.5 | 16.4 | 41.7 | 0.380 | 56.4 |
| val / num_latin / scan | hybrid_final_val | 88 | 49.9 | 48.3 | 90.6 | 0.637 | 15.9 |
| val / num_latin / scan | original_gold | 88 | 36.5 | 36.5 | 65.6 | 0.581 | 33.0 |
| val / urdu / photo | hybrid_final_val | 488 | 13.3 | 9.3 | 54.5 | 0.125 | 16.6 |
| val / urdu / photo | original_gold | 488 | 16.5 | 14.0 | 53.8 | 0.176 | 10.2 |
| val / urdu / scan | hybrid_final_val | 252 | 14.6 | 11.4 | 51.1 | 0.156 | 10.7 |
| val / urdu / scan | original_gold | 252 | 16.7 | 14.3 | 54.0 | 0.192 | 8.7 |

### Error types by content

S / D / I = substitutions / deletions / insertions as % of reference characters (they add up to CER).

| group | system | lines | ref chars | avg ref len | avg pred len | CER % | S % | D % | I % |
|---|---|---|---|---|---|---|---|---|---|
| val / digits_only | hybrid_final_val | 218 | 949 | 4.4 | 4.1 | 40.0 | 25.4 | 10.4 | 4.2 |
| val / digits_only | original_gold | 218 | 949 | 4.4 | 4.4 | 30.6 | 23.1 | 2.8 | 4.6 |
| val / latin_only | hybrid_final_val | 51 | 485 | 9.5 | 7.9 | 42.3 | 23.9 | 17.7 | 0.6 |
| val / latin_only | original_gold | 51 | 485 | 9.5 | 9.6 | 2.5 | 1.4 | 0.0 | 1.0 |
| val / other | hybrid_final_val | 1 | 2 | 2.0 | 1.0 | 100.0 | 50.0 | 50.0 | 0.0 |
| val / other | original_gold | 1 | 2 | 2.0 | 2.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| val / urdu+digits | hybrid_final_val | 267 | 22347 | 83.7 | 78.5 | 14.4 | 6.2 | 7.2 | 1.0 |
| val / urdu+digits | original_gold | 267 | 22347 | 83.7 | 81.1 | 17.2 | 8.2 | 6.1 | 3.0 |
| val / urdu+latin | hybrid_final_val | 100 | 11953 | 119.5 | 109.1 | 19.7 | 9.1 | 9.7 | 1.0 |
| val / urdu+latin | original_gold | 100 | 11953 | 119.5 | 115.7 | 15.2 | 7.2 | 5.6 | 2.4 |
| val / urdu_only | hybrid_final_val | 430 | 24306 | 56.5 | 53.6 | 10.4 | 3.1 | 6.3 | 1.0 |
| val / urdu_only | original_gold | 430 | 24306 | 56.5 | 54.8 | 15.6 | 7.9 | 5.4 | 2.3 |

### Top character confusions on Urdu lines: hybrid_final_val

ref → pred (∅ = missing / extra)

| ref | pred | count |
|---|---|---|
|   | ∅ | 2084 |
| ∅ |   | 313 |
| ی | ∅ | 145 |
|   | ا | 130 |
| / |   | 130 |
| / | ∅ | 126 |
| ر | ∅ | 117 |
| / | ا | 98 |
| ا | ∅ | 96 |
| م | ∅ | 93 |
| س | ∅ | 91 |
| ہ | ∅ | 66 |
| و | ∅ | 64 |
| - | ۔ | 61 |
| ک | ∅ | 60 |
| و | د | 59 |
| - | ∅ | 58 |
| ن | ∅ | 57 |
| ٹ | ∅ | 51 |
| ب | ∅ | 50 |

### Top confusions on digit / Latin characters: hybrid_final_val

reference digit or Latin letter → pred, plus insertions on digit-only / Latin-only lines

| ref | pred | count |
|---|---|---|
| 0 | ∅ | 55 |
| 0 | 2 | 54 |
| 2 | ∅ | 44 |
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
| c | ∅ | 14 |
| 3 | ∅ | 14 |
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
|   | ∅ | 1157 |
| ∅ |   | 738 |
| ی | ∅ | 171 |
|   | ا | 123 |
| ن | ∅ | 120 |
| م | ∅ | 117 |
| ر | ∅ | 114 |
| / |   | 114 |
| پ | ی | 106 |
| س | ∅ | 105 |
| ہ | ∅ | 103 |
| ا | ∅ | 101 |
| ∅ | ا | 93 |
| ک | ∅ | 93 |
| پ | ب | 92 |
| ٹ | ∅ | 82 |
| ڈ | د | 79 |
| ۔ | ∅ | 79 |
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
| 1 | 2 | 11 |
| w | ∅ | 10 |
| 4 | ∅ | 10 |
| 1 | - | 10 |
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
