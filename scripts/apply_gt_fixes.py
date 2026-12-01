#!/usr/bin/env python3
"""
apply_gt_fixes.py: write ground-truth corrections from a JSON fix file into the review sheets.

    python scripts/apply_gt_fixes.py data/review/gt_fixes/fix_010_b7.json
    python scripts/apply_gt_fixes.py data/review/gt_fixes/*.json --dry-run

Fix file format, one entry per crop_id:
    "AJK_0274_p02_L48": "full replacement text"          -> status corrected, text replaced
    "AJK_0049_p01_L46": ["sub", "old", "new", "old2", "new2"]
                                                         -> substring edits on the line's current text
                                                            (typed text, or the gold / UTRNet text the
                                                            row's status points to); status corrected
    "AJK_0107_p01_L87": "EXCLUDE" | "ILLEGIBLE"           -> status set, text cleared

Every sheet that contains the crop is updated (double-reviewed lines stay in agreement). The row's
review_date is set to today and a note is appended. Afterwards re-run merge_review.py.
"""
import argparse
import datetime
import glob
import json
import os
import sys

from openpyxl import load_workbook

NOTE = "GT re-check vs crop image"


def sheets():
    return sorted(glob.glob(os.path.join("data", "review", "test_review_b*.xlsx"))
                  + glob.glob(os.path.join("data", "review", "test_unseen_review_b*.xlsx"))
                  + glob.glob(os.path.join("data", "review", "val_review_b*.xlsx")))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("fix_files", nargs="+")
    ap.add_argument("--dry-run", action="store_true", help="report what would change, save nothing")
    args = ap.parse_args()

    fixes = {}
    for p in args.fix_files:
        with open(p, encoding="utf-8") as f:
            fixes.update(json.load(f))
    today = datetime.date.today().isoformat()
    hit = {k: 0 for k in fixes}
    not_found = []
    for path in sheets():
        wb = load_workbook(path)
        ws = wb["review"]
        head = [c.value for c in ws[1]]
        ci = {n: i for i, n in enumerate(head)}
        n = 0
        for row in ws.iter_rows(min_row=2):
            cid = str(row[ci["crop_id"]].value or "")
            if cid not in fixes:
                continue
            spec, st = fixes[cid], row[ci["status"]].value
            if spec in ("EXCLUDE", "ILLEGIBLE"):
                row[ci["status"]].value, row[ci["verified_text"]].value = spec.lower(), None
            elif isinstance(spec, list) and spec and spec[0] == "sub":
                base = {"corrected": row[ci["verified_text"]].value, "gold_ok": row[ci["original_gold"]].value,
                        "utrnet_ok": row[ci["utrnet_pred"]].value}.get(st) or ""
                new = base
                for old, rep in zip(spec[1::2], spec[2::2]):
                    if old not in new:
                        not_found.append((os.path.basename(path), cid, old))
                    new = new.replace(old, rep)
                row[ci["status"]].value, row[ci["verified_text"]].value = "corrected", new
            else:
                row[ci["status"]].value, row[ci["verified_text"]].value = "corrected", spec
            row[ci["review_date"]].value = today
            note = row[ci["notes"]].value or ""
            if NOTE not in note:
                row[ci["notes"]].value = (note + " | " if note else "") + "%s %s" % (NOTE, today)
            hit[cid] += 1
            n += 1
        if n and not args.dry_run:
            wb.save(path)
        wb.close()
        if n:
            print("%-30s %4d rows" % (os.path.basename(path), n))
    missing = [k for k, v in hit.items() if not v]
    print("fixes applied: %d / %d" % (len(fixes) - len(missing), len(fixes)))
    if missing:
        print("crop_id not in any sheet:", missing)
    for s, c, o in not_found:
        print("substring not found (already applied?): %s %s %r" % (s, c, o))


if __name__ == "__main__":
    main()
