# Data Audit, WER Analysis and Verification List

Date: 2026-12-05. Read with `05_progress_log.md` (rules) and `06_word_annotation_plan.md`.
Aim: make word error rate (WER) as small as possible by getting the words exactly right.

## 1. Where the word errors come from

Source: saved hybrid predictions (`results/ocr/hybrid_final_*.tsv`) against verified text (`verified_lines_excl_pending14.tsv`),
same normalisation as `eval_ocr.py`. Errors are counted on reference words (a reference word is wrong if it is not matched
exactly in the alignment); insertions are not counted, so totals are slightly under the reported WER (test 45.9% here vs
49.6% reported).

| Split | Lines | Words | Word error | Urdu-only words: share of words / wrong / share of all errors |
|---|---|---|---|---|
| val | 1,067 | 11,129 | 51.9% | 91.8% / 49.0% / **86.8%** |
| test | 2,493 | 23,746 | 45.9% | 89.1% / 42.8% / **83.2%** |
| test_unseen | 822 | 6,530 | 34.6% | 86.2% / 28.5% / **70.8%** |

Other word types on test:

| Type | Words | Wrong | Share of all errors |
|---|---|---|---|
| digits / dates | 1,210 (5.1%) | 68.9% | 7.7% |
| English | 700 (2.9%) | 68.4% | 4.4% |
| Urdu + digits in one token | 482 (2.0%) | 69.9% | 3.1% |
| punctuation only | 155 (0.7%) | 94.2% | 1.3% |

**Conclusion: WER is mainly an Urdu word-recognition problem.** 83% of test errors are ordinary Urdu words. English and
digits are individually the worst-read types, but together they cause only about 15% of word errors. Fixing English and
digits is worth doing but cannot bring WER down much on its own.

Vocabulary: the 1,067 verified val lines contain only 1,998 distinct words. 8.8% of test Urdu words are not in that
vocabulary (AJK notices repeat themselves). On `test_unseen` (FBR legal text) 43.6% are not. A word list helps on AJK-style
notices, much less on a new issuer.

## 2. Where we lack

| Gap | Size | Effect |
|---|---|---|
| Real, verified Urdu training lines | about 1,067 (val) | Too few to teach a model new words or Nastaliq shapes; 1,998 distinct words |
| Train-split lines with text | 459, unverified | Cannot be used as labels yet |
| New web documents | 131 pages, no line boxes, no text | No label yet; biggest source of new real data |
| Gemini-annotated pages | 539 | Have field text and layout boxes, no line text |
| Spacing convention | none written | WER counts tokens, so a space in a different place is a word error |
| Word boxes | none | Needed for word-level analysis and training |
| Layout, fields, LLM correction | not started | Required by the course brief |
| Verified text still open | 343 val + 15 conflicts + 14 test | Small, but affects trust in val scores |

**Spacing.** Urdu spacing is inconsistent even among careful reviewers (60.5% of double-reviewed val lines identical, most
differences were spaces or punctuation). If one annotator writes `آزادجموں` and another `آزاد جموں`, that is one word
error against a correct reading. Rule proposed in §4.

## 3. Change of approach

Old order: aligner -> word boxes -> fine-tune. New order, driven by the numbers above:

1. **More real Urdu line data, with checked text.** This is the biggest lever. Ways, in order of effort:
   a. Public printed-Urdu line datasets. UTRSet-Real (about 11k real line images, from the UTRNet authors) is the main
      candidate. **Not yet checked:** availability, size, licence, and whether it overlaps our test documents. Do this
      before relying on it.
   b. Pre-label our own pages (131 new + 459 train lines + the 539 Gemini pages) with the OCR, then a person corrects
      every line against the image. Correcting is much faster than typing, but rule 3 still applies: nothing is trusted
      until a person has looked at the image.
   c. Synthetic lines (already built) for volume, and for digits and English.
