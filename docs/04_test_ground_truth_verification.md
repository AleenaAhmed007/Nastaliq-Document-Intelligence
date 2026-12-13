# Test Ground-Truth Verification (test and test_unseen)

This document records how the line-level ground truth (the "answer key") for the `test` and
`test_unseen` splits was reviewed, audited and corrected, and how reliable it is now. The same
process was used for `val` earlier (see `PROJECT_DOCUMENTATION.md` §12.5).

## 1. Why the ground truth had to be checked

OCR is scored by comparing a model's output with a reference transcription. The original
reference text (`data/processed/lines.tsv`) came largely from machine transcription and contained
misspelt headers, uncorrected OCR output, foreign-script characters and scanner watermarks. If the
answer key is wrong, a correct OCR reading is marked as an error, and a reading that copies the
same mistake is marked as correct. Reliable test numbers need a verified answer key.

The original text in `lines.tsv` and the OCR prediction files are **never edited**. All corrections
live in the review sheets and are merged into `data/annotations/verified_lines.tsv`.

## 2. Scope

| Split | Source | Lines | Review sheets |
|---|---|---|---|
| `test` | AJK BISE notices (scans and photos) | 2,546 | `data/review/test_review_b1.xlsx` … `b7.xlsx` |
| `test_unseen` | FBR SROs (clean typeset PDFs, an issuer never seen in training) | 823 | `data/review/test_unseen_review_b1.xlsx` … `b3.xlsx` |

185 lines were given to two reviewers (`double_review = yes`) to measure agreement.

Each sheet row shows the line crop, the original text and the UTRNet prediction. The reviewer sets a
status: `gold_ok` (original is right), `utrnet_ok` (UTRNet is right), `corrected` (typed text),
`exclude` (not document text, e.g. a watermark) or `illegible`.

## 3. What was done, step by step

### 3.1 First human review
Every line of all 10 sheets was reviewed by the team (commit `93fb4dc`). The automated checks
passed: all rows had a valid status, and no `corrected` row was a plain copy of the UTRNet output
(the problem that got val batch b4 rejected).

### 3.2 Re-review of b3 and first spot checks
Part of `test_review_b3` was re-reviewed (121 lines). Checking those lines against the crop images
found real mistakes in about 1 in 6: wrong words (`قومی/حائل` where `عملی/حامل` is printed),
a wrong date (`10/09/26` for `09/10/26`), English word order reversed by right-to-left typing
(`Board Other`, `Delete Batch`), and spelling "corrected" away from what is printed.

### 3.3 Conflicts
Four lines where the two reviewers disagreed were resolved against the image in two adjudication
sheets made with the project's own tooling: `data/review/test_adjudication_b1.xlsx` and
`test_unseen_adjudication_b1.xlsx`. The merge lets an adjudication sheet override the two reviews;
the 97.8% agreement figure still comes from the original two reviews.

### 3.4 Random audits
Two random samples, drawn with a fixed seed and excluding already-checked lines, were compared
with the images:

| Audit | Lines | Real errors | Rate |
|---|---|---|---|
| Audit 1 (`gt_audit/audit1_200_lines.tsv`) | 200 | 30 | 15% |
| Audit 2 (`gt_audit/audit2_100_lines.tsv`) | 100 | 20 | 20% |
| Combined | 300 | 50 | **16.7% ± 4%** |

Error rates were highest in test sheets b2, b4, b5 and b7 (about 28%), lower in b1 and b6 (about
15%) and lowest in test_unseen (about 8%). By status, `corrected` and `utrnet_ok` lines were wrong
far more often than `gold_ok` lines. Fixing only the sampled lines did not lower the rate on a new
sample, so the whole set needed a second pass.

### 3.5 Full second pass against the images
All 2,900 lines not yet image-checked were reviewed sheet by sheet, together with automated scans
for patterns that are almost always wrong:

- **Automated scans (whole set):** ISO-order dates (`2025-12-15` instead of the printed
  `15-12-2025`), reversed date ranges, duplicated words or table cells, CamScanner watermarks kept
  as text, Devanagari / Japanese characters, and Arabic letter forms (`ك ي ى` → Urdu `ک ی`).
- **Visual check:** every crop was compared with its text on numbered contact sheets
  (`scripts/make_gt_check_sheets.py`). Corrections were written to JSON fix files and applied to
  the sheets with `scripts/apply_gt_fixes.py`. All fix files are kept in `data/review/gt_fixes/`
  as a record of every change.

**Result: 1,132 lines corrected (about a third of the 3,369).** The main kinds of error fixed:

