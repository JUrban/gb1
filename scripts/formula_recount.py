"""The first blind formula reader against the transcription on the 223 scored transcribed rows, counted again with two
things the first count missed: (1) a formula the reader typed in two pieces (the second as an insertion after the mark)
where the transcription has one token; (2) a lone bar typed ^- or \\overline{\\ }.  Prints the old and the new count."""
import sys, json, collections
sys.path[:0] = ["/project/scripts", "/project/scripts/ms1927", "/project/src", "/project/src/edition"]
import scholar as SC, gaps2930 as G, alignfmt
from formulas import fnorm, macros_of, expand
M = macros_of(open("/project/PB-MathLog27-30.tex", encoding="utf-8").read())
def bar(sym):
    out = []; i = 0; sym = list(sym)
    while i < len(sym):
        if sym[i] == "^" and i + 1 < len(sym) and sym[i + 1] == "-" and (i == 0 or not sym[i - 1][-1:].isalnum() and sym[i - 1] not in (")", "}")):
            out.append("‾"); i += 2
        else:
            out.append(sym[i]); i += 1
    return tuple(t for t in out if t not in ("\\underline",))
def rows(run, dirs):
    lists, ED = G.third_lists(run, SC.packet_form(dirs, "/project/data/scholar/T1/_answers")); out = {}
    for r in json.load(open(f"{run}/third.json", encoding="utf-8")):
        name, lid = r["name"], r["row"]
        if name not in ED: continue
        mine, _ = G.repair_formula_lines([t for t in lists.get(name, []) if t["row"] == lid and (t.get("pg") or name) == name], ED[name])
        F = G.row_formulas(mine); at = {}; joined = {}; last = None
        for f in F:
            if f[3] is not None: at[f[3]] = tuple(f[1]); joined[f[3]] = tuple(f[1]); last = f[3]
            elif last is not None: joined[last] = joined[last] + tuple(f[1])
        out[(name, lid)] = dict(r, at=at, joined=joined)
    return out
R3 = rows(SC.G3, SC.A3); R4 = rows(SC.G4, SC.A4); T = collections.Counter(); left = []
for (name, lid), r in sorted(R3.items()):
    if r["kind"] != "transcribed": continue
    al = alignfmt.load(r["page"]); blk = alignfmt.block_of(r["page"])
    key = [expand(t["t"], M) for t in (blk["tokens"][i] for i in al[lid]["spec"] if isinstance(i, int) and i < len(blk["tokens"])) if t["k"] == "m" and not t.get("cancelled")]
    marks = [k for k, w in enumerate(r["given"].split(), 1) if "¤" in w]
    if len(marks) != len(key): continue
    sec = R4.get((name, lid))
    for k, tex in zip(marks, key):
        sym = tuple(fnorm(tex) or ())
        if len(sym) < 4: continue
        T["formulas of four or more symbols"] += 1
        f = r["at"].get(k); j = r["joined"].get(k)
        old = "none" if f is None else "same" if f == sym else "differs"
        new = "none" if f is None else "same" if (f == sym or j == sym or bar(f) == bar(sym) or bar(j) == bar(sym)) else "differs"
        T[("first count", old)] += 1; T[("second count", new)] += 1
        if old == "differs" and new == "same":
            T["now the same: " + ("typed in two pieces" if j == sym or bar(j) == bar(sym) and f != j else "a lone bar or an underline typed otherwise")] += 1
        if new == "differs":
            g = sec["joined"].get(k) if sec else None; g1 = sec["at"].get(k) if sec else None
            st = "no second reader" if sec is None else "second reader has none" if g is None else "second reader has the transcription's" if (bar(g) == bar(sym) or bar(g1) == bar(sym)) else \
                 "second reader has the first reader's" if (bar(g) == bar(j) or bar(g1) == bar(f)) else "three readings"
            T[("still differing", st)] += 1; left.append((r["page"], lid, k, st))
for k_, v in sorted(T.items(), key=str): print(k_ if isinstance(k_, str) else " | ".join(k_), v)
print([x for x in left if x[3] in ("second reader has the transcription's", "three readings")])
