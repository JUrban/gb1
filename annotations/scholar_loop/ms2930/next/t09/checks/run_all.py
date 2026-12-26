import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
HERE = os.path.dirname(os.path.abspath(__file__))
num = [0]
def K(ok, txt):
    num[0] += 1; print("K%02d %s %s" % (num[0], "PASS" if ok else "FAIL", txt))
# ---- tables
TB = {}
for l in open(os.path.join(HERE, "tables.txt")):
    if l[0] == "#" or not l.strip(): continue
    c = [x.strip() for x in l.split(" | ")]
    n = int(c[1]); T = {}
    for o, s in zip(">&|=~", c[3:8]):
        if s == "-": continue
        r = [[int(x) for x in q] for q in s.split("/")]
        T[o] = r[0] if o == "~" else r
        assert len(T[o]) == n and all(0 <= x < n for q in r for x in q) and all(len(q) == n for q in r)
    TB[c[0]] = (n, {int(x) for x in c[2]}, T)
def shows(tab, good, bad):
    n, D, T = TB[tab]
    return detaches(n, D, T) and all(fails(AXF[k], n, D, T) is None for k in good) and all(fails(AXF[k], n, D, T) for k in bad)
F1 = [k for k in ORDER if k != "V2b"]; F2 = [k for k in ORDER if k != "V2"]
G = ["I", "II", "III", "IV", "V"]
def upto(X, F): return [k for k in F if k != X and G.index(GROUP[k]) <= G.index(GROUP[X])]
tab = lambda X: X
tab2 = lambda X: {"V2b": "V2", "V1": "V1b"}.get(X, X)
two = {">": [[0, 1], [0, 0]], "&": [[0, 1], [1, 1]], "|": [[0, 0], [0, 1]], "=": [[0, 1], [1, 0]], "~": [1, 0]}
K(all(fails(f, 2, {0}, two) is None for f in AXF.values()), "all 17 formulas (16 and the second form of V 2) are identical")
K(all(shows(tab(X), upto(X, F1), [X]) for X in F1), "first form of V 2: each of the 16 independent of its own and the preceding groups (16 tables)")
K(all(shows(tab2(X), upto(X, F2), [X]) for X in F2), "second form of V 2: the same (16 tables)")
S1 = [X for X in F1 if shows(tab(X), [k for k in F1 if k != X], [X])]
S2 = [X for X in F2 if shows(tab2(X), [k for k in F2 if k != X], [X])]
K(sorted(set(F1) - set(S1)) == ["I2", "I3"], "first form: tables show %d axioms independent of ALL the other 15; not I2, I3" % len(S1))
K(sorted(set(F2) - set(S2)) == ["I1", "I3"], "second form: tables show %d axioms independent of ALL the other 15; not I1, I3" % len(S2))
K(shows("I13", [k for k in F2 if k not in ("I1", "I3")], ["I1", "I3"]), "second form: I1 and I3 cannot both be left out (table)")
K(shows("I1x", ["I2", "I3", "I4", "IV1", "IV2", "IV3", "V1", "V2", "V2b", "V3"], ["I1"]), "without II and III, I1 is independent even with both forms of V 2 (table)")
# ---- smallest number of values, complete search
def imps(n, D, cons):
    T = [[None] * n for _ in range(n)]; cells = list(itertools.product(range(n), repeat=2))
    ins = [(AXF[k], dict(zip(sorted(letters(AXF[k])), v))) for k in cons for v in itertools.product(range(n), repeat=len(letters(AXF[k])))]
    def ev(f, v):
        if isinstance(f, str): return v[f]
        a, b = ev(f[1], v), ev(f[2], v)
        return None if a is None or b is None else T[a][b]
    def rec(i, ins):
        und = []
        for f, v in ins:
            r = ev(f, v)
            if r is None: und.append((f, v))
            elif r not in D: return
        if i == len(cells): yield [r[:] for r in T]; return
        x, y = cells[i]
        for c in range(n):
            if x in D and y not in D and c in D: continue
            T[x][y] = c; yield from rec(i + 1, und)
        T[x][y] = None
    yield from rec(0, ins)
