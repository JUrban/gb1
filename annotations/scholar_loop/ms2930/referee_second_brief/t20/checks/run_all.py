"""The referee's own checks.  Nothing of the first reader's code is used.  Formulas carry NAMED bound variables, so that
the renaming of bound variables (case 8 of the lemma), which his nameless formulas cannot show, is a rule here."""
import itertools, random, collections
from itertools import product
n = bad = 0
def J(ok, s):
    global n, bad
    n += 1; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {s}")

# ------------------------------------------------------------------ the statement itself, on complete small fragments
# (1) propositional: formulas in A,B against formulas in A,B,C, as truth tables on 3 letters
PT = list(product((0, 1), repeat=3))
FA = list(product((0, 1), repeat=8))
def ab(t): return tuple(t[2 * a + b] for a, b, c in PT)              # a table in A,B read as one in A,B,C
def strongest(f):
    """conjunction of all substitution instances: g is derivable from f exactly if it follows from this"""
    out = [1] * 8
    vals = {f[i] for i in range(8)}
    for i in range(8):
        # an instance puts any tables for A,B,C; at point i they take any three values
        out[i] = int(all(f[j] for j in range(8)))
    return out
def strongest_slow(f, subs):
    return [int(all(f[4 * a[i] + 2 * b[i] + c[i]] for a, b, c in subs)) for i in range(8)]
R = random.Random(1); some = [tuple(R.choice(FA) for _ in range(3)) for _ in range(200)]
gens = [tuple(tuple(v for _ in PT) for v in t) for t in PT]          # constant substitutions already reach the strongest
same = all(strongest(f) == strongest_slow(f, gens + some) for f in FA)
cnt = collections.Counter(); ok = same
F2 = [ab(t) for t in product((0, 1), repeat=4)]
for f in F2:
    sf = strongest(f)
    for g in FA:
        sg = strongest(g)
        de = all(not x or y for x, y in zip(sf, g)) and all(not x or y for x, y in zip(sg, f))
        eq = all(f) == all(g)                                        # (X)(Y)f ~ (X)(Y)(Z)g, two-valued
        cnt[de, f == g] += 1; ok &= de == eq
J(ok, f"propositional: all {16 * 256} pairs f(A,B), g(A,B,C): deductively equal exactly when the closures are equivalent "
      f"({cnt[True, False]} pairs deductively equal without being equivalent open)")

# (2) one predicate letter A( ), free a, b: all 64 formulas made of A(a), A(b), (x)A(x), (Ex)A(x), up to equivalence
ST = [(1, 1, 1, 1), (1, 1, 0, 1), (1, 0, 0, 1), (0, 1, 0, 1), (0, 0, 0, 1), (0, 0, 0, 0)]
FM = [dict(zip(ST, v)) for v in product((0, 1), repeat=6)]
def st(S, a, b, N): return (int(a in S), int(b in S), int(len(S) == N), int(len(S) > 0))
def subsets(N): return [frozenset(x for x in range(N) if m >> x & 1) for m in range(2 ** N)]
def allab(f, S, N): return all(f[st(S, a, b, N)] for a in range(N) for b in range(N))
MODELS = [(S, N) for N in (1, 2) for S in subsets(N)]                # one predicate, no identity: two things suffice
def cons(f):
    """the models of everything the first stage derives from f: for A( ) may be put A, not-A, the true and the false
    formula (any other formula is in each model one of these), then a and b are bound"""
    return [(S, N) for S, N in MODELS
            if all(allab(f, T, N) for T in (S, frozenset(range(N)) - S, frozenset(), frozenset(range(N))))]
C = [cons(f) for f in FM]
CL = [tuple(all(allab(f, S, N) for S in subsets(N)) for N in (1, 2, 3, 4)) for f in FM]
der = lambda i, j: all(allab(FM[j], S, N) for S, N in C[i])
ok = True; deq = op = 0
for i in range(64):
    for j in range(64):
        d = der(i, j) and der(j, i); deq += d; op += d and i == j; ok &= d == (CL[i] == CL[j])
J(ok and len(set(CL)) == 3, f"one predicate letter with free a, b: all {64 * 64} pairs: deductively equal ({deq}, of which only {op} equivalent "
      f"open) exactly when the closures agree in domains of 1 to 4 things; {len(set(CL))} classes")

# ------------------------------------------------------------------ a calculus with named bound variables
class No(Exception): pass
def need(c, w):
    if not c: raise No(w)
