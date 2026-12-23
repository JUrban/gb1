#!/usr/bin/env python
"""Check verdict tables against the templates of the review sheets.

    python scripts/review_check.py SHEET_DIR VERDICT_DIR
For every page folder of SHEET_DIR: is there a verdict table, does it have exactly the rows of
template.tsv, are all verdicts among the allowed ones, does `better` name a different word.
"""
import collections, csv, glob, os, sys

ALLOWED = {"same", "similar", "different", "struck", "formula", "unclear"}
sheets, vdir = sys.argv[1], sys.argv[2]
tot = collections.Counter(); missing = []; bad = 0
for d in sorted(glob.glob(f"{sheets}/p[0-9][0-9][0-9]")):
    pg = os.path.basename(d)
    tpl = list(csv.DictReader(open(f"{d}/template.tsv", encoding="utf-8"), delimiter="\t"))
    f = f"{vdir}/{pg}.tsv"
    if not os.path.exists(f):
        missing.append(pg); continue
    rows = list(csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"))
    key = lambda r: (r.get("page"), r.get("line"), r.get("pos"), (r.get("reading") or "").strip())
    if [key(r) for r in rows] != [key(r) for r in tpl]:
        bad += 1
        print(f"{pg}: rows differ from the template ({len(rows)} vs {len(tpl)})")
    for r in rows:
        v = (r.get("verdict") or "").strip()
        if v not in ALLOWED:
            bad += 1; print(f"{pg} l{r.get('line')} pos {r.get('pos')}: verdict {v!r}")
        if (r.get("better") or "").strip() == (r.get("reading") or "").strip() and v:
            print(f"{pg} l{r.get('line')} pos {r.get('pos')}: better = reading")
        tot[v] += 1
print("verdicts:", dict(tot), " pages without a table:", " ".join(missing) or "none", " problems:", bad)
sys.exit(1 if bad else 0)
