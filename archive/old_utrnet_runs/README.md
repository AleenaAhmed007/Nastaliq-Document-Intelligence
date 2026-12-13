# Archive: early pretrained-UTRNet runs and superseded reports

These files were moved out of `results/ocr/` and `results/single/` on 2026-12-13 to keep the main results folders to the **final** and **fine-tuned**
outputs. Nothing was deleted: every file is here, with its history, and can be moved back or regenerated.
Documentation paths that pointed at these files were updated to the new location.

## What is here and why it is archived

| Folder | Files | What they are | Why archived |
|---|---|---|---|
| `results_ocr/` | `utrnet_large_w400_val*.{tsv,json,report.md}` (raw, `_det`, `_n30`, `_pp`) | first pretrained-UTRNet runs on validation at width 400, including the non-deterministic and 30-line stability checks and the post-processed variant | exploration before the frozen configuration; `utrnet_large_w400_val.tsv` is the output the reviewers saw (see `make_review_sheet.py`) |
| | `utrnet_large_w800_val.tsv`, `utrnet_large_w800_val_n30.*` | width-800 exploratory runs | the deterministic frozen runs (`*_det.tsv`) stay in `results/ocr/` |
| | `compare_engines_val.report.md`, `compare_w400_w800_val_{det,n30}.report.md` | engine and width comparisons used to choose the frozen config | decision record, superseded by the frozen config and the verified reports |
| | `hybrid_utrnet_w{400,800}_tesseract_eng_val.tsv` | rule-A-only hybrid outputs | kept "for comparison" only; the final hybrid is `results/ocr/hybrid_final_*.tsv` |
| | `final_test_unverified.report.md`, `final_test_unseen_unverified.report.md` | first scoring of the frozen run against the original (unverified) text | superseded by verified scoring (hybrid 23.1% / 16.4% CER) |
| | `final_test_verified.report.md`, `final_test_unseen_verified.report.md`, `final_val_verified.report.md` | verified scoring before the V1 and V2 fixes | superseded by the `*_v2.report.md` files in `results/ocr/` |
| | `mon_route_c0.tsv` to `mon_route_c5.tsv` | intermediate routed predictions of the monitor-set experiment | regenerable with `scripts/combine_ocr.py` and `scripts/route_ft_tesseract.py` from `results/ocr/ft_run1_monitor.tsv`; the report stays in `results/ocr/monitor_routing*.report.md` |
| `results_single/` | `AJK_0075_p01/`, `AJK_0075_p01_ft/`, `page/` | one-page OCR tests with the pretrained model and with the first (merged-line) detector | superseded by `results/single/AJK_0075_p01_ft_v2/` |

Line-crop images inside these folders are git-ignored.

## What stays in the main folders (final and fine-tuned)

| Location | Files |
|---|---|
| `results/ocr/` | frozen baseline: `frozen_config.json`, `hybrid_final_{val,test,test_unseen}.tsv`, `utrnet_large_w800_{val,test,test_unseen}_det.*`, `tesseract_*`, `final_*_verified_v2.report.md`; fine-tuned: `final_finetuned_*`, `final_pretrained_*`, `final_ft_*`, `ft_run1_monitor.tsv`, `monitor_routing*.report.md`; `verified_lines_excl_pending14.tsv` |
| `models/utrnet_ft_run1/` | `history.json`, training plot (checkpoints are git-ignored) |
| `results/single/` | `AJK_0075_p01_ft_v2/` (fine-tuned model, improved line detector) |

## Re-running something from the archive

Commands are in the top-level `README.md` and `docs/02_scripts_reference.md`; they already point at these archive paths. Example, the width-400 validation scoring:

```
python scripts/eval_ocr.py archive/old_utrnet_runs/results_ocr/utrnet_large_w400_val_n30.tsv
```
