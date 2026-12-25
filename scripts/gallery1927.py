#!/usr/bin/env python
"""A reader's gallery that adds labelled outlines of the 1927 notebook to a gallery of 1929/30 outlines.

    scripts/gallery1927.py BASE_GALLERY OUT --ban 13,20,21,90 [--bank data/ms1927/wordbank] [--per-word 4] [--own 2] [--min-row -1.2]

For every spelling up to `--own` crops come from the 1927 word bank (scripts/bank1927.py; rows whose automatic
alignment scores at least --min-row; no crop from a banned manuscript page; the widest-scoring rows first) and the
rest, up to --per-word, from BASE_GALLERY.  Spellings that only one source has keep up to --per-word from it.
The labels of the 1927 crops come from an automatic placement of the transcription on the rows and are not checked
by hand."""
import argparse, collections, json, os, re, shutil

core = lambda t: re.sub(r"[^a-zäöü]", "", t.lower())
ap = argparse.ArgumentParser()
ap.add_argument("base"); ap.add_argument("out"); ap.add_argument("--ban", default="")
ap.add_argument("--bank", default="/project/data/ms1927/wordbank"); ap.add_argument("--per-word", type=int, default=4)
ap.add_argument("--own", type=int, default=2); ap.add_argument("--min-row", type=float, default=-1.2)
a = ap.parse_args()
ban = {int(x) for x in a.ban.split(",") if x}
base = json.load(open(f"{a.base}/index.json", encoding="utf-8"))
own = collections.defaultdict(list)
for l in open(f"{a.bank}/index.jsonl", encoding="utf-8"):
    r = json.loads(l)
    if r["page"] in ban or r["row_score"] < a.min_row or not core(r["tok"]) or "¤" in r["tok"] or r["x1"] - r["x0"] < 8:
        continue
    own[core(r["tok"])].append(r)
shutil.rmtree(a.out, ignore_errors=True); os.makedirs(a.out)
ix, n_own, n_base, new = {}, 0, 0, 0
for w in sorted(set(base) | set(own)):
    mine = sorted(own.get(w, []), key=lambda r: (-r["row_score"], -r["logp_char"]))
    mine = mine[:a.per_word if w not in base else a.own]
    files = []
    for r in mine:
        f = r["id"] + ".png"; shutil.copyfile(f"{a.bank}/img/{f}", f"{a.out}/{f}"); files.append(f)
        assert r["page"] not in ban
    for f in base.get(w, [])[:a.per_word - len(files)]:
        shutil.copyfile(f"{a.base}/{f}", f"{a.out}/{f}"); files.append(f); n_base += 1
    n_own += len(mine); new += w not in base
    ix[w] = files
json.dump(ix, open(f"{a.out}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(f"{len(ix)} spellings ({new} only from 1927), {n_own} crops from 1927 and {n_base} from the base gallery; none from pages {sorted(ban)} -> {a.out}")
