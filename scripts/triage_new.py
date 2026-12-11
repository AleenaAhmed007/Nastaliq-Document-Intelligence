#!/usr/bin/env python3
"""
triage_new.py: triage ONLY the newly downloaded candidate documents, without touching the existing dataset.

    python scripts/triage_new.py

Why a separate script: triage.py numbers documents by file order and rewrites data/interim/manifest.csv.
Re-running it on a bigger folder would renumber every existing page_id and break the annotations and the
frozen results. This script leaves data/interim/ alone and writes to data/interim_web/.

Leakage rules (no document may be seen on both sides of a split):
  1. SPLIT BY ISSUER, not just by document. All files from one issuer go to one split, because an issuer's
     letterhead and template are themselves a leak. Held-out issuers become split "test_unseen_web".
  2. Near-duplicates (16x16 average hash, Hamming <= 12) of a document ALREADY in data/interim/manifest.csv
     are dropped, so nothing new repeats an existing train / val / test page.
  3. Near-duplicates among the new files form one group; if any member belongs to a held-out issuer the
     whole group goes to the test split.
  4. Anything whose name suggests personal data goes to review_personal_data.csv and is excluded.
Output: data/interim_web/{images/, manifest.csv, review_personal_data.csv, dropped.csv}
"""
import argparse
import csv
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as P                                   # noqa: E402
import triage as T                                  # noqa: E402  (reuses pdf_info / exif_info / ahash)
import pypdfium2 as pdfium                          # noqa: E402
from PIL import Image, ImageOps                     # noqa: E402

# Held-out issuers. Chosen to be non-AJK-like (other regulators, ministries) plus two boards and two
# universities that supply the phone photos, so the held-out set covers scan and photo captures.
TEST_ISSUERS = ("Council of Islamic Ideology", "Pakistan Electronic Media Regulatory Authority",
                "Pakistan Railways", "BISE Dera Ghazi Khan", "Lahore College for Women University",
                "Shaheed Benazir Bhutto University")


