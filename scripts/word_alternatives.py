"""Where the finished blind reading has another word than the transcription (folds 0-2): was the transcription's
word on offer anywhere?  Counts only (notebook, 26 Dec 2026, "Where the second word could come from").

    GB_NO_1927=1 python scripts/word_alternatives.py [PLACES.json]

Sources of a second word that are counted: the recogniser's alternatives for the word (the `confusion` lists of
data/cv/a1_lmb), the twenty best readings of the row, and the pairs (word read, true word) of the two other folds.
The lines about cuttings need the galleries of a word test (data/scholar/W1/gallery_f1, _f2) and are left out
without them.  PLACES.json, if given, gets every compared word with its alternatives (it holds the transcription's
words of fold pages: keep it out of any reader's folder)."""
import sys, re, json, collections
sys.path[:0] = ["/project/scripts", "/project/src", "/project"]
import scholar_words as SW, cv
from correct import pairs
core = lambda t: re.sub(r"[^a-zäöüß]", "", (t or "").lower())
F = [sorted(f["pages"]) for f in cv.load_folds()["folds"]]
places = []                                  # every compared word of a scored row
for k in (0, 1, 2):
    for p in F[k]:
        try:
            raw = {int(l["line"]): l for l in json.load(open(f"/project/data/cv/a1_lmb/p{p:03d}.json"))["lines"]}
        except FileNotFoundError:
            continue
        for r in SW.page_reading(p):
            if r["ref"] is None:
                continue
            L = raw.get(r["row"]) or {}; conf = L.get("confusion") or []; ctoks = [c[0] for c in conf]
            nbw = {core(t) for h in (L.get("nbest") or []) for t in h["text"].split()}
            m = {j: i for i, j in pairs(ctoks, r["toks"]) if i is not None and j is not None}
            for i, j in pairs(r["ref"], r["toks"]):
                if i is None or j is None:
                    continue
                x, y = core(r["ref"][i]), core(r["toks"][j])
                if not x or not y or "¤" in r["ref"][i] or "¤" in r["toks"][j]:
                    continue
                alts = {}
                if j in m:
                    c = conf[m[j]]
                    for a, pr in c[2]:
                        if core(a):
                            alts[core(a)] = max(alts.get(core(a), 0), pr)
                    if core(c[0]) != y and core(c[0]):
                        alts[core(c[0])] = max(alts.get(core(c[0]), 0), c[1])      # a later pass changed the word: the first reading is on offer
                alts.pop(y, None)
                places.append(dict(k=k, p=p, row=r["row"], j=j, x=x, y=y, alts=alts, nb=x in nbw, shown=r["ps"][j] if j < len(r["ps"]) else None))
T = collections.Counter(); T["words compared"] = len(places)
wrong = [q for q in places if q["x"] != q["y"]]; right = [q for q in places if q["x"] == q["y"]]
T["wrong"] = len(wrong); T["right"] = len(right)
# confusion table from the other two folds
tab = {k: collections.defaultdict(collections.Counter) for k in (0, 1, 2)}
for q in wrong:
    for k in (0, 1, 2):
        if k != q["k"]:
            tab[k][q["y"]][q["x"]] += 1
import os
gal = {k: json.load(open(f"/project/data/scholar/W1/gallery_f{k}/index.json", encoding="utf-8")) for k in (1, 2)
       if os.path.exists(f"/project/data/scholar/W1/gallery_f{k}/index.json")}
for th in (0.0, 0.02, 0.05, 0.10):
    a = lambda q: {w for w, pr in q["alts"].items() if pr >= th}
    T[f"alternatives at posterior >= {th}: wrong words with the transcription's word on offer"] = sum(q["x"] in a(q) for q in wrong)
    T[f"alternatives at posterior >= {th}: right words that have an alternative"] = sum(bool(a(q)) for q in right)
    T[f"alternatives at posterior >= {th}: alternatives in all to judge (right and wrong words)"] = sum(len(a(q)) for q in places)
T["wrong words: transcription's word somewhere in the row's n-best"] = sum(q["nb"] for q in wrong)
T["wrong words: pair (read, true) seen in the two other folds"] = sum(q["x"] in tab[q["k"]][q["y"]] for q in wrong)
T["right words whose spelling has a pair in the two other folds"] = sum(bool(tab[q["k"]][q["y"]]) for q in right)
T["wrong words: on offer by alternatives (>= 0.02) or pair table"] = sum(q["x"] in q["alts"] and q["alts"][q["x"]] >= 0.02 or q["x"] in tab[q["k"]][q["y"]] for q in wrong)
same = lambda q: q["x"][:4] == q["y"][:4]
T["wrong words that are another form of the same word (same first four letters)"] = sum(same(q) for q in wrong)
T["   of these on offer by alternatives (>= 0.02)"] = sum(same(q) and q["alts"].get(q["x"], 0) >= 0.02 for q in wrong)
T["wrong words that are another word"] = sum(not same(q) for q in wrong)
T["   another word, on offer by alternatives (>= 0.02)"] = sum((not same(q)) and q["alts"].get(q["x"], 0) >= 0.02 for q in wrong)
w12 = [q for q in wrong if q["k"] in gal]
T["folds 1, 2: wrong words"] = len(w12)
T["folds 1, 2: wrong words, on offer (>= 0.02), and the gallery has a cutting of the transcription's word"] = sum(q["alts"].get(q["x"], 0) >= 0.02 and q["x"] in gal[q["k"]] for q in w12)
T["folds 1, 2: wrong words, on offer (>= 0.02), cuttings of both words"] = sum(q["alts"].get(q["x"], 0) >= 0.02 and q["x"] in gal[q["k"]] and q["y"] in gal[q["k"]] for q in w12)
for k, v in T.items():
    print(f"{k}: {v}")
if len(sys.argv) > 1:
    json.dump([{**q, "alts": sorted(q["alts"].items(), key=lambda t: -t[1])} for q in places], open(sys.argv[1], "w"), ensure_ascii=False)
