"""Referee's own checks, independent of proof/checks and of so.py.
Formulas carry NAMED bound variables (x, y; X, Y), so clashes and renaming are real here.
('p',name,args) ('n',f) ('c'|'d'|'i'|'e',f,g) ('A'|'E',var,f); var = 'x' or ('X',k), k the number of places.
Free variables: a, b, c and A, B, C with 0 or 1 place; proper names 0, Sq."""
import itertools, time
T0 = time.time(); n = bad = 0
def J(ok, s):
    global n, bad
    n += 1; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {s}", flush=True)
class No(Exception): pass
def need(c, w):
    if not c: raise No(w)
p = lambda s, *a: ("p", s, a)
N = lambda f: ("n", f)
I = lambda f, g: ("i", f, g)
C = lambda f, g: ("c", f, g)
D = lambda f, g: ("d", f, g)
Q = lambda q, v, f: (q, v, f)
BI, BF, FI, FF = "xyzuv", "XYZUV", "abc", "ABC"

def names(f, S):                                   # every variable, free or bound
    if f[0] == "p": S.add((f[1], len(f[2]))); S.update(f[2])
    elif f[0] in "AE": S.add(f[1]); names(f[2], S)
    else: [names(g, S) for g in f[1:]]
    return S
def fv(f): return {v for v in names(f, set()) if (v[0] if isinstance(v, tuple) else v) in tuple(FI + FF)}
def rep(f, v, w):                                  # variable v by variable w everywhere (quantifier heads excluded)
    if f[0] == "p":
        if isinstance(v, tuple): return ("p", w[0], f[2]) if (f[1], len(f[2])) == v else f
        return ("p", f[1], tuple(w if a == v else a for a in f[2]))
    if f[0] in "AE": return (f[0], f[1], rep(f[2], v, w))
    return (f[0],) + tuple(rep(g, v, w) for g in f[1:])
def bvs(f, S):
    if f[0] in "AE": S.add(f[1])
    if f[0] != "p": [bvs(g, S) for g in f[1:] if isinstance(g, tuple) and g and g[0] in ("p", "n", "c", "d", "i", "e", "A", "E")]
    return S
def plug(f, v, body, scope=frozenset()):           # formula variable v by body with place mark '*'
    if f[0] == "p":
        if (f[1], len(f[2])) != v: return f
        need(not (bvs(body, set()) & scope), "clash of bound variables")
        return rep(body, "*", f[2][0]) if v[1] else body
    if f[0] in "AE": return (f[0], f[1], plug(f[2], v, body, scope | {f[1]}))
    return (f[0],) + tuple(plug(g, v, body, scope) for g in f[1:])
def atoms(f, S):
    if f[0] in ("p", "A", "E"): S.add(f)
    else: [atoms(g, S) for g in f[1:]]
    return S
def val(f, m):
    k = f[0]
    if k in ("p", "A", "E"): return m[f]
    if k == "n": return not val(f[1], m)
    a, b = val(f[1], m), val(f[2], m)
    return a and b if k == "c" else a or b if k == "d" else (not a or b) if k == "i" else a == b
def taut(f):
    S = sorted(atoms(f, set()), key=str); need(len(S) <= 12, "size")
    return all(val(f, dict(zip(S, b))) for b in itertools.product((0, 1), repeat=len(S)))
def cons(f, *hyp):                                 # one identical formula and detachments
    g = f
    for h in reversed(hyp): g = I(h, g)
    need(taut(g), "no propositional consequence"); return f