def existing_hashes(manifest, cache):
    """(page_id, split, hash) for page 1 of every existing document; hashes cached (manifest.csv has none)."""
    if os.path.exists(cache):
        return [(r["page_id"], r["split"], r["hash"]) for r in csv.DictReader(open(cache, encoding="utf-8"))]
    out = []
    for r in csv.DictReader(open(manifest, encoding="utf-8-sig")):
        if r["page"] == "1":
            out.append((r["page_id"], r["split"], T.ahash(Image.open(r["image"]).convert("RGB"))))
    with open(cache, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["page_id", "split", "hash"])
        w.writerows(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=os.path.join(P.RAW_DOCS, "new_candidates"))
    ap.add_argument("--meta", default=os.path.join(P.RAW_DIR, "candidates_manifest.csv"))
    ap.add_argument("--existing", default=P.PAGE_MANIFEST)
    ap.add_argument("--out", default=os.path.join("data", "interim_web"))
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--max-pages", type=int, default=2)
    ap.add_argument("--hamming", type=int, default=12)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    img_dir = os.path.join(a.out, "images")
    os.makedirs(img_dir, exist_ok=True)
    meta = {r["saved_as"]: r for r in csv.DictReader(open(a.meta, encoding="utf-8")) if r["status"] == "ok"}
    existing = existing_hashes(a.existing, os.path.join(a.out, "existing_hashes.csv"))
    print("new files:", len(meta), "| existing documents to compare against:", len(existing))

    excl_path = os.path.join(a.out, "excluded_pages.csv")      # pages a reviewer removed; never regenerate them
    excluded = {r["page_id"] for r in csv.DictReader(open(excl_path, encoding="utf-8"))} if os.path.exists(excl_path) else set()
    rows, review, dropped = [], [], []
    for k, (saved, m) in enumerate(sorted(meta.items()), 1):
        path = os.path.join(a.input, saved)
        if not os.path.exists(path):                            # raw file moved out after review
            continue
        low = (m["url"] + saved).lower().replace(" ", "")
        if any(w in low for w in T.PERSONAL_WORDS):
            review.append({"file": saved, "issuer": m["issuer"], "reason": "name suggests personal data"})
            continue
        doc_id = "WEB_%04d" % k
        try:
            if saved.lower().endswith(".pdf"):
                prod, pyear, n_urdu = T.pdf_info(path)
                pdf = pdfium.PdfDocument(path)
                pages = [pdf[i].render(scale=a.dpi / 72).to_pil() for i in range(min(len(pdf), a.max_pages))]
                hint = (prod + " " + saved).lower()
                digital = n_urdu > 50 and not any(w in hint for w in T.PHONE_WORDS)
            else:
                img = Image.open(path)
                make, _ = T.exif_info(img)
                pages = [ImageOps.exif_transpose(img)]
                prod, digital = make, False
                hint = (make + " " + saved).lower() + (" camera" if make else "")
        except Exception as e:
            dropped.append({"file": saved, "issuer": m["issuer"], "reason": "unreadable: %s" % str(e)[:60]})
            continue
        # capture type: trust the CSV for photos / digital, fall back to triage's rule
        ctype = {"phone photo": "photo", "flatbed scan": "scan", "digital image": "digital",
                 "digital PDF": "digital"}.get(m["capture_type"])
        if ctype is None:
            ctype = "digital" if digital else ("photo" if any(w in hint for w in T.PHONE_WORDS + ("camera",)) else "scan")
        for i, im in enumerate(pages, 1):
            im = im.convert("RGB")
            pid = "%s_p%02d" % (doc_id, i)
            if pid in excluded:
                continue
            out = os.path.join(img_dir, pid + ".png")
            im.save(out)
            rows.append({"page_id": pid, "image": out.replace("\\", "/"), "file": saved, "page": i, "doc_id": doc_id,
                         "source": "WEB", "issuer": m["issuer"], "type": ctype, "script_mix": m["script_mix"],
                         "low_res": int(max(im.size) < 1600), "width": im.width, "height": im.height,
                         "year": (m["publish_date"] or "")[:4], "hash": T.ahash(im)})
        if k % 25 == 0:
            print("  %d/%d files" % (k, len(meta)), flush=True)

    # rule 2: drop documents that near-duplicate an existing one
    first = {r["doc_id"]: r for r in rows if r["page"] == 1}
    drop_docs = {}
    for d, r in first.items():
        for pid, sp, h in existing:
            if sum(x != y for x, y in zip(r["hash"], h)) <= a.hamming:
                drop_docs[d] = "near-duplicate of existing %s (%s)" % (pid, sp)
                break
    for d, why in drop_docs.items():
        dropped.append({"file": first[d]["file"], "issuer": first[d]["issuer"], "reason": why})
    rows = [r for r in rows if r["doc_id"] not in drop_docs]
    first = {d: r for d, r in first.items() if d not in drop_docs}

    # rule 3: group near-duplicates among the new files
    group, reps = {}, []
    for d, r in first.items():
        for rd, rh in reps:
            if sum(x != y for x, y in zip(r["hash"], rh)) <= a.hamming:
                group[d] = group[rd]
                break
        else:
            reps.append((d, r["hash"]))
            group[d] = d
    for r in rows:
        r["group"] = group[r["doc_id"]]

    # rule 1: issuer-level split; rule 3: a group touching a held-out issuer is wholly test
    held = lambda iss: any(iss.startswith(t) for t in TEST_ISSUERS)
    test_groups = {r["group"] for r in rows if held(r["issuer"])}
    for r in rows:
        r["split"] = "test_unseen_web" if r["group"] in test_groups else "train"
        r["annotate"] = int(r["split"] != "train")

    cols = ["page_id", "image", "file", "page", "doc_id", "group", "source", "issuer", "type", "script_mix",
            "low_res", "width", "height", "year", "split", "annotate", "hash"]
    for name, data, c in (("manifest.csv", rows, cols), ("review_personal_data.csv", review, ["file", "issuer", "reason"]),
                          ("dropped.csv", dropped, ["file", "issuer", "reason"])):
        with open(os.path.join(a.out, name), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=c, extrasaction="ignore")
            w.writeheader()
            w.writerows(data)

    # ---- self-checks: fail loudly if anything leaks ----
    spl_by_group, spl_by_issuer = defaultdict(set), defaultdict(set)
    for r in rows:
        spl_by_group[r["group"]].add(r["split"])
        spl_by_issuer[r["issuer"]].add(r["split"])
    bad_g = [g for g, s in spl_by_group.items() if len(s) > 1]
    bad_i = [i for i, s in spl_by_issuer.items() if len(s) > 1]
    cross = 0
    tr = [r for r in first.values() if r["doc_id"] in {x["doc_id"] for x in rows if x["split"] == "train"}]
    te = [r for r in first.values() if r["doc_id"] in {x["doc_id"] for x in rows if x["split"] != "train"}]
    for x in tr:
        for y in te:
            if sum(p != q for p, q in zip(x["hash"], y["hash"])) <= a.hamming:
                cross += 1
    print("\npages:", len(rows), "| documents:", len(first), "| dropped:", len(dropped), "| personal-data review:", len(review))
    for s in ("train", "test_unseen_web"):
        rs = [r for r in rows if r["split"] == s]
        print("  %-16s pages %3d | issuers %2d | %s | low_res %d" % (
            s, len(rs), len({r["issuer"] for r in rs}), dict(Counter(r["type"] for r in rs)), sum(r["low_res"] for r in rs)))
    print("CHECK groups split across sets:", len(bad_g), "| issuers split across sets:", len(bad_i),
          "| train/test near-duplicate pairs:", cross)
    if bad_g or bad_i or cross:
        sys.exit("LEAKAGE DETECTED")
    print("no leakage found")


if __name__ == "__main__":
    main()