BIN = ("and", "or", "imp", "iff")
IND = set("abc0"); BI = tuple("xyzuvw"); BF = tuple("XYZUVW")
imp = lambda f, g: ("imp", f, g)
def show(f): return str(f)
def wf(f, sc=()):
    """Bernays's formation rule (page 064): no variable is bound again inside its own scope; bound signs only in scope"""
    k = f[0]
    if k == "p":
        ok_ = (f[1] not in BF or (f[1], len(f[2])) in sc) and all(t in IND or t in sc for t in f[2]); need(ok_, "loose sign"); return
    if k == "not": return wf(f[1], sc)
    if k in BIN: wf(f[1], sc); return wf(f[2], sc)
    v = f[1]; need(v not in [s if isinstance(s, str) else s[0] for s in sc], "clash"); wf(f[2], sc + (v,))
def leaves(f, fn):
    """rebuild f with fn(atom) at the atoms"""
    k = f[0]
    if k == "p": return fn(f)
    if k == "not": return ("not", leaves(f[1], fn))
    if k in BIN: return (k, leaves(f[1], fn), leaves(f[2], fn))
    return (k, f[1], leaves(f[2], fn))
def fv(f):
    S = set()
    def g(p):
        if p[1] not in BF: S.add((p[1], len(p[2])))
        S.update(t for t in p[2] if t in "abc")
        return p
    leaves(f, g); return S
def bvs(f):
    k = f[0]
    if k == "p": return set()
    if k == "not": return bvs(f[1])
    if k in BIN: return bvs(f[1]) | bvs(f[2])
    return {f[1] if isinstance(f[1], str) else f[1][0]} | bvs(f[2])
def ti(f, a, t): return leaves(f, lambda p: ("p", p[1], tuple(t if s == a else s for s in p[2])))   # individual sign a by t
def tf(f, A, body):
    """formula variable A = (name, places) by body with the neutral signs 1, 2"""
    return leaves(f, lambda p: leaves(body, lambda q: ("p", q[1], tuple(p[2][int(s) - 1] if s in "12" else s for s in q[2])))
                  if (p[1], len(p[2])) == A else p)
def bindv(f, v, x):
    if isinstance(v, str): need(x in BI, "kind"); return ti(f, v, x), x
    need(x in BF, "kind"); return leaves(f, lambda p: ("p", x, p[2]) if (p[1], len(p[2])) == v else p), (x, v[1])
def unbind(f, X, A): return leaves(f, lambda p: ("p", A, p[2]) if (p[1], len(p[2])) == X else p)
def atoms(f, S):
    if f[0] == "not": atoms(f[1], S)
    elif f[0] in BIN: atoms(f[1], S); atoms(f[2], S)
    else: S.add(f)
def tv(f, m):
    k = f[0]
    if k == "not": return not tv(f[1], m)
    if k not in BIN: return m[f]
    a, b = tv(f[1], m), tv(f[2], m)
    return (a and b) if k == "and" else (a or b) if k == "or" else (not a or b) if k == "imp" else a == b
def taut(f):
    S = set(); atoms(f, S); S = sorted(S, key=str); need(len(S) <= 10, "atoms")
    return all(tv(f, dict(zip(S, b))) for b in product((True, False), repeat=len(S)))
def renat(f, path, new):
    if path: i = path[0]; need(0 < i < len(f) and isinstance(f[i], tuple) and f[0] != "p", "path"); return f[:i] + (renat(f[i], path[1:], new),) + f[i + 1:]
    need(f[0] in ("all", "ex"), "no binder"); v = f[1]
    if isinstance(v, str): need(new in BI and new not in bvs(f[2]), "clash"); return (f[0], new, ti(f[2], v, new))
    need(new in BF and new not in bvs(f[2]), "clash"); return (f[0], (new, v[1]), leaves(f[2], lambda p: ("p", new, p[2]) if (p[1], len(p[2])) == v else p))
