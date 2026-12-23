#!/usr/bin/env python
"""Merge the verdict tables of the review waves of the untranscribed lines into one table per page.

    python scripts/review_merge.py [WAVE_DIR ...]      (default: annotations/review/u_wave1)

Writes annotations/review/verdicts/pNNN.tsv (rows sorted by line and position).  A position
reviewed in two waves is an error: the waves are disjoint by construction.
"""
import csv, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
waves = sys.argv[1:] or [f"{ROOT}/annotations/review/u_wave1"]
out = f"{ROOT}/annotations/review/verdicts"
COLS = ["page", "line", "pos", "reading", "verdict", "better", "note"]
rows, seen = {}, {}
for w in waves:
    for f in sorted(glob.glob(f"{w}/p[0-9][0-9][0-9].tsv")):
        for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"):
            k = (int(r["page"]), int(r["line"]), int(r["pos"]))
            if k in seen:
                sys.exit(f"{k} is in {seen[k]} and in {f}")
            seen[k] = f
            rows.setdefault(k[0], []).append(r)
# verdicts that are set aside because the comparison was made against the wrong reference material
# (annotations/review/void.tsv, with the reason); the row stays, as `unclear` = no verdict
void = {}
vf = f"{ROOT}/annotations/review/void.tsv"
if os.path.exists(vf):
    for r in csv.DictReader(open(vf, encoding="utf-8"), delimiter="\t"):
        void[(int(r["page"]), int(r["line"]), int(r["pos"]))] = r
n_void = 0
for pg, rs in rows.items():
    for r in rs:
        v = void.get((pg, int(r["line"]), int(r["pos"])))
        if v and r["verdict"] == v["first"]:
            r["note"] = f"set aside: {v['reason']}; reader's verdict: {r['verdict']} ({(r.get('note') or '').strip()})"
            r["verdict"], r["better"] = "unclear", ""
            n_void += 1
os.makedirs(out, exist_ok=True)
for f in glob.glob(f"{out}/p[0-9][0-9][0-9].tsv"):
    os.remove(f)
for pg, rs in sorted(rows.items()):
    rs.sort(key=lambda r: (int(r["line"]), int(r["pos"])))
    with open(f"{out}/p{pg:03d}.tsv", "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(COLS) + "\n")
        for r in rs:
            f.write("\t".join((r.get(c) or "").replace("\t", " ").replace("\n", " ").strip() for c in COLS) + "\n")
print(f"{len(seen)} positions on {len(rows)} pages from {len(waves)} waves -> {out}; set aside: {n_void}")
