"""After H104 (not registered, sums only): how do the two typists type the one name of H99's six rows on the other pages
of the notebook?  No name, word or formula is printed."""
import sys, json, os, collections, glob
HERE = "/project"
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src"]
os.environ["GB_NO_1927"] = "1"
import collate as C, style_rule as SR, marks as MK, arbiter as AR
from formulas import fnorm, from_group
o = json.load(open(f"{HERE}/annotations/ms1927/arbiter_ink_h99/outcome.json", encoding="utf-8"))
rows = [x for x in o["places"] if SR.group_name(x["first"], x["second"])]; x = rows[0]
a, b = fnorm(x["first"]), fnorm(x["second"]); p, q = from_group(x["first"]), from_group(x["second"])
idx = [i for i, (u, v) in enumerate(zip(a, b)) if u != v and (p[i] or q[i])]
G, L = tuple(a[i] for i in idx), tuple(b[i] for i in idx); page6 = {r["pname"] for r in rows}
cnt = lambda seq, sym: sum(tuple(sym[i:i + len(seq)]) == seq for i in range(len(sym) - len(seq) + 1))
lists = MK.load_lists(sys.argv[1]); T = collections.Counter(); pagesL, pagesG = set(), set()
for n, Lst in lists.items():
    where = "the page of the six rows" if n in page6 else "other pages"
    for t in Lst["tokens"]:
        if t.get("struck") or not AR.formula_token(t): continue
        f1 = tuple(fnorm(C.first_reading(t)) or ()); sec = (t.get("second") or {}); f2 = tuple(fnorm(sec["text"]) or ()) if sec.get("text") else (f1 if sec.get("same") else None)
        g1, l1 = cnt(G, f1), cnt(L, f1)
        if not (g1 or l1 or (f2 and (cnt(G, f2) or cnt(L, f2)))): continue
        T[(where, "formulas with the name in a reading")] += 1
        T[(where, "collator: German")] += bool(g1); T[(where, "collator: Latin")] += bool(l1)
        if f2 is None: T[(where, "no second reading")] += 1
        else:
            g2, l2 = cnt(G, f2), cnt(L, f2)
            T[(where, "second reader: German")] += bool(g2); T[(where, "second reader: Latin")] += bool(l2)
            T[(where, "both German")] += bool(g1 and g2); T[(where, "both Latin")] += bool(l1 and l2); T[(where, "collator German, second Latin")] += bool(g1 and l2 and not g2); T[(where, "collator Latin, second German")] += bool(l1 and g2 and not l2)
        if l1: pagesL.add(n)
        if g1: pagesG.add(n)
for k, v in sorted(T.items()): print(" | ".join(k), v)
print("pages where the collator has the name in Latin letters:", len(pagesL), "| in German letters:", len(pagesG), "| both on one page:", len(pagesL & pagesG))
held = lambda S_: sum(lists[n]["page"] in MK.HELD for n in S_)
print("of them on pages inside held-back blocks: Latin", held(pagesL), "German", held(pagesG))