Ax = ("p", "A", ("x",)); Aa = ("p", "A", ("a",))
AX = {"all": imp(("all", "x", Ax), Aa), "ex": imp(Aa, ("ex", "x", Ax))}
def step(r, a, D):
    if r == "prem": g = a[0]
    elif r == "taut": need(taut(a[0]), "not identical"); g = a[0]
    elif r == "ax": g = AX[a[0]]
    elif r == "mp": p, q = D[a[0]], D[a[1]]; need(q[0] == "imp" and q[1] == p, "Schlussschema"); g = q[2]
    elif r == "si": g = ti(D[a[0]], a[1], a[2]); need(a[1] in "abc" and a[2] in IND, "kind")
    elif r == "sf": g = tf(D[a[0]], a[1], a[2]); need(a[1][0] not in BF, "kind")
    elif r == "ren": g = renat(D[a[0]], a[1], a[2])
    else:
        f = D[a[0]]; need(f[0] == "imp", "no implication"); _, l, q = f
        if r == "all": need(a[1] not in fv(l), "proviso"); need(a[2] not in bvs(q), "clash"); b, v = bindv(q, a[1], a[2]); g = imp(l, ("all", v, b))
        elif r == "ex": need(a[1] not in fv(q), "proviso"); need(a[2] not in bvs(l), "clash"); b, v = bindv(l, a[1], a[2]); g = imp(("ex", v, b), q)
        elif r == "allinv": need(q[0] == "all" and not isinstance(q[1], str), "no (X)"); g = imp(l, unbind(q[2], q[1], a[1]))
        elif r == "exinv": need(l[0] == "ex" and not isinstance(l[1], str), "no (EX)"); g = imp(unbind(l[2], l[1], a[1]), q)
        else: raise No(r)
    wf(g); return g
class Der:
    def __init__(s): s.st = []; s.D = []; s.dep = []
    def add(s, r, *a):
        g = step(r, a, s.D); ix = a[:2] if r == "mp" else () if r in ("prem", "taut", "ax") else a[:1]
        s.st.append((r, a)); s.D.append(g); s.dep.append(r == "prem" or any(s.dep[i] for i in ix)); return len(s.D) - 1
    def by(s, f, *ix):
        g = f
        for i in reversed(ix): g = imp(s.D[i], g)
        k = s.add("taut", g)
        for i in ix: k = s.add("mp", i, k)
        return k
def lift(E, P, closed=True):
    """the eight cases of the lemma, literally as answer.md has them"""
    need(not closed or not fv(P), "open"); L = Der(); m = []; I = lambda g: imp(P, g)
    for (r, a), g in zip(E.st, E.D):
        if r == "prem": j = L.add("taut", I(P))
        elif r in ("taut", "ax"): j = L.by(I(g), L.add(r, *a))
        elif r == "mp":
            u = E.D[a[0]]; k = L.add("taut", imp(I(u), imp(I(imp(u, g)), I(g)))); j = L.add("mp", m[a[1]], L.add("mp", m[a[0]], k))
        elif r in ("si", "sf"): j = L.add(r, m[a[0]], *a[1:])
        elif r == "ren": j = L.add("ren", m[a[0]], (2,) + a[1], a[2])
        else:
            _, l, q = E.D[a[0]]
            h = imp(("and", P, l), q) if r in ("all", "allinv") else imp(l, imp(P, q))
            j = L.by(I(g), L.add(r, L.by(h, m[a[0]]), *a[1:]))
        need(L.D[j] == I(g), "missed " + r); m.append(j)
    D = []
    for r, a in L.st: need(r != "prem", "premise left"); D.append(step(r, a, D))
    return L

# truth in small domains, formula variables over all predicates
def rel(N, k): T = list(product(range(N), repeat=k)); return [frozenset(t for t, b in zip(T, bs) if b) for bs in product((0, 1), repeat=len(T))]
def ev(f, N, I):
    k = f[0]
    if k == "p": return tuple(I[t] for t in f[2]) in I[f[1], len(f[2])]
    if k == "not": return not ev(f[1], N, I)
    if k in BIN:
        a = ev(f[1], N, I)
        if k == "and": return a and ev(f[2], N, I)
        if k == "or": return a or ev(f[2], N, I)
        if k == "imp": return not a or ev(f[2], N, I)
        return a == ev(f[2], N, I)
    v = f[1]; dom = range(N) if isinstance(v, str) else rel(N, v[1])
    return (all if k == "all" else any)(ev(f[2], N, {**I, v: d}) for d in dom)
def false_in(f, N):
    V = sorted(fv(f) | {"0"}, key=str)
    for c in product(*[range(N) if isinstance(v, str) else rel(N, v[1]) for v in V]):
        if not ev(f, N, dict(zip(V, c))): return True
    return False
def valid2(f): return not false_in(f, 1) and not false_in(f, 2)

