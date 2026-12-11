#!/usr/bin/env python3
"""
serial_dash_rule.py: map a leading serial "N-" to the Urdu full stop "N۔" in a prediction TSV (doc 07, V6).

    python scripts/serial_dash_rule.py in.tsv out.tsv

Numbered lines print the number followed by the Urdu full stop (drawn as a short dash). Models trained on the val labels,
where 85 serial-only lines were typed with an ASCII hyphen, output "5-". The rule rewrites only a hyphen that follows a leading
1-3 digit number and is followed by a space or the end of the line; dates such as 14-02-2021 are untouched.
Chosen from the val labels, not from test results. Reports how many lines changed.
"""
import csv
import re
import sys

PAT = re.compile(r"^(\s*[0-9۰-۹]{1,3})-(?=\s|$)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src, dst = sys.argv[1], sys.argv[2]
    rows = list(csv.reader(open(src, encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE))
    head, body = rows[0], rows[1:]
    k = head.index("pred")
    n = 0
    for r in body:
        new = PAT.sub(lambda m: m.group(1) + "۔", r[k])
        n += new != r[k]
        r[k] = new
    with open(dst, "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(head) + "\n")
        for r in body:
            f.write("\t".join(r) + "\n")
    print("%s: %d of %d lines changed -> %s" % (src, n, len(body), dst))


if __name__ == "__main__":
    main()