| Error type | Examples |
|---|---|
| Garbled UTRNet output accepted as correct | `پرلپل سیکرٹری`, `اتحان مانوی`, `2223ء`, `32022096` (printed `09-02-2026`) |
| Wrong letters / words | `رویے` → `روپے`, `خبری` → `خبریں`, `سٹم` → `سسٹم`, `ترارکھل` → `تراڑکھل`, `کشمیرٹائمنر` → `کشمیر ٹائمز` |
| Reversed dates and ranges | `2025-12-15` → `15-12-2025`; `06-07-2026 تا 06-06-2026` → `06-06-2026 تا 06-07-2026` |
| Slashes read as the letter `ا` | `میرپورامظفرآباد` → `میرپور/مظفرآباد`, `بوائزاگرلز` → `بوائز/گرلز` |
| Amounts typed in the wrong order | `2775/-` → `-/2775 روپے` as printed; the KLC amount is `-/2` |
| English words in RTL order | `Board Other` → `Other Board`, `Delete Batch` → `Batch Delete` |
| Table rows merged or jumbled | cells separated with ` | ` in right-to-left order |
| Not document text | 21 more CamScanner watermarks and 3 stray marks set to `exclude` |

### 3.6 Final verification sample
A fresh random sample of 100 lines (70 test, 30 test_unseen; `gt_audit/audit3_final_100_lines.tsv`)
was checked against the images after all fixes:

| Verdict | Lines |
|---|---|
| Exact match | 93 |
| Minor difference (a dot or a space, e.g. `یاوڈر` vs `پاوڈر`) | 6, now fixed |
| Too blurry to judge | 1 |
| **Real errors (wrong word, number or text)** | **0** |

The estimated rate of real errors in the ground truth fell from **16.7% to under about 3%**
(the upper 95% bound for 0 errors in 100 lines). Small spelling-level differences remain possible
in a few percent of lines.

## 4. Current state of the ground truth

`data/annotations/verified_lines.tsv` (4,463 rows):

| Split | Lines | Usable (`gold_ok` / `utrnet_ok` / `corrected`) | Excluded / illegible | Conflicts |
|---|---|---|---|---|
| test + test_unseen | 3,369 | 3,330 | 39 | 0 |
| val (unchanged) | 1,094 | 1,067 | 12 | 15 (open) |

- Agreement between the two reviewers on 185 double-reviewed lines: 97.8%, inter-reviewer CER 0.18%.
- 2,285 of the 3,330 usable test lines differ from the original reference, i.e. the original
  answer key was wrong on most lines.

**Still to confirm by a person:** 14 lines in `data/annotations/gt_audit/needs_human_check.tsv`.
Most are crops that cut across several partial lines, two are rotated page numbers, and four are
in a block of very small print (AJK_0107_p02). Their text was left unchanged rather than guessed.

## 5. Transcription rules applied

- Type exactly what is printed, including the document's own typos (`Bathces`, `اجافی`, `شعبہ شعبہ`).
- Dates, ranges and amounts are typed in reading order as printed (`15-12-2025`, `X تا Y`, `-/2000 روپے`).
- Slashes, list numbers (`1۔` vs `1-`) and punctuation follow the print.
- Table cells crossing column rules are separated with ` | `, right column first.
- Urdu letter forms (`ک ی ہ`), not Arabic ones; no foreign-script characters.
- Watermarks and stray marks are `exclude`; unreadable crops are `illegible`.

## 6. Tools and files

| Item | Purpose |
|---|---|
| `scripts/make_review_sheet.py` | Builds review and adjudication sheets |
| `scripts/merge_review.py` | Sheets → `verified_lines.tsv`, `review_agreement.json`, `review_conflicts.tsv`. **Now keeps rows of splits that are not being merged** (before, merging only the test sheets deleted the val rows). `--replace-all` restores the old behaviour |
| `scripts/make_gt_check_sheets.py` | Numbered contact sheets of crops + index of current text, for checking against images (random sample or chosen crops) |
| `scripts/apply_gt_fixes.py` | Applies JSON fix files to every sheet containing the crop; `--dry-run` |
| `data/review/gt_fixes/*.json` | Every correction made in this verification, in order |
| `data/annotations/gt_audit/` | The three audit samples with verdicts, and the human-check list |

Rebuild the verified file after any sheet change:

```bash
python scripts/merge_review.py data/review/test_review_b*.xlsx data/review/test_unseen_review_b*.xlsx \
    data/review/test_adjudication_b1.xlsx data/review/test_unseen_adjudication_b1.xlsx
```

## 7. What this means for the OCR results

The first scores in `PROJECT_DOCUMENTATION.md` §12.8 (hybrid 23.1% test / 16.4% test_unseen) used the
**unverified** reference. The frozen predictions were re-scored against the verified text without changing the
configuration, excluding the 14 pending lines (`archive/old_utrnet_runs/results_ocr/final_test_verified.report.md`,
`final_test_unseen_verified.report.md`): hybrid **13.8% CER on test (2,493 lines) and 13.8% on test_unseen (823)**.
Command:

```bash
python scripts/eval_ocr.py results/ocr/<final_test_prediction>.tsv --verified results/ocr/verified_lines_excl_pending14.tsv
```

Because the first review accepted garbled UTRNet output on many lines, UTRNet was partly being
scored against its own mistakes. The corrected answer key removes that bias.
