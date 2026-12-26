import sys, os, json, itertools
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
from derive import *
from base import tok, matrix_taut
from multiprocessing import Pool
N = 0; BAD = 0
def out(ok, s):
    global N, BAD
    N += 1; BAD += not ok; print(f"K{N:02d} {'PASS' if ok else 'FAIL'} {s}", flush=True)
def val(f, a, T):
    if f[0] == "var": return a[f[1]]
    if f[0] == "not": return T["not"][val(f[1], a, T)]
    return T[f[0]][val(f[1], a, T)][val(f[2], a, T)]
def fails(f, T, n, nd):
    v = sorted(x for x in "ABC" if x in str(f))
    return next((a for t in itertools.product(range(n), repeat=len(v)) if val(f, a := dict(zip(v, t)), T) < n - nd), None)
def model(key, pool):
    """detachment safe, every formula of the pool but one holds, that one fails"""
    m = M[key]; T, n, nd = m["T"], m["n"], m["nd"]; name = key.split(" ", 1)[1]; D = range(n - nd, n)
    closed = all(0 <= x < n for o in T for r in T[o] for x in (r if isinstance(r, list) else [r]))
    safe = all(T["imp"][d][u] not in D for d in D for u in range(n - nd))
    return closed and safe and [k for k in pool if fails(AX[k], T, n, nd)] == [name], fails(AX[name], T, n, nd), n, nd
if __name__ == "__main__":
    M = json.load(open(os.path.join(H, "models.json")))
    page = {"r09": (9, 1), "r10": (10, 1), "r13": (13, 1), "r14": (14, 1), "r15": (15, 1), "r15b": (15, 2), "r16b": (16, 2), "r18": (18, 1)}
    r15 = tok(20, 15, 1); swap = lambda f, o: (o, *[swap(x, o) for x in f[1:]]) if f[0] == "and" else (f if f[0] == "var" else (f[0], *[swap(x, o) for x in f[1:]]))
    r16 = P("(A <-> B) -> ((C & A) <-> (C & B))")
    ok = all(tok(20, *p) == AX[k] for k, p in page.items()) and AX["r16"] == r16
    ok &= swap(r15, "or") == AX["r17 or left"] and swap(r16, "or") == AX["r17 or right"] and swap(r15, "imp") == AX["r17 imp left"] and swap(r16, "imp") == AX["r17 imp right"]
    out(ok and len(LIST) == 13, "the 13 formulas are those of page020/text.md (r16.1 with the antecedent of r15, r17 written out four times)")
    for k in LIST:
        ok, a, n, nd = model("list " + k, LIST)
        out(ok, f"list alone: {k} independent of the other 12; {n} values, {nd} distinguished, fails at {a}")
    for k in ("r13", "r18", "dist"):
        ok, a, n, nd = model("all " + k, AX); T = M["all " + k]["T"]
        if k != "dist":
            ok &= all(T["and"][i][j] == i & j and T["or"][i][j] == i | j for i in range(4) for j in range(4)) and T["not"] == [3, 2, 1, 0]
            ok &= all(T["iff"][i][i] in range(4 - nd, 4) for i in range(4))
        out(ok, f"list with seven laws: {k} independent of the other 19; {n} values, {nd} distinguished, fails at {a}" + ("; &, |, ~ Boolean and x~x distinguished, so any law of &, |, ~ may be added" if k != "dist" else ""))
    with Pool(8) as p:
        ls = p.map_async(job, LEM, chunksize=1); rs = p.map(job, sorted(HOW, key=lambda k: k not in ("comm", "r16", "r15")), chunksize=1); ls = ls.get()
    for r in sorted(rs, key=lambda r: list(AX).index(r[0])):
        out(r[1], f"list with seven laws: {r[0]} derived from the other 19, {r[2]} checked steps" + ("" if r[1] else str(r[3])))
    for r in ls: out(r[1], f"without assoc: {r[0]} derived, {r[2]} checked steps" + ("" if r[1] else str(r[3])))
    class K: pass
    ks = []
    for r in ls: k = K(); k.without = {"assoc"}; k.th, k.used = r[4]; k.n = r[2]; ks.append(k)
    c, f = d_assoc(ks); out(f == AX["assoc"] and f in c.th and "assoc" not in c.used, f"list with seven laws: assoc derived from the other 19, {c.n} checked steps (with the four lemmas)")
    try: Calc({"r13"}).ax("r13"); ok = False
    except LookupError: ok = True
    c = Calc(); t = c.ax("r15b")
    try: c.mp(t, c.ax("r09")); ok = False
    except AssertionError: pass
    out(ok, "the checker refuses a dropped axiom and a detachment that does not fit")
    print(f"{N - BAD} of {N} pass")