p = lambda A, *t: ("p", A, t)
al = lambda v, f: ("all", v, f)
ex = lambda v, f: ("ex", v, f)
AA, BB, CC = p("A"), p("B"), p("C")
X0, X1, Y1 = ("X", 0), ("X", 1), ("Y", 1)
nt = lambda f: ("not", f)
PREM = [al(X1, al("x", p("X", "x"))), al(X1, ex("x", ("or", p("X", "x"), p("X", "0")))), al(X0, p("X")),
        al(X1, al("x", imp(p("X", "x"), al("y", p("X", "y"))))), ex(X1, ex("x", ("and", p("X", "x"), nt(p("X", "0"))))),
        al("x", ex(Y1, ("and", p("Y", "x"), nt(p("Y", "0")))))]
BASE = [p("A", "a"), p("B", "b"), CC, al("x", p("A", "x")), ex("y", p("B", "y")), ex(X1, ("and", p("X", "b"), CC)), nt(p("A", "b")),
        al(X1, imp(p("X", "a"), p("X", "b"))), al("x", ("or", p("A", "x"), p("B", "a")))]
def neutral(f, a): return leaves(f, lambda q: ("p", q[1], tuple("1" if s == a else s for s in q[2])))
def rnd(seed):
    R = random.Random(seed); E = Der(); P = R.choice(PREM); E.add("prem", P)
    for _ in range(400):
        if len(E.D) >= 22: break
        live = [i for i, d in enumerate(E.dep) if d]; i = R.choice(live if R.random() < .8 else range(len(E.D))); g = E.D[i]
        try:
            r = R.choice(["taut", "ax", "mp", "mp", "si", "sf", "ren", "ren", "all", "ex", "allinv", "allinv", "exinv", "ante", "T", "neg"])
            if len(str(g)) > 700: continue
            if r == "taut": b = R.choice(BASE); E.add("taut", imp(b, b))
            elif r == "T": E.by(imp(imp(CC, CC), g), i)
            elif r == "ante": E.by(imp(R.choice(BASE), g), i)
            elif r == "neg" and g[0] == "imp": E.by(imp(nt(g[2]), nt(g[1])), i)
            elif r == "ax":
                k = E.add("ax", R.choice(["all", "ex"]))
                if g[0] in ("all", "ex") and isinstance(g[1], str):      # (x)G(x) -> G(a), then detach
                    k = E.add("ax", g[0]); k = E.add("ren", k, (1,) if g[0] == "all" else (2,), g[1]) if g[1] != "x" else k
                    k = E.add("sf", k, ("A", 1), ti(g[2], g[1], "1")); g[0] == "all" and E.add("mp", i, k)
            elif r == "mp":
                c = [(x, y) for x in range(len(E.D)) for y in range(len(E.D)) if E.D[y][0] == "imp" and E.D[y][1] == E.D[x] and (E.dep[x] or E.dep[y])]
                if c: E.add("mp", *R.choice(c))
            elif r == "si":
                v = [s for s in fv(g) if isinstance(s, str)]
                if v: E.add("si", i, R.choice(sorted(v)), R.choice("abc0"))
            elif r == "sf":
                v = sorted(s for s in fv(g) if not isinstance(s, str))
                if v: w = R.choice(v); b = R.choice(BASE); E.add("sf", i, w, neutral(b, R.choice("ab")) if w[1] == 1 else b)
            elif r == "ren":
                def paths(f, q=()):
                    if f[0] == "p": return []
                    if f[0] in ("all", "ex"): return [q] + paths(f[2], q + (2,))
                    return [z for t in range(1, len(f)) for z in paths(f[t], q + (t,))]
                ps = paths(g)
                if ps: q = R.choice(ps); E.add("ren", i, q, R.choice(BI + BF))
            elif r in ("all", "ex"):
                v = R.choice(sorted(fv(g), key=str)) if fv(g) else None
                if v: E.add(r, i, v, R.choice(BI if isinstance(v, str) else BF))
            elif r in ("allinv", "exinv"): E.add(r, i, R.choice("ABC"))
        except No: pass
    return E, P
use = collections.Counter(); rest = share = sem = 0; ok = True; semok = True; N = 600
for s in range(N):
    E, P = rnd(s)
    try: L = lift(E, P)
    except No as e: ok = False; print("   ", s, e); continue
    use.update(r for (r, _), d in zip(E.st, E.dep) if d); rest += E.dep[-1]
    share += any(bvs(P) & bvs(g) for g in E.D[1:])
    for g, d in zip(E.D, E.dep):
        if d and len(fv(g)) <= 4 and len(str(g)) < 260 and sem < 1500 and not any(isinstance(v, tuple) and v[1] > 1 for v in fv(g)):
            sem += 1; semok &= valid2(imp(P, g))