def rule(r, a, *D_):
    """the calculus of pages 064 and 114"""
    f = D_[0]
    if r == "mp": need(D_[1][0] == "i" and D_[1][1] == f, "mp"); return D_[1][2]
    if r == "subi": need(a[0] in fv(f), "absent"); return rep(f, a[0], a[1])
    if r == "subf": need(a[0] in fv(f), "absent"); return plug(f, a[0], a[1])
    if r == "ren":                                 # bound variable at one place of the formula
        path, w = a
        def go(g, path, scope):
            if path:
                i = path[0]; return g[:i] + (go(g[i], path[1:], scope | ({g[1]} if g[0] in "AE" else set())),) + g[i+1:]
            need(g[0] in "AE" and isinstance(g[1], tuple) == isinstance(w, tuple), "no sign here")
            need(w not in names(g[2], set()) and w not in scope, "clash"); return (g[0], w, rep(g[2], g[1], w))
        return go(f, path, frozenset())
    need(f[0] == "i", "no implication"); _, l, h = f; v, w = a
    if r == "all": need(v not in fv(l), "proviso"); need(w not in names(h, set()), "clash"); return I(l, Q("A", w, rep(h, v, w)))
    if r == "ex": need(v not in fv(h), "proviso"); need(w not in names(l, set()), "clash"); return I(Q("E", w, rep(l, v, w)), h)
    if r == "allinv": need(h[0] == "A" and h[1] == v and isinstance(v, tuple), "no (X)"); return I(l, rep(h[2], v, w))
    if r == "exinv": need(l[0] == "E" and l[1] == v and isinstance(v, tuple), "no (EX)"); return I(rep(l[2], v, w), h)
    raise No(r)

def lift(P, r, a, L, G):
    """the induction step of answer.md: from the lines P -> G_j (list L) the line P -> G"""
    if r == "mp": return cons(I(P, G), *L)                                       # case 3
    if r in ("subi", "subf"): return rule(r, a, L[0])                            # case 4
    if r == "ren": return rule(r, ((2,) + a[0], a[1]), L[0])                     # case 8
    _, l, h = L[0][2]
    if r in ("all", "allinv"): return cons(I(P, G), rule(r, a, cons(I(C(P, l), h), L[0])))      # cases 5, 7
    return cons(I(P, G), rule(r, a, cons(I(l, I(P, h)), L[0])))                  # cases 6, 7

A0, B0, A1a, A1b, B1a = p("A"), p("B"), p("A", "a"), p("A", "b"), p("B", "a")
Ax, Xx = p("A", "x"), p("X", "x")
def moves(f):
    """all steps with one premise line, over a fixed small stock of terms and formulas"""
    F_ = fv(f)
    for v in F_:
        if isinstance(v, str):
            for t in "abc0":
                if t != v: yield "subi", (v, t)
        elif v[1]:
            for b in (N(p("A", "*")), p("B", "*"), B0, C(p("A", "*"), B1a), Q("A", "x", p("A", "x")), Q("E", "y", p("Sq", "y", "*"))): yield "subf", (v, b)
        else:
            for b in (N(A0), B0, C(A0, B0), Q("A", "x", p("A", "x")), Q("E", ("X", 0), p("X"))): yield "subf", (v, b)
        for w in ("xy" if isinstance(v, str) else (("X", v[1]), ("Y", v[1]))):
            yield "all", (v, w); yield "ex", (v, w)
    if f[0] == "i":
        for g, r in ((f[2], "allinv"), (f[1], "exinv")):
            if g[0] in "AE" and isinstance(g[1], tuple):
                for w in "AB": yield r, (g[1], (w, g[1][1]))
    def paths(g, q):
        if g[0] in "AE":
            for w in ("yz" if isinstance(g[1], str) else (("Y", g[1][1]), ("Z", g[1][1]))): yield "ren", (q, w)
            yield from paths(g[2], q + (2,))
        elif g[0] != "p":
            for i, h in enumerate(g[1:], 1): yield from paths(h, q + (i,))
    yield from paths(f, ())
def size(f): return 1 if f[0] == "p" else 1 + size(f[2]) if f[0] in "AE" else 1 + sum(map(size, f[1:]))
QQ = I(p("C"), p("C"))
def basics(P): return [I(Q("A", "x", Ax), A1a), I(A1a, Q("E", "x", Ax)), QQ, I(QQ, I(A0, A0)), I(P, P), I(P, I(QQ, P)), I(A1a, D(A1a, B0))]
def grow(P, levels, cap):
    """every formula reached from P and the basic formulas in so many rounds (each round: every rule on every line)"""
    seen = {P: None}
    for b in basics(P): seen.setdefault(b, "basic")
    new = list(seen)
    for _ in range(levels):
        out = {}
        for f in new:
            for r, a in moves(f):
                try: g = rule(r, a, f)
                except No: continue
                if size(g) <= 14 and g not in seen: out.setdefault(g, (r, a, f))
        old = list(seen)
        for f in old:
            if f[0] == "i" and f[1] in seen and f[2] not in seen: out.setdefault(f[2], ("mp", (), f[1], f))
        for g in out:
            if len(seen) >= cap: break
            seen[g] = out[g]
        new = list(out)[:cap]
        if len(seen) >= cap: break
    return seen

