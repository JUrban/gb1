"""H101 A: two blind formula readers against the transcription's formulas on the transcribed rows of 1929/30:
which way do they differ at an end, and whose typing does the key have at an end dispute?  Sums; --show lists places."""
import sys, json, collections
sys.path[:0] = ["/project/scripts", "/project/scripts/ms1927", "/project/src", "/project/src/edition"]
import scholar as SC, gaps2930 as G, alignfmt
from formulas import fnorm, macros_of, expand, dist
M = macros_of(open("/project/PB-MathLog27-30.tex", encoding="utf-8").read())
def bar(sym):
    if sym is None: return None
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
def inside(a, b):
    """a is a proper run inside b -> 'left' (b has more at its left end only), 'right', 'both'; else None."""
    if not a or len(a) >= len(b): return None
    for s in range(len(b) - len(a) + 1):
        if b[s:s + len(a)] == a:
            return "right" if s == 0 else "left" if s + len(a) == len(b) else "both"
    return None
def versus(f, j, key):
    if f is None: return "none"
    if f == key or j == key: return "same"
    if inside(f, key) or inside(j, key): return "the reader's is a run inside the key's"
    if inside(key, f) or inside(key, j): return "the key's is a run inside the reader's"
    return "otherwise different"
R3 = rows(SC.G3, SC.A3); R4 = rows(SC.G4, SC.A4); T = collections.Counter(); shown = []
for (name, lid), r in sorted(R3.items()):
    if r["kind"] != "transcribed": continue
    al = alignfmt.load(r["page"]); blk = alignfmt.block_of(r["page"])
    key = [expand(t["t"], M) for t in (blk["tokens"][i] for i in al[lid]["spec"] if isinstance(i, int) and i < len(blk["tokens"])) if t["k"] == "m" and not t.get("cancelled")]
    marks = [k for k, w in enumerate(r["given"].split(), 1) if "¤" in w]
    if len(marks) != len(key): continue
    sec = R4.get((name, lid))
    for k, tex in zip(marks, key):
        sym = bar(tuple(fnorm(tex) or ()))
        if len(sym) < 4: continue
        T["formulas of four or more symbols"] += 1
        f, j = bar(r["at"].get(k)), bar(r["joined"].get(k)); g, gj = (bar(sec["at"].get(k)), bar(sec["joined"].get(k))) if sec else (None, None)
        v1 = versus(f, j, sym); T[("1 first blind reader", v1)] += 1
        if sec is not None:
            v2 = versus(g, gj, sym); T[("1 second blind reader", v2)] += 1; T["formulas the second reader was given"] += 1
        if f is None or g is None or f == g: continue
        T["2 both typed, differently"] += 1
        side = inside(f, g) or inside(g, f)
        if not side:
            T["2 not an end dispute"] += 1; continue
        longer, shorter, who = (g, f, "second reader") if inside(f, g) else (f, g, "first reader")
        has = "the longer" if sym in (longer, bar(r["joined"].get(k)) if who == "first reader" else gj) and sym != shorter else "the shorter" if sym == shorter else "neither"
        T["2 end disputes"] += 1; T[("2 end dispute, the longer is the " + who + "'s", "the key has " + has)] += 1; T[("2 end dispute", "the key has " + has)] += 1
        T[("2 end dispute, the longer has more at", side)] += 1; T[("2 end dispute, signs more", "1" if len(longer) - len(shorter) == 1 else "2-3" if len(longer) - len(shorter) <= 3 else "4+")] += 1
        if has == "neither":
            dl, ds = dist(list(longer), list(sym)), dist(list(shorter), list(sym))
            T[("2 end dispute, key has neither", "nearer the longer" if dl < ds else "nearer the shorter" if ds < dl else "as near")] += 1
        shown.append((r["page"], lid, k, who, has, " ".join(shorter), " ".join(longer), " ".join(sym)))
for k_, v in sorted(T.items(), key=str): print(k_ if isinstance(k_, str) else " | ".join(k_), v)
if "--show" in sys.argv:
    for x in shown: print(x)