RULES = ("prem", "mp", "si", "sf", "ren", "all", "ex", "allinv", "exinv")
J(ok and min(use[r] for r in RULES) >= 30, f"lemma, cases 1-8 with named bound variables: {N} random derivations from closed premises lifted and "
  f"re-checked; last line rests on the premise in {rest}; lines resting on it by rule: " + " ".join(f"{r}:{use[r]}" for r in RULES))
J(ok and share > 100, f"case 8: in {share} of them P shares a bound variable with a later line, and no clash ever arises (P stands beside G, not in its scope)")
J(semok and sem >= 500, f"semantic control: P -> G true in domains of 1 and 2 things for {sem} derived lines G")

# ------------------------------------------------------------------ the cases taken by themselves
V = list(product((False, True), repeat=3)); I_ = lambda a, b: not a or b
J(all(I_(I_(p_, u), I_(I_(p_, I_(u, g)), I_(p_, g))) and I_(p_, I_(u, g)) == I_(p_ and u, g) == I_(u, I_(p_, g)) for p_, u, g in V),
  "cases 3, 5, 6: the formula of case 3, importation, exportation and exchange are identical (8 rows)")
def fails(f, word, P):
    try: lift(f, P, False)
    except No as e: return word in str(e)
    return False
a1 = p("A", "a")
E = Der(); E.add("prem", a1); E.by(imp(imp(CC, CC), a1), 0); E.add("all", len(E.D) - 1, "a", "x")
E2 = Der(); E2.add("prem", a1); E2.by(imp(nt(a1), nt(imp(CC, CC))), 0); E2.add("ex", len(E2.D) - 1, "a", "x")
E3 = Der(); E3.add("prem", AA); E3.add("sf", 0, ("A", 0), nt(AA))
E4 = Der(); E4.add("prem", a1); E4.add("si", 0, "a", "b")
J(fails(E, "proviso", a1) and fails(E2, "proviso", a1) and fails(E3, "missed", AA) and fails(E4, "missed", a1)
  and not valid2(imp(a1, al("x", p("A", "x")))) and not valid2(imp(a1, p("A", "b"))) and not valid2(imp(AA, nt(AA))),
  "closedness is used exactly in cases 4, 5, 6: with an open premise each breaks there, and the conclusions are false")
E = Der(); E.add("prem", a1)
P_ = al(X1, al("x", p("X", "x")))
E = Der(); i = E.add("prem", P_); T = imp(CC, CC)
i = E.by(imp(T, P_), i); i = E.add("allinv", i, "A"); t = E.add("taut", T); i = E.add("mp", t, i)
i = E.add("mp", i, E.add("ax", "all")); drop = E.D[i] == a1
k = E.by(imp(T, a1), i); k = E.add("all", k, "a", "x"); k = E.add("all", k, ("A", 1), "X"); k = E.add("mp", t, k)
J(drop and E.D[k] == P_ and lift(E, P_) is not None, "theorem, both halves: closure to open formula by the rules cited, and back by the all-schema with a derivable antecedent")

# ------------------------------------------------------------------ the page's own formulas
XX = al(X0, p("X")); XY = al(X0, al(("Y", 0), ("and", p("X"), p("Y"))))
def direct():
    E = Der(); c = E.add("taut", imp(XX, XX)); c = E.add("allinv", c, "A")
    q = E.add("sf", c, ("A", 0), ("and", AA, BB)); q = E.add("all", q, ("B", 0), "Y"); q = E.add("all", q, ("A", 0), "X")
    d = E.add("taut", imp(XY, XY)); d = E.add("allinv", d, "A"); d = E.add("allinv", d, "B")
    d = E.by(imp(XY, AA), d); d = E.add("all", d, ("A", 0), "X"); return E.D[E.by(("iff", XX, XY), q, d)], any(E.dep)
J(direct() == (("iff", XX, XY), False), "page 118 r20: (X)X ~ (X)(Y)(X & Y) derived directly by the rules of page 114, without the lemma")
J(not valid2(("iff", AA, ("and", AA, BB))) and valid2(("iff", XX, XY)) and not valid2(("iff", XX, al(X0, ("or", p("X"), nt(p("X")))))),
  "controls: A ~ A & B open is false; r20 is true; the closures of A and of A v not-A are not equivalent")
print(f"{n - bad} of {n} pass")
