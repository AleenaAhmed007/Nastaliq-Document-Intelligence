# Concepts, Decisions and Lessons Learned

## Glossary

| Term | Meaning |
|---|---|
| **Nastaliq** | Flowing, slanted calligraphic style of Urdu; hard for OCR. |
| **Layout detection** | Finding boxes for page regions (header, body, table, stamp…). Measured by mAP@0.5. |
| **Field extraction** | Reading the four key fields. Measured by Field F1. |
| **Line OCR** | Reading one cropped text line. Measured by CER and WER. |
| **CER / WER** | Character / word error rate = (substitutions + deletions + insertions) / reference length. Lower is better. |
| **Gold** | Human-made reference. **Silver** = machine-made, unchecked (Surya, Gemini). |
| **Split** | train (learn), val (choose settings), test (final score); `test_unseen` = second test from another issuer (FBR). |
| **Frozen config** | Settings fixed before looking at test data. |
| **UTRNet-Large** | Pretrained Urdu line recogniser; non-commercial licence. |
| **Tesseract** | General OCR; weak on Nastaliq, good on digits/English. |
| **Hybrid** | Per line, picks UTRNet or Tesseract by fixed rules. |
| **Adjudication** | A third look at lines where two reviewers disagreed. |

## Decisions and why

| Decision | Reason |
|---|---|
| Split by **document** | Duplicates/pages of one notice in train and test would inflate scores. |
| FBR as **unseen test** | Tests generalisation to another issuer. |
| Exclude personal-data files | Student results/slips are private. |
| No **Surya** as ground truth | It mangled Nastaliq; scoring against a model measures agreement. |
| **Gemini Vision** for 550 pages | Heuristics too crude, manual annotation not feasible; kept separate from gold. |
| Evaluate **pretrained** OCR | Only 601 train lines. |
| **Deterministic** UTRNet | Otherwise runs differ and comparisons mean nothing. |
| Verify **every** val line | Checking only disagreements would favour UTRNet. |
| **Reject batch b4** | Reviewer pasted UTRNet output (316/358), so the model would grade itself. |
| Originals untouched | Gold, raw predictions and reviewer inputs never edited; verified text separate, with dataset hash. |
| Report **two** error rates | Annotation error (gold vs verified) and OCR error (system vs verified). |
| **Freeze** before test | Tuned on verified val only; test run once. |
| Route hybrid on **predictions** | Using the reference would leak the answer. |
| Withdraw list-marker postprocessing | Gain came from matching a flawed convention. |
| Digit groups in **printed order** (`10-12-2021`) | Matches the project's reading-order rule; reversed digits would count as errors. |
| Label hand-fixed Gemini pages **"gemini, hand-corrected"** | Be honest that they are not pure Gemini and not yet human-verified. |
| Rerun Gemini with `--pages` + `--force` | Cache would otherwise return the old wrong result. |
| Avoid `--crops` when only fixing page data | It rewrites `lines.tsv` and 5,407 crops, which would invalidate review-sheet hashes. |

## Lessons learned
1. **Check the answer key before trusting the score.** 80% of original line text needed correction.
2. **Reproducibility needs effort.** Hidden randomness made identical runs differ.
3. **Reviewers can be biased by the model they see**, so UTRNet's verified scores may be slightly optimistic.
4. **Different engines suit different content**; simple, explainable routing beat either alone.
5. **Report numbers with their caveat** (test scores are labelled unverified upper bounds).
6. **Don't mix data quality levels**: 239 gold pages vs 550 machine-labelled when claiming accuracy.
7. **Audit machine annotations visually.** Consistency checks passed on the 3 bad Gemini pages; only looking at the
   previews revealed clipped and merged boxes. Distribution-list boxes were the most common failure.
8. **A matching export is not a correct annotation.** Label Studio, `lines.tsv` and the sheets agreed perfectly, yet
   the underlying text was still unverified.

## Current headline results

| Where | Reference | System | CER |
|---|---|---|---|
| val (1,067 lines) | human-verified | UTRNet-Large w800 | **15.2%** (10.4% Urdu-only) |
| val | human-verified | Final hybrid | **14.5%** |
| val | human-verified | Original gold vs verified | 16.2% |
| test (2,546 lines) | unverified | Final hybrid | 23.1% |
| test_unseen (823 lines) | unverified | Final hybrid | 16.4% |

## Known limitations
- 343 val lines (b4) and 15 reviewer conflicts unverified; agreement measured on only 38 lines.
- Test and test_unseen line text unverified, so those scores are upper bounds.
- Reviewers saw UTRNet's width-400 output.
- 550 of 789 page annotations are machine-generated; the 3 corrected test pages are not yet human-verified.
- 17 FBR pages have no body box (probably later pages of multi-page SROs; unconfirmed).
- 20 test-split dates are written in words and 2 pages store "مورخہ" inside the date text; Field F1 needs a
  normalisation rule.
- Field extraction + Field F1 / projection layout mAP@0.5 are scored in
  `scripts/eval_fields_layout.py` (8 verified val pages; see
  `results/word_ocr/fields_layout_priority4/REPORT.md`). No trained layout detector yet —
  mAP uses OpenCV projection lines vs gold `text_line` boxes.
- UTRNet's licence is non-commercial (CC BY-NC-SA).