# ---------- truth in domains of 1 and 2 things (all formula variables over all predicates)
def rng(v, d):
    if isinstance(v, str): return range(d)
    T = list(itertools.product(range(d), repeat=v[1])); return [frozenset(t for t, b in zip(T, bb) if b) for bb in itertools.product((0, 1), repeat=len(T))]
def ev(f, d, m):
    k = f[0]
    if k == "p": return tuple(m[a] for a in f[2]) in m[(f[1], len(f[2]))]
    if k == "n": return not ev(f[1], d, m)
    if k in "AE": return (all if k == "A" else any)(ev(f[2], d, {**m, f[1]: o}) for o in rng(f[1], d))
    if k == "c": return ev(f[1], d, m) and ev(f[2], d, m)
    if k == "d": return ev(f[1], d, m) or ev(f[2], d, m)
    if k == "i": return not ev(f[1], d, m) or ev(f[2], d, m)
    return ev(f[1], d, m) == ev(f[2], d, m)
def interp(d):
    for sq in rng(("Sq", 2), d):
        for z in range(d): yield {("Sq", 2): sq, "0": z}
MOD = [(d, m) for d in (1, 2) for i, m in enumerate(interp(d)) if d == 1 or i % 5 == 0]
def clo(f):
    """closure by all-signs, with fresh bound names u0, u1, ..."""
    for i, v in enumerate(sorted(fv(f), key=str)):
        w = f"u{i}" if isinstance(v, str) else (f"U{i}", v[1]); f = Q("A", w, rep(f, v, w))
    return f
def true_in(f): return tuple(ev(f, d, m) for d, m in MOD)
def holds(f): return all(true_in(f))

J(all(map(taut, (I(B0, I(A0, B0)), I(A0, A0), I(I(A0, B0), I(I(A0, I(B0, p("C"))), I(A0, p("C"))))))) and not taut(I(A0, N(A0))), "own truth tables: cases 1, 2, 3")

closed = [Q("A", "x", Q("A", ("X", 1), Xx)), Q("A", ("X", 0), p("X")), Q("A", ("X", 1), Q("E", "x", D(Xx, p("X", "0")))),
          Q("E", "x", Q("A", "y", N(p("Sq", "x", "y")))), Q("E", ("X", 1), C(Q("E", "x", Xx), Q("E", "x", N(Xx)))), p("Sq", "0", "0")]
steps = {}; ok = True; tot = 0; sem = 0; semok = True
for P in closed:
    S = grow(P, 3, 1500); tP = true_in(P)
    for G, how in S.items():
        if how in (None, "basic"):
            cons(I(P, G), *([] if G == P else [G])); continue
        r, a, *par = how; tot += 1; steps[r] = steps.get(r, 0) + 1
        try: ok &= lift(P, r, a, [I(P, g) for g in par], G) == I(P, G)
        except No as e: ok = False; print("    ", r, a, par, e)
    for G in [g for g in list(S)[::9] if len(fv(g)) <= 3]:
        sem += 1; semok &= all(not x or y for x, y in zip(tP, true_in(clo(G))))
J(ok and min(steps.get(r, 0) for r in ("mp", "subi", "subf", "all", "ex", "allinv", "exinv", "ren")) > 0,
  f"Lemma, induction step: {tot} derived lines from 6 closed premises, named bound variables: P -> G follows each time; " + " ".join(f"{k}:{v}" for k, v in sorted(steps.items())))
J(semok, f"Lemma, by truth: P -> closure of G true in {len(MOD)} structures (0, Sq) with 1 or 2 things, for {sem} of these lines (every ninth, at most 3 free variables)")

