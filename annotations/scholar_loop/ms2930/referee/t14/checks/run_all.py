"""Referee's checks (item: independence of the page-20 list).  Own parser-free formulas, own evaluator, own kernel."""
import sys, os, json, itertools
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
sys.path[:0] = [os.path.join(R, "units/c05/checks"), os.path.join(R, "proof/checks")]
from multiprocessing import Pool
A, B, C = ("var", "A"), ("var", "B"), ("var", "C")
n_ = lambda x: ("not", x)
o_ = lambda x, y: ("or", x, y)
a_ = lambda x, y: ("and", x, y)
i_ = lambda x, y: ("imp", x, y)
e_ = lambda x, y: ("iff", x, y)
E = e_(A, B)
AX = {"r09": i_(E, i_(A, B)), "r10": i_(E, i_(B, A)), "r13": e_(i_(A, B), o_(n_(A), B)), "r14": i_(E, e_(n_(A), n_(B))),
      "r15": i_(E, e_(a_(A, C), a_(B, C))), "r16": i_(E, e_(a_(C, A), a_(C, B))), "r17 or left": i_(E, e_(o_(A, C), o_(B, C))),
      "r17 or right": i_(E, e_(o_(C, A), o_(C, B))), "r17 imp left": i_(E, e_(i_(A, C), i_(B, C))),
      "r17 imp right": i_(E, e_(i_(C, A), i_(C, B))), "r18": i_(a_(i_(A, B), i_(B, A)), E),
      "r15b": o_(o_(A, n_(A)), B), "r16b": i_(A, i_(B, a_(A, B)))}
LIST = list(AX)
AX |= {"dn": e_(n_(n_(A)), A), "dm&": e_(n_(a_(A, B)), o_(n_(A), n_(B))), "dm|": e_(n_(o_(A, B)), a_(n_(A), n_(B))),
       "comm": e_(o_(A, B), o_(B, A)), "assoc": e_(o_(o_(A, B), C), o_(A, o_(B, C))),
       "dist": e_(o_(A, a_(B, C)), a_(o_(A, B), o_(A, C))), "idem": e_(o_(A, A), A)}
INDEP = {"r13", "r18", "dist"}
CNT = [0, 0]
def out(ok, s): CNT[0] += 1; CNT[1] += bool(ok); print(f"J{CNT[0]:02d} {'PASS' if ok else 'FAIL'} {s}", flush=True)
def comp(f):
    if f[0] == "var": return f[1]
    if f[0] == "not": return f"N[{comp(f[1])}]"
    return {"or": "O", "and": "K", "imp": "I", "iff": "Q"}[f[0]] + f"[{comp(f[1])}][{comp(f[2])}]"
def valid(f, T, n, D):
    g = eval("lambda A,B,C,N,O,K,I,Q:" + comp(f))
    return all(g(x, y, z, T["not"], T["or"], T["and"], T["imp"], T["iff"]) in D for x in range(n) for y in range(n) for z in range(n))
def mpsafe(T, n, D): return all(T["imp"][x][y] not in D for x in D for y in range(n) if y not in D)

# ---- replay of a recorded derivation by a kernel of my own; formulas interned to integers
def replay(order, drop, goal, given=()):
    """order: formulas in the order in which they were called theorems.  Each must be an instance of an axiom != drop,
    or come by detachment from two earlier ones, or be a substitution instance of an earlier one, or be in given."""
    ids = {}; tab = []; seen = {}; keep = []        # seen: by identity of the tuple; keep holds every tuple so that no id is reused
    def it(f):
        if id(f) in seen: return seen[id(f)]
        keep.append(f); k = f if f[0] == "var" else (f[0], *map(it, f[1:]))
        if k not in ids: ids[k] = len(tab); tab.append(k)
        seen[id(f)] = ids[k]; return ids[k]
    def match(p, x, m):
        if p[0] == "var": return m.setdefault(p[1], x) == x
        t = tab[x]; return t[0] == p[0] and all(match(q, y, m) for q, y in zip(p[1:], t[1:]))
    def imatch(p, x, m):
        s, t = tab[p], tab[x]
        if s[0] == "var": return m.setdefault(p, x) == x
        return s[0] == t[0] and all(imatch(q, y, m) for q, y in zip(s[1:], t[1:]))
    ax = [f for k, f in AX.items() if k != drop]; giv = {it(f) for f in given}
    th = set(); seq = []; by = {}; c = dict(ax=0, mp=0, sub=0, given=0)
    for f in order:
        x = it(f)
        if x in th: continue
        if any(match(p, x, {}) for p in ax): c["ax"] += 1
        elif any(y in th for y in by.get(x, ())): c["mp"] += 1
        elif x in giv: c["given"] += 1
        elif any(imatch(p, x, {}) for p in seq): c["sub"] += 1
        else: return False, c
        th.add(x); seq.append(x)
        if tab[x][0] == "imp": by.setdefault(tab[x][2], []).append(tab[x][1])
    return it(goal) in th, c
class Rec(set):
    def __init__(s): s.log = []; super().__init__()
    def add(s, f):
        if f not in s: s.log.append(f); super().add(f)
def recorded(k):
    import derive as d, base
    old = base.Calc.__init__
    def init(s, without=()): old(s, without); s.th = Rec()
    base.Calc.__init__ = init
    L = [o_(n_(A), o_(A, B)), o_(n_(a_(A, B)), B), o_(n_(A), a_(A, o_(B, A))), o_(n_(a_(A, o_(B, A))), A)]
    try:
        if k == "assoc":
            tot = {}; calcs = []
            for s, f in zip(d.LEM, L):
                c, g = d.d_lemma(s); ok, r = replay(c.th.log, "assoc", f)
                if not ok or g != f: return k, False, r
                calcs.append(c); tot = {x: tot.get(x, 0) + r[x] for x in r}
            c, f = d.d_assoc(calcs); ok, r = replay(c.th.log, "assoc", AX["assoc"], L)
            return k, ok, {x: tot[x] + r[x] for x in r}
        c, f = d.HOW[k](k); return (k, *replay(c.th.log, k, AX[k]))
    except Exception as x: return k, False, repr(x)
    finally: base.Calc.__init__ = old