2. **Spacing rule and a space-tolerant WER** reported next to strict WER (§4).
3. **Fine-tune TrOCR** on (1) + (2). Target: lower Urdu-word error, which is 83% of the problem.
4. **Word-level correction** (word list + LLM), counted as fixed vs introduced, which the brief requires.
5. **Word boxes** (plan 06) in parallel, for error analysis. They no longer gate fine-tuning.
6. English and digits handled by the same model, as printed, measured separately.

## 4. Rules added today

- **Digits and English stay as printed** (confirmed by the team, 2026-12-05). No conversion in labels.
- **Spacing rule (proposed, needs team sign-off):** put a space where the printed page shows a clear gap between words;
  do not add a space inside a connected word, even if the next word starts with a non-joining letter. When unsure, follow
  the gap in the image, not grammar. Report both **strict WER** and **space-tolerant WER** (compare with spaces removed
  per line, i.e. the existing CER-without-spaces idea at word level, or after re-segmenting by the reference vocabulary).
- **Saved prediction files must be read without quote handling** (`csv.QUOTE_NONE`). Lines containing quote characters are
  otherwise dropped silently (this removed about 700 test lines from the first version of this analysis).

## 5. Verification list for the team

Priority order. Each item says where the file is and what to do. Do these yourselves; do not paste model output in.

| # | What | File | Count | What to do |
|---|---|---|---|---|
| V1 | 14 test lines flagged for a human check | `data/annotations/gt_audit/needs_human_check.tsv` | 14 | **Done 2026-12-05**: 12 excluded, 2 digit fixes; test rescored on 2,495 lines (see log). |
| V2 | Reviewer conflicts on val | `data/review/val_adjudication_b1.xlsx` (`val_adjudication_b1_reviewed.xlsx` also exists) | 15 | **Done 2026-12-06.** The reviewed sheet (reviewer Aleena Ahmed, 2026-11-29) was merged: 14 corrected, 1 illegible; 0 conflicts remain. |
| V3 | Val batch b4 re-review | `data/review/val_rereview_b4_b1.xlsx` | 343 | Check each line against the crop. Do not copy the OCR column. |
| V4 | 4 verified test_unseen lines with no box | `FBR_0682_p01` L12, L13; `FBR_0684_p01` L13, L14 | 4 | Find out why the boxes are missing from `lines.tsv`. |
| V5 | Spacing rule sign-off | `07_data_audit_and_verification_list.md` §4 | 1 | Agree or change the rule. Then check 200 random verified lines for spacing against it. |
| V6 | Train-split lines | none yet | 459 | A review sheet must be built first (will be prepared). |
| V7 | New web pages: line boxes and text | `data/interim_web/` | 131 pages | After pre-labelling, correct every line. |
| V8 | Word boxes | after the aligner run | 100-line gold set, then the low-confidence queue | See plan 06. |
| V9 | Public dataset check | external | 1 | Confirm licence, size and no overlap with test pages before use. |

Rough effort is not estimated here because review speed on your sheets has not been measured; time the first 50 lines of V3 and
use that.

### V6 (new, 2026-12-07): serial numbers `N-` vs `N۔`
In `verified_lines.tsv` the same printed mark (digit + short dash that is the Urdu full stop) is labelled two ways: val has 85 serial-only lines as `N-` (all
`corrected`, typed by hand) and 42 as `N۔`; 60 line-start `N- text` against 100 `N۔ text`; test has 49 `N۔` and 2 `N-`. Proposed rule: a hyphen directly after a leading
number that is followed by a space or the end of the line is the Urdu full stop `۔`; hyphens inside dates (`14-02-2021`) are untouched. Needs one person to look at a
sample of the crops and sign off before the labels change. Affects training, the monitor set and test scoring.
Measured effect as a post-processing rule on the fine-tuned test output (`scripts/serial_dash_rule.py`): 478 of 2,495 test lines changed, WER 30.3% to 29.5%, exact lines 26.7% to 29.9%; FBR: 2 lines, no change.

## 6. Decisions still open
- Sign-off on the spacing rule (V5).
- Whether to use an external public dataset (V9), given the course's data rules.
- Number of annotators and weekly hours, to size V3, V6 and V7.
