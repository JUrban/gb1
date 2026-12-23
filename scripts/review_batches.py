#!/usr/bin/env python
"""Split the review sheets of a folder into batches of whole pages for independent reviewers.

    python scripts/review_batches.py data/review --per 24
prints one line per batch: the pages and the number of sheets.
"""
import glob, os, sys

d = sys.argv[1]
per = int(sys.argv[sys.argv.index("--per") + 1]) if "--per" in sys.argv else 24
pages = sorted((os.path.basename(p), len(glob.glob(f"{p}/l*.png"))) for p in glob.glob(f"{d}/p[0-9][0-9][0-9]"))
batches, cur, n = [], [], 0
for name, k in pages:
    if cur and n + k > per:
        batches.append((cur, n)); cur, n = [], 0
    cur.append(name); n += k
if cur:
    batches.append((cur, n))
for i, (b, n) in enumerate(batches, 1):
    print(f"{i:2d}\t{n}\t{' '.join(b)}")
