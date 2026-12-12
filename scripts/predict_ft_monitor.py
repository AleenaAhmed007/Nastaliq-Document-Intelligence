#!/usr/bin/env python3
"""
predict_ft_monitor.py: predict the 257 held-out monitor lines (20% of val pages) with a fine-tuned UTRNet checkpoint.

    python scripts/predict_ft_monitor.py <pack_dir_with_real/> <checkpoint_dir> <out.tsv>

Same crops, same per-line seeds and same width as the Kaggle runs. The monitor pages are the ones train never saw
(ocr_ctc.real_page_split, seed 3); they are the only val lines that are safe to tune a routing rule on after fine-tuning.
Writes the project's prediction format (crop, page_id, split, type, pred).
"""
import csv
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utrnet_ft as F                                            # noqa: E402
from ocr_ctc import real_page_split                              # noqa: E402


def main():
    pack, ckpt, out = sys.argv[1:4]
    real = os.path.join(pack, "real")
    _, mon_pages = real_page_split(real)
    rows = [r for r in csv.DictReader(open(os.path.join(real, "real.tsv"), encoding="utf-8"), delimiter="\t")
            if r["split"] == "val" and r["page_id"] in mon_pages]
    print("monitor lines:", len(rows), flush=True)
    F.patch_hrnet()
    model, cs, cfg = F.load(ckpt, "best", device="cpu")
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write("crop\tpage_id\tsplit\ttype\tpred\n")
        for k in range(0, len(rows), 16):
            ch = rows[k:k + 16]
            preds = F.predict_paths(model, cs, [os.path.join(real, "img", r["crop"]) for r in ch],
                                    ["lines/" + r["crop"] for r in ch], torch.device("cpu"), 32, cfg.get("imgW", 800), 0)
            for r, p in zip(ch, preds):
                f.write("\t".join(["lines/" + r["crop"], r["page_id"], r["split"], "", p.replace("\t", " ")]) + "\n")
            f.flush()
            print("predicted %d/%d" % (min(k + 16, len(rows)), len(rows)), flush=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