def exists(X, n, neg=()):
    I = ["I1", "I2", "I3", "I4"]
    for d in range(1, n):
        D = set(range(d))
        for t in imps(n, D, [k for k in I if k != X]):
            for g in itertools.product(range(n), repeat=n) if neg else [None]:
                T = {">": t, "~": g}
                if all(fails(AXF[k], n, D, T) is None for k in neg) and fails(AXF[X], n, D, T): return True
    return False
K(not any(exists(X, 2) for X in ("I1", "I2", "I3", "I4")) and not exists("V1", 2, ("V2", "V3")) and exists("V1", 2, ("V2b", "V3")),
  "two values do not suffice for I1-I4, nor for V1 with the first form of V 2 (all tables); for V1 with the second they do")
K(not exists("I4", 3) and all(exists(X, 3) for X in ("I1", "I2", "I3")), "three values suffice for I1, I2, I3 in group I, not for I4 (all tables)")
# ---- derivations: a term is an axiom name or a pair (major, minor); unification only finds the substitution
def walk(t, s):
    while isinstance(t, str) and t in s: t = s[t]
    return t
def occ(v, t, s):
    t = walk(t, s); return t == v if isinstance(t, str) else any(occ(v, x, s) for x in t[1:])
def unify(a, b, s):
    a, b = walk(a, s), walk(b, s)
    if a == b: return True
    if isinstance(a, str): return (not occ(a, b, s)) and (s.__setitem__(a, b) or True)
    if isinstance(b, str): return unify(b, a, s)
    return a[0] == b[0] and all(unify(x, y, s) for x, y in zip(a[1:], b[1:]))
def full(t, s):
    t = walk(t, s); return t if isinstance(t, str) else (t[0],) + tuple(full(x, s) for x in t[1:])
def match(p, f, m):
    if isinstance(p, str): return m.setdefault(p, f) == f
    return not isinstance(f, str) and p[0] == f[0] and all(match(x, y, m) for x, y in zip(p[1:], f[1:]))
def term(src, L):
    toks = src.replace("(", " ( ").replace(")", " ) ").split(); p = 0
    def ex():
        nonlocal p
        f = None
        while p < len(toks) and toks[p] != ")":
            if toks[p] == "(": p += 1; a = ex(); p += 1
            else: a = L.get(toks[p], toks[p]); p += 1
            f = a if f is None else (f, a)
        return f
    return ex()
def lines(t, goal):
    """explicit derivation of goal: list of (formula, reason)"""
    s = {}; c = [0]; raw = []
    def go(t):
        c[0] += 1; i = c[0]
        if isinstance(t, str): f = subst(AXF[t], {x: "%s%d" % (x, i) for x in "ABC"}); raw.append((f, t)); return len(raw) - 1
        m = go(t[0]); a = go(t[1]); r = "R%d" % i
        assert unify(raw[m][0], (">", raw[a][0], r), s), "no detachment"
        raw.append((r, (m, a))); return len(raw) - 1
    e = go(t); m = {}
    assert match(full(raw[e][0], s), P(goal), m), show(full(raw[e][0], s))
    out = []; idx = {}; new = {}
    for i, (f, why) in enumerate(raw):
        f = full(f, s); f = subst(f, {x: m.get(x, "A") for x in letters(f)})
        if f not in idx: idx[f] = len(out); out.append((f, why if isinstance(why, str) else (new[why[0]], new[why[1]])))
        new[i] = idx[f]
    return out
def check(out, allowed, goal):
    """the rules alone: every line an instance of an allowed axiom, or detached from two earlier lines"""
    for i, (f, why) in enumerate(out):
        if isinstance(why, str): ok = why in allowed and match(AXF[why], f, {})
        else: ok = why[0] < i and why[1] < i and out[why[0]][0] == (">", out[why[1]][0], f)
        if not ok: return False
    return out[-1][0] == P(goal)
