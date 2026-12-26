"""Item c/4, page 28 r04: I 1 is independent of the other formulas while II 3 stands, and dependent once A->(B->A&B) replaces it.
Self-contained: only tools/logic.py is used (parse, instance_of, mp, matrix_taut)."""
import sys, os, re, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import parse, show, instance_of, mp, matrix_taut, from_tex
AX = {"I1": "A -> (B -> A)", "I2": "(A -> (A -> B)) -> (A -> B)", "I3": "(A -> (B -> C)) -> (B -> (A -> C))",
 "I4": "(B -> C) -> ((A -> B) -> (A -> C))", "II1": "A & B -> A", "II2": "A & B -> B",
 "II3": "(A -> B) -> ((A -> C) -> (A -> (B & C)))", "III1": "A -> A | B", "III2": "B -> A | B",
 "III3": "(B -> A) -> ((C -> A) -> (B | C -> A))", "IV1": "(A <-> B) -> (A -> B)", "IV2": "(A <-> B) -> (B -> A)",
 "IV3": "(A -> B) -> ((B -> A) -> (A <-> B))", "V1": "(A -> B) -> (~B -> ~A)", "V2": "(A -> ~A) -> ~A", "V3": "~~A -> A",
 "V2'": "A -> ~~A", "N": "(~A -> ~B) -> (B -> A)", "P&": "A -> (B -> (A & B))", "Pv": "A -> (B -> (A | B))", "Id": "A -> A"}
AX = {k: parse(v) for k, v in AX.items()}
n = bad = 0
def K(ok, msg):
    global n, bad
    n += 1; bad += not ok
    print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {msg}")

# ---------------------------------------------------------------- tables
def tables(vals, imp, an, o, iff, neg=None):
    p = list(itertools.product(vals, repeat=2))
    t = {k: dict(zip(p, r)) for k, r in (("imp", imp), ("and", an), ("or", o), ("iff", iff))}
    if neg: t["not"] = dict(zip(vals, neg))
    return t
def holds(k, M): return matrix_taut(AX[k], M[0], M[1], M[2]) is None
def detach(M):
    t, D, V = M
    return all(b in D for a in D for b in V if t["imp"][a, b] in D)
S = (0, 1, 2)
c = lambda f: [2 * f(a, b) for a in S for b in S]
IMP = c(lambda a, b: a == 0 or b == 2)          # antecedent: 1 counts as true; consequent: 1 counts as false
AND = c(lambda a, b: a == b == 2); OR = c(lambda a, b: a > 0 or b > 0)
IFF = c(lambda a, b: a == b != 1)
M = (tables(S, IMP, AND, OR, IFF, (2, 2, 0)), {2}, S)
OLD = "I2 I3 I4 II1 II2 II3 III1 III2 III3 IV1 IV2 IV3 V1 V2 V3".split()
K(detach(M) and all(holds(k, M) for k in OLD), "table M: " + " ".join(OLD) + " always 2; detachment keeps 2")
K(matrix_taut(AX["I1"], *M) is not None and M[0]["imp"][1, M[0]["imp"][2, 1]] == 0, "table M: I 1 is 0 at A=1, B=2")
K(not holds("P&", M), "table M refutes A->(B->A&B), as it must")
K(holds("Pv", M), "table M satisfies A->(B->A|B): with 'or' as transcribed I 1 stays independent even beside II 3, III, IV, V")
K(not holds("Id", M) and not holds("V2'", M), "table M refutes A->A and A->~~A")
M2 = (tables(S, IMP, AND, OR, IFF, (2, 1, 0)), {2}, S)
K(detach(M2) and all(holds(k, M2) for k in OLD[:12] + ["N"]) and not holds("I1", M2),
  "the same table with ~ = 2,1,0: I 2-4, II, III, IV and (~A->~B)->(B->A) hold, I 1 fails")