def two_valued():
    """all 2-valued tables: 2^4 for each binary sign, 2^2 for negation, distinguished set {1}, detachment safe."""
    bins = [[[a, b], [c, d]] for a, b, c, d in itertools.product((0, 1), repeat=4)]
    alone = set(); withlaws = set(); cnt = [0, 0]
    F = {k: eval("lambda A,B,C,N,O,K,I,Q:" + comp(f)) for k, f in AX.items()}
    V = list(itertools.product((0, 1), repeat=3))
    for I in bins:
        if I[1][0]: continue
        for N in itertools.product((0, 1), repeat=2):
            for O, K, Q in itertools.product(bins, repeat=3):
                bad = []
                for k in LIST:
                    if not all(F[k](*v, N, O, K, I, Q) for v in V):
                        bad.append(k)
                        if len(bad) > 1: break
                if len(bad) > 1: continue
                cnt[0] += 1
                if bad: alone.add(bad[0])
                lb = bad + [k for k in AX if k not in LIST and not all(F[k](*v, N, O, K, I, Q) for v in V)]
                if len(lb) == 1: withlaws.add(lb[0])
    return alone, withlaws, cnt[0]

if __name__ == "__main__":
    M = json.load(open(os.path.join(R, "proof/checks/models.json")))
    res = {}
    for key, m in M.items():
        s, k = key.split(" ", 1); n, D = m["n"], range(m["n"] - m["nd"], m["n"]); pool = LIST if s == "list" else AX
        res[key] = mpsafe(m["T"], n, D) and [x for x in pool if not valid(AX[x], m["T"], n, D)] == [k]
    out(all(res[f"list {k}"] for k in LIST), "13 tables, my evaluator: detachment safe, the other 12 valid, the one refuted, for each formula of the page")
    out(all(res[f"all {k}"] for k in INDEP), "3 tables for the list with seven laws: the other 19 valid, r13 / r18 / dist refuted")
    a, w, cnt = two_valued()
    out(a == {"r13", "r18", "r15b", "r16b"}, f"all 2-valued tables ({cnt} with at most one formula of the page failing): exactly {sorted(a)} can be separated with two values")
    out(w <= INDEP, f"all 2-valued tables with the seven laws: separated {sorted(w)}, none of the 17 dependent formulas refuted")
    ok = True
    for k in ("r13", "r18"):
        T = M["all " + k]["T"]; D = (3,)
        ok &= T["not"] == [3, 2, 1, 0] and all(T["and"][x][y] == x & y and T["or"][x][y] == x | y for x in range(4) for y in range(4))
        ok &= all(T["iff"][x][x] == 3 for x in range(4))
        for f in (e_(a_(A, B), a_(B, A)), e_(a_(A, A), A), e_(a_(A, o_(B, C)), o_(a_(A, B), a_(A, C))), e_(o_(a_(B, C), A), a_(o_(B, A), o_(C, A))),
                  e_(a_(a_(A, B), C), a_(A, a_(B, C))), e_(a_(A, o_(A, B)), A), e_(o_(A, a_(A, B)), A)): ok &= valid(f, T, 4, D)
    out(ok, "r13 and r18: tables Boolean in &, v, negation; X~X distinguished; seven further laws as equivalences also valid")
    fi = {"A&B->A": i_(a_(A, B), A), "A->AvB": i_(A, o_(A, B)), "A->A": i_(A, A)}
    v = {k: {s: valid(f, M["all " + k]["T"], 4, (3,)) for s, f in fi.items()} for k in ("r13", "r18")}
    out(all(v["r18"].values()) and v["r13"] == {"A&B->A": False, "A->AvB": False, "A->A": True},
        "limit of that step: laws written with -> (A&B->A, A->AvB) hold in the table for r18 but not in the table for r13")
    T = M["all dist"]["T"]
    out(not valid(e_(a_(A, o_(B, C)), o_(a_(A, B), a_(A, C))), T, 6, (5,)), "the table for dist refutes the other distributive law too, as it must (each gives the other)")
    I = [[3, 3, 3, 3], [1, 3, 0, 3], [1, 3, 3, 3], [1, 1, 1, 3]]; Q = [[3, 1, 1, 1], [1, 3, 0, 1], [1, 0, 3, 1], [1, 1, 1, 3]]
    T = {**M["all r13"]["T"], "imp": I, "iff": Q}
    out(mpsafe(T, 4, (3,)) and [k for k in AX if not valid(AX[k], T, 4, (3,))] == ["r13"] and all(valid(f, T, 4, (3,)) for f in fi.values())
        and all(I[x][y] == 3 for x in range(4) for y in range(4) if x & y == x),
        "that limit removed: a 4-valued table of mine separates r13 and gives X->Y the value 1 whenever X <= Y in the Boolean algebra")
    dep = [k for k in AX if k not in INDEP]
    with Pool(12) as p:
        rs = p.map(recorded, sorted(dep, key=lambda k: k not in ("assoc", "comm", "r16", "r15", "r15b")), chunksize=1)
    for k, ok, c in sorted(rs, key=lambda r: list(AX).index(r[0])): out(ok, f"{k}: recorded derivation replayed in my kernel without {k}: {c}")
    print(f"{CNT[1]} of {CNT[0]} pass")