def derive(X, allowed, defs, src, name):
    L = {}
    for k, v in defs: L[k] = term(v, L)
    o = lines(term(src, L), AX[X]); ok = check(o, allowed, AX[X])
    if "-v" in sys.argv and len(o) < 40:
        for i, (f, w) in enumerate(o): print("   %2d %s   [%s]" % (i + 1, show(f), w if isinstance(w, str) else "%d, %d" % (w[1] + 1, w[0] + 1)))
    K(ok, "%s: %s from %s, %d lines" % (name, X, " ".join(allowed), len(o)))
derive("I1", ["I3", "I4", "III1", "III3", "V2b", "V3"], [("id", "I4 V3 V2b"), ("as", "I3 id"), ("w", "I3 I4 III1"), ("u", "I4 w (III3 id)")],
       "I3 (I4 u as)", "second form")
derive("I1", ["I3", "I4", "II1", "II3", "V1", "V2b", "V3"], [("id", "I4 V3 V2b"), ("as", "I3 id"), ("cp", "I4 (I3 I4 V2b) V1"), ("u", "I4 (I4 II1) (II3 id)")],
       "I3 (I4 u (I4 cp as))", "second form, by & instead of v")
D3 = [("r", "I4 cm (I4 (I4 (e d)) (I4 V1 I4))"), ("m2", "I4 (I4 cm) (I4 I4 e)"), ("m3", "I4 cm (I4 (I4 (e V1)) (I4 V1 I4))"),
      ("mpp", "I4 m3 m2"), ("h", "I4 I4 mpp"), ("q", "I4 I4 mpp"), ("I3x", "I4 (mpp h) q")]
E1 = [("d", "I4 V2 (I4 V1 I1)"), ("cm", "I4 V3 (I4 V2 V1)"), ("e", "I4 (I4 V3) (I4 V1 I1)")] + D3
E2 = [("d", "V2b"), ("cm", "I4 (I4 V3 (((I4 I2) (I4 V1)) (((I4 (I4 V3)) ((I4 V1) V1)) ((I4 (I4 V3)) ((I4 I2) (I4 ((I4 V1) I1))))))) V2b"),
      ("e", "I4 (I4 V3) (I4 V1 I1)")] + D3
derive("I3", ["I1", "I2", "I4", "V1", "V2b", "V3"], E2, "I3x", "second form")
derive("I3", ["I1", "I4", "V1", "V2", "V3"], E1, "I3x", "first form")
I2 = [("t3", "I4 (I4 V2) (I4 I3x (I4 V1))"), ("t4", "I4 V1 t3"), ("t7", "I3x I4 d"), ("t6", "I4 V3")]
derive("I2", ["I1", "I4", "V1", "V2", "V3"], E1 + I2, "I4 t7 (I4 t6 t4)", "first form (without I3)")
# ---- transcription
K(match(AXF["I1"], P("(B>C)>((A>C)>(B>C))"), {}) and fails(P("(A>B)>((B>A)>(A=C))"), 2, {0}, two),
  "as transcribed, r05.1 line 4 is an instance of I1 and r12.1 is not identical; the ink has I4 and IV3 as used here")
# ---- the tables of c06
ok = True; rows = 0
for l in open(os.path.join(HERE, "..", "units", "c06", "checks", "tables.txt")):
    X, n, D, om, t = l.rstrip("\n").split("\t"); n = int(n); D = {int(x) for x in D}; om = om.split(","); T = {}; rows += 1
    for e in t.split():
        k, v = e.split(":"); k = k.split(","); o = {"imp": ">", "and": "&", "or": "|", "iff": "=", "not": "~"}[k[0]]
        if o == "~": T.setdefault(o, [0] * n)[int(k[1])] = int(v)
        else: T.setdefault(o, [[0] * n for _ in range(n)])[int(k[1])][int(k[2])] = int(v)
    ok &= detaches(n, D, T) and fails(AXF[X], n, D, T) is not None and all(fails(AXF[k], n, D, T) is None for k in AX if k != X and k not in om)
K(ok, "units/c06/checks/tables.txt: all %d stored tables do what their lines say" % rows)