# ---------- open premises: the statement itself, left to right
opened = [A0, A1a, C(A1a, B0), D(A1a, A1b), I(A1a, Q("A", "x", Ax)), I(A1a, A1b), Q("E", "x", Ax), C(A1a, B1a), D(A0, N(A0)), I(Q("E", ("X", 1), C(p("X", "a"), A1a)), B0)]
ok = True; tot = diff = eq = 0
for P in opened:
    S = [g for g in grow(P, 2, 400) if len(fv(g)) <= 3]; cP = true_in(clo(P))
    for G in S:
        tot += 1; cG = true_in(clo(G)); ok &= all(not x or y for x, y in zip(cP, cG)); diff += not holds(clo(I(P, G)))
J(ok and diff > 0, f"Theorem, left to right, by truth: {tot} formulas derived from 10 open premises: closure implies closure in the same structures; the open implication itself fails for {diff}")

# ---------- open premise in the induction: which cases break
def breaks(P, r, a, G0):
    G = rule(r, a, G0)
    try: return lift(P, r, a, [I(P, G0)], G) != I(P, G)
    except No as e: return "proviso" in str(e)
J(breaks(A1a, "all", ("a", "x"), I(QQ, A1a)) and breaks(A1a, "ex", ("a", "x"), I(N(A1a), N(QQ))) and breaks(A0, "subf", (("A", 0), N(A0)), A0)
  and breaks(A1a, "subi", ("a", "b"), A1a), "with an open premise the steps of cases 4, 5 and also 6 break: case 6 needs 'P closed' too")
J(not holds(clo(I(A1a, Q("A", "x", Ax)))) and not holds(clo(I(A0, N(A0)))) and not holds(clo(I(A1a, A1b))), "and the conclusions are false in 1 or 2 things")

# ---------- no renaming of P needed under the scope condition
P = closed[0]; g = I(P, I(A0, A0)); s = rule("subf", (("A", 0), Q("A", "x", p("B", "x"))), g)
J(s == I(P, I(Q("A", "x", p("B", "x")), Q("A", "x", p("B", "x")))), "case 8: a bound x put into G beside a bound x of P meets no scope of P; no clash")

# ---------- propositional calculus, complete: both directions for every pair of truth functions of A, B
rows = list(itertools.product((0, 1), repeat=2))
def dnf(t):
    f = None
    for (x, y), b in zip(rows, t):
        if b: c = C(A0 if x else N(A0), B0 if y else N(B0)); f = c if f is None else D(f, c)
    return f or C(A0, N(A0))
fs = [dnf(t) for t in itertools.product((0, 1), repeat=4)]
def gets(f, g):                                    # g out of f: identical, or by substitution of identical/contradictory formulas
    if taut(g): return True
    for s in itertools.product((QQ, N(QQ)), repeat=2):
        h = plug(plug(f, ("A", 0), p("Z")), ("B", 0), s[1]); h = plug(h, ("Z", 0), s[0])
        if taut(I(h, g)): return True
    return False
ok = True; pairs = 0
for f in fs:
    for g in fs:
        pairs += 1; ok &= (gets(f, g) and gets(g, f)) == holds(("e", clo(f), clo(g)))
J(ok and pairs == 256, f"propositional formulas in A, B, all {pairs} pairs of truth functions: derivable from each other exactly when the closures are equivalent")

# ---------- the page
al = lambda f: clo(f)
J(holds(("e", Q("A", ("X", 0), p("X")), Q("A", ("X", 0), Q("A", ("Y", 0), C(p("X"), p("Y")))))) and not holds(clo(("e", A0, C(A0, B0)))),
  "r19-r20: the closures of A and A & B are equivalent, the open formulas are not")
f3, f5 = C(A1a, B1a), C(C(A1a, p("B", "b")), p("C"))
J(holds(("e", clo(f3), clo(f5))) and not holds(clo(("e", f3, f5))), "r16-r18, sample A(a)&B(a) and A(a)&B(b)&C: the same")
print(f"{n - bad} of {n} pass, {time.time() - T0:.1f} s")