# without II 1 and II 2: & constantly 2
M3 = (tables(S, IMP, [2] * 9, OR, IFF, (2, 2, 0)), {2}, S)
K(detach(M3) and all(holds(k, M3) for k in "I2 I3 I4 P& II3 III1 III2 III3 IV1 IV2 IV3 V1 V2 V3".split()) and not holds("I1", M3),
  "& constantly 2: all but II 1, II 2 hold with the new formula, I 1 fails (one of II 1, II 2 is needed)")
cnt = 0
for imp in itertools.product((0, 1), repeat=4):   # two values, 1 distinguished (none or both distinguished is trivial)
    I = dict(zip(itertools.product((0, 1), repeat=2), imp)); m = ({"imp": I}, {1}, (0, 1))
    if detach(m) and all(holds(k, m) for k in ("I2", "I3", "I4")) and not holds("I1", m): cnt += 1
K(cnt == 0, "no table with two values separates I 1 from I 2-4: three values are the least number")

# ---------------------------------------------------------------- derivations, written out line by line and checked line by line
def ap(f, *xs):
    for x in xs: f = ("@", f, x)
    return f
def comp(f, g): return ap("I4", f, g)             # from Y->Z and X->Y: X->Z
def lines(term):
    s = {}; ctr = itertools.count(); out = []
    def fresh(f, m): return m.setdefault(f[1], ("var", f"X{next(ctr)}")) if f[0] == "var" else (f[0],) + tuple(fresh(x, m) for x in f[1:])
    def w(f):
        while f[0] == "var" and f[1] in s: f = s[f[1]]
        return f
    def full(f): f = w(f); return f if f[0] == "var" else (f[0],) + tuple(full(x) for x in f[1:])
    def occ(v, f): f = w(f); return f[1] == v if f[0] == "var" else any(occ(v, x) for x in f[1:])
    def uni(a, b):
        a, b = w(a), w(b)
        if a == b: return
        if a[0] == "var":
            if occ(a[1], b): raise ValueError("no unifier")
            s[a[1]] = b
        elif b[0] == "var": uni(b, a)
        elif a[0] != b[0]: raise ValueError("no unifier")
        else:
            for x, y in zip(a[1:], b[1:]): uni(x, y)
    def go(t):
        if isinstance(t, str): f = fresh(AX[t], {}); out.append((f, t)); return len(out) - 1
        i, j = go(t[1]), go(t[2]); r = ("var", f"X{next(ctr)}"); uni(out[i][0], ("imp", out[j][0], r))
        out.append((r, (j, i))); return len(out) - 1
    go(term); return [(full(f), why) for f, why in out]
def derives(term, goal, allowed, show_it=False):
    """every line is an instance of an allowed formula or comes by detachment from two earlier lines; the last has the goal as instance"""
    L = lines(term); used = set()
    for k, (f, why) in enumerate(L):
        if isinstance(why, str):
            used.add(why)
            if why not in allowed.split() or instance_of(f, AX[why]) is None: return False, ""
        elif not (max(why) < k and mp(L[why[0]][0], L[why[1]][0], f)): return False, ""
    if show_it:
        for k, (f, why) in enumerate(L): print("      ", k, show(f), "  ", why)
    return instance_of(AX[goal], L[-1][0]) is not None, f"({len(L)} lines, uses {' '.join(sorted(used))})"
def KD(term, goal, allowed, msg):
    ok, m = derives(term, goal, allowed); K(ok, f"{msg} {m}")
K1 = ap("I4", ap("I4", "II1"), "P&")
KD(K1, "I1", "I4 II1 P&", "new formula: I 1 derived")
KD(ap("I4", ap("I4", "II2"), ap("I3", "P&")), "I1", "I3 I4 II2 P&", "new formula: I 1 derived with II 2 instead of II 1")
def occurs(x, t): return t == ("v", x) or (t[0] == "@" and (occurs(x, t[1]) or occurs(x, t[2])))
def lam(x, t):
    if t == ("v", x): return ap("I2", K1)
    if not occurs(x, t): return ap(K1, t)
    _, a, b = t
    if b == ("v", x) and not occurs(x, a): return a
    if not occurs(x, a): return ap("I4", a, lam(x, b))
    if not occurs(x, b): return ap("I3", lam(x, a), b)
    return ap("I2", ap("I3", ap("I4", "I4", lam(x, a)), lam(x, b)))
