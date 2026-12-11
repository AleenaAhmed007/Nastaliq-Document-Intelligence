#!/usr/bin/env python3
"""
download_candidates.py: download the best files from urdu_nastaliq_candidates.csv.

    python scripts/download_candidates.py --dry-run          # show the selection only
    python scripts/download_candidates.py                    # select + download

Selection (all public documents; nothing behind a login):
  * script_mix is Urdu only, Urdu + digits or Urdu + English (table-heavy pages are skipped:
    they are poor line-OCR material), page_count <= 2
  * capture_type is flatbed scan, phone photo or digital image (clean digital PDFs are skipped,
    except a few kept for the clean-vs-scan comparison)
  * names that look like personal data (result, slip, roll no, id card ...) are excluded
  * at most --per-issuer files per issuer, so one site cannot dominate; ranked by resolution
Each file is checked against robots.txt, fetched politely (one request per --delay seconds,
generic user agent), verified against the sha256 in the CSV, and logged to
data/raw/candidates_manifest.csv. Nothing is overwritten.
"""
import argparse
import csv
import hashlib
import os
import re
import sys
import time
import urllib.robotparser
from collections import defaultdict
from urllib.parse import urlparse

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_IN = os.path.join(ROOT, "urdu_nastaliq_candidates.csv")
OUT_DIR = os.path.join(ROOT, "data", "raw", "documents", "new_candidates")
MANIFEST = os.path.join(ROOT, "data", "raw", "candidates_manifest.csv")
PII = re.compile(r"result|slip|roll[-_ ]?no|\bnoc\b|certificate|merit|admit|cnic|student[-_ ]?id|id[-_ ]?card|"
                 r"candidate|marks[-_ ]?sheet|dmc", re.I)
UA = "research-dataset-collector/1.0"


def pixels(res):
    m = re.match(r"(\d+)x(\d+)", res or "")
    return int(m.group(1)) * int(m.group(2)) if m else 0


def select(rows, per_issuer, max_digital):
    ok = []
    for r in rows:
        if r["script_mix"] not in ("Urdu only", "Urdu + digits", "Urdu + English"):
            continue
        if int(r["page_count"] or 1) > 2 or PII.search(r["original_filename"] + r["url"]):
            continue
        if r["issuer"].startswith("Federal Board of Revenue"):      # FBR is already the unseen-issuer test set
            continue
        if r["capture_type"] == "digital PDF":
            continue
        ok.append(r)
    # keep a few clean digital PDFs for the clean-vs-scan comparison
    dig = [r for r in rows if r["capture_type"] == "digital PDF" and r["script_mix"] != "tables"
           and not PII.search(r["original_filename"])]
    ok += dig[:max_digital]
    by = defaultdict(list)
    for r in ok:
        by[r["issuer"]].append(r)
    out = []
    for iss, rs in by.items():
        rs.sort(key=lambda r: (r["script_mix"] != "Urdu only", -pixels(r["resolution_px"])))   # Urdu-only first, then sharpest
        out += rs[:per_issuer]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-issuer", type=int, default=20)
    ap.add_argument("--max-digital", type=int, default=6)
    ap.add_argument("--delay", type=float, default=1.0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    rows = list(csv.DictReader(open(CSV_IN, encoding="utf-8-sig")))
    sel = select(rows, a.per_issuer, a.max_digital)
    cnt = defaultdict(int)
    for r in sel:
        cnt[(r["issuer"], r["capture_type"])] += 1
    print("selected %d of %d candidates, %d issuers" % (len(sel), len(rows), len({r['issuer'] for r in sel})))
    for k, v in sorted(cnt.items()):
        print("  %3d  %s | %s" % (v, k[0], k[1]))
    if a.dry_run:
        return

    os.makedirs(OUT_DIR, exist_ok=True)
    done = set()
    if os.path.exists(MANIFEST):
        done = {r["sha256_csv"] for r in csv.DictReader(open(MANIFEST, encoding="utf-8"))}
    new = not os.path.exists(MANIFEST)
    mf = open(MANIFEST, "a", encoding="utf-8", newline="")
    w = csv.writer(mf)
    if new:
        w.writerow(["group_id", "issuer", "url", "saved_as", "format", "capture_type", "script_mix", "publish_date",
                    "sha256_csv", "sha256_file", "hash_match", "bytes", "status"])
    robots, s = {}, requests.Session()
    s.headers["User-Agent"] = UA
    for i, r in enumerate(sel, 1):
        if r["sha256"] in done:
            continue
        host = urlparse(r["url"]).netloc
        if host not in robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                rp.set_url("https://%s/robots.txt" % host); rp.read()
            except Exception:
                rp = None
            robots[host] = rp
        rp = robots[host]
        status, saved, sha, size = "ok", "", "", 0
        if rp is not None and not rp.can_fetch(UA, r["url"]):
            status = "blocked_by_robots"
        else:
            try:
                resp = s.get(r["url"], timeout=60)
                resp.raise_for_status()
                data = resp.content
                sha, size = hashlib.sha256(data).hexdigest(), len(data)
                ext = os.path.splitext(urlparse(r["url"]).path)[1].lower() or "." + r["format"].lower()
                saved = "%s_%s%s" % (r["group_id"], r["sha256"][:8], ext)
                with open(os.path.join(OUT_DIR, saved), "wb") as f:
                    f.write(data)
            except Exception as e:
                status = "error: %s" % str(e)[:80]
            time.sleep(a.delay)
        w.writerow([r["group_id"], r["issuer"], r["url"], saved, r["format"], r["capture_type"], r["script_mix"],
                    r["publish_date"], r["sha256"], sha, int(sha == r["sha256"]), size, status])
        mf.flush()
        print("[%d/%d] %s %s %s" % (i, len(sel), r["group_id"], status, saved), flush=True)
    mf.close()


if __name__ == "__main__":
    main()