v = lambda x: ("v", x)
KD(lam("f", lam("g", lam("a", ap("P&", ap(v("f"), v("a")), ap(v("g"), v("a")))))), "II3", "I2 I3 I4 II1 P&",
   "new formula without I 1: II 3 derived, so nothing is lost")
# old formulas plus A->A
def up(t):   # t: X->Y gives (X->X)->(Y->Y)
    return comp(comp(ap("I3", "I4", "III2"), ap("I3", "III3", "Id")), ap("I4", t))
def down(t): # t: X->Y gives (Y->Y)->(X->X)
    return comp(comp(ap("I4", "II1"), ap("II3", "Id")), ap("I3", "I4", t))
e = comp(down("III2"), up("III1"))                       # (A->A)->(C->C)
w = comp(ap("I3", "I4", e), ap("I3", "Id"))               # C->(T->C),  T = A->A
k = comp(ap("I4", ap("I4", "II1")), "II3")               # (T->B)->((T->C)->(T->B))
g = ap("I3", "Id", "Id")                                  # (T->B)->B
KID = comp(ap("I4", g), ap("I3", comp(ap("I3", comp(k, w)), w)))
KD(KID, "I1", "I3 I4 II1 II3 III1 III2 III3 Id", "old formulas with A->A: I 1 derived")
KD(comp("V3", "V2'"), "Id", "I4 V2' V3", "A->A from A->~~A and ~~A->A")
def put(t): return comp("V3", "V2'") if t == "Id" else t if isinstance(t, str) else ("@", put(t[1]), put(t[2]))
KD(put(KID), "I1", "I3 I4 II1 II3 III1 III2 III3 V2' V3", "old formulas with A->~~A in the place of V 2: I 1 derived")

# ---------------------------------------------------------------- the new list I 2, 3, 4, II 1, 2, new formula: which are independent
B2 = (0, 1); C2 = (1, 1, 0, 1); O2 = (0, 1, 1, 1); E2 = (1, 0, 0, 1)
REST = "III1 III2 III3 IV1 IV2 IV3".split(); NEW = "I2 I3 I4 II1 II2 P&".split()
T3 = lambda *r: (tables(S, *r), {2}, S)
NT = {"II1": (tables(B2, C2, (0, 1, 0, 1), O2, E2), {1}, B2), "II2": (tables(B2, C2, (0, 0, 1, 1), O2, E2), {1}, B2),
 "P&": (tables(B2, C2, (0, 0, 0, 0), O2, E2), {1}, B2),
 "I2": T3((2,0,2, 2,2,2, 0,1,2), (0,1,0, 1,1,1, 0,1,2), (0,0,2, 0,1,2, 2,2,2), (2,0,0, 0,2,1, 0,1,2)),
 "I3": T3((2,1,2, 2,2,2, 0,0,2), (0,1,0, 1,1,1, 0,1,2), (0,0,2, 0,1,2, 2,2,2), (2,1,0, 1,2,0, 0,0,2))}
for a, m in NT.items():
    K(detach(m) and [x for x in NEW + REST if not holds(x, m)] == [a], f"new list with III and IV: a table refutes {a} alone")

# ---------------------------------------------------------------- the page
txt = open(f"{ROOT}/units/c07/page028/text.md", encoding="utf-8").read()
r3 = parse(from_tex(re.search(r"r03 \| T \| 1:(\$.*?\$)", txt)[1])); r4 = parse(from_tex(re.search(r"r04 .*?6:(\$.*?\$)", txt)[1]))
K(r4 == AX["I1"] and r3 == AX["Pv"], "text.md: r04.6 is I 1; r03.1 is transcribed with 'or' (the ink has &)")
if "-v" in sys.argv: derives(K1, "I1", "I4 II1 P&", True); derives(KID, "I1", "I3 I4 II1 II3 III1 III2 III3 Id", True)
print(f"{n - bad} of {n} checks pass"); sys.exit(bad > 0)
