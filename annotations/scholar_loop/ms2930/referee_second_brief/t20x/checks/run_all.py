"""Referee's checks for item 12 (R270).  Own code; bound variables carry NAMES, so that renaming (case 8) is a real rule.
Formulas: ('P',(name,arity),args) ('not',f) ('imp'|'and'|'iff',f,g) ('all'|'ex',v,f); v is 'x' or ('X',arity)."""
import itertools as it, random, collections
n = bad = 0
def J(ok, s):
    global n, bad
    n += 1; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {s}")
class No(Exception): pass
def need(c, w):
    if not c: raise No(w)
def P(a, *x): return ("P", (a, len(x)), x)
imp = lambda a, b: ("imp", a, b)
conj = lambda a, b: ("and", a, b)
neg = lambda a: ("not", a)
Q = ("all", "ex")
def occ(f):
    if f[0] == "P": return {f[1]} | set(f[2])
    if f[0] in Q: return {f[1]} | occ(f[2])
    return set().union(*map(occ, f[1:]))
def bnd(f):
    if f[0] == "P": return set()
    if f[0] in Q: return {f[1]} | bnd(f[2])
    return set().union(*map(bnd, f[1:]))
def free(f, B=frozenset()):
    if f[0] == "P": return ({f[1]} | set(f[2])) - B
    if f[0] in Q: return free(f[2], B | {f[1]})
    return set().union(*(free(g, B) for g in f[1:]))
def wf(f, B=frozenset()):
    if f[0] in Q: need(f[1] not in B, "nested same variable"); wf(f[2], B | {f[1]})
    elif f[0] != "P":
        for g in f[1:]: wf(g, B)
    return f
def rep(f, v, w):
    """variable v by variable w, everywhere"""
    if f[0] == "P": return ("P", w if f[1] == v else f[1], tuple(w if a == v else a for a in f[2]))
    if f[0] in Q: return (f[0], f[1], rep(f[2], v, w))
    return (f[0],) + tuple(rep(g, v, w) for g in f[1:])
def put(f, v, p, body):
    """formula variable v(p) by body"""
    if f[0] == "P":
        if f[1] != v: return f
        need(not set(f[2]) & bnd(body), "capture"); return rep(body, p, f[2][0]) if v[1] else body
    if f[0] in Q: return (f[0], f[1], put(f[2], v, p, body))
    return (f[0],) + tuple(put(g, v, p, body) for g in f[1:])
def at(f, path, h): return h(f) if not path else f[:path[0]] + (at(f[path[0]], path[1:], h),) + f[path[0]+1:]
def ren(f, w):
    need(f[0] in Q, "no quantifier"); need(w not in occ(f) and isinstance(w, str) == isinstance(f[1], str) and (isinstance(w, str) or w[1] == f[1][1]), "bad new name")
    return (f[0], w, rep(f[2], f[1], w))
def atoms(f, S):
    if f[0] in ("not", "imp", "and", "iff"): [atoms(g, S) for g in f[1:]]
    else: S.add(f)
    return S
def val(f, v):
    k = f[0]
    if k == "not": return not val(f[1], v)
    if k == "imp": return not val(f[1], v) or val(f[2], v)
    if k == "and": return val(f[1], v) and val(f[2], v)
    if k == "iff": return val(f[1], v) == val(f[2], v)
    return v[f]
def taut(f):
    S = list(atoms(f, set())); need(len(S) < 13, "big")
    return all(val(f, dict(zip(S, b))) for b in it.product((0, 1), repeat=len(S)))
Ax = P("A", "x"); Aa = P("A", "a")
AX = {1: imp(("all", "x", Ax), Aa), 2: imp(Aa, ("ex", "x", Ax))}
def step(r, a, D):
    if r == "prem": return a[0]
    if r == "taut": need(taut(a[0]), "not identical"); return wf(a[0])
    if r == "ax": return AX[a[0]]
    if r == "mp": need(D[a[1]][0] == "imp" and D[a[1]][1] == D[a[0]], "mp"); return D[a[1]][2]
    f = D[a[0]]
    if r == "ren": return wf(at(f, a[1], lambda g: ren(g, a[2])))
    if r == "subi": return rep(f, a[1], a[2])
    if r == "subf": return wf(put(f, *a[1:]))
    need(f[0] == "imp", "no implication"); _, l, g = f
    if r == "all": need(a[1] not in free(l), "all: variable in antecedent"); need(a[2] not in occ(g), "x occurs"); return imp(l, ("all", a[2], rep(g, a[1], a[2])))
    if r == "ex": need(a[1] not in free(g), "ex: variable in consequent"); need(a[2] not in occ(l), "x occurs"); return imp(("ex", a[2], rep(l, a[1], a[2])), g)
    if r == "allinv": need(g[0] == "all" and not isinstance(g[1], str) and g[1][1] == a[1][1], "no (X)"); return imp(l, rep(g[2], g[1], a[1]))
    if r == "exinv": need(l[0] == "ex" and not isinstance(l[1], str) and l[1][1] == a[1][1], "no (EX)"); return imp(rep(l[2], l[1], a[1]), g)
    raise No(r)
class Der:
    def __init__(s): s.S = []; s.D = []
    def add(s, r, *a): f = step(r, a, s.D); s.S.append((r, a)); s.D.append(f); return len(s.D) - 1
    def by(s, f, *ix):
        g = f
        for i in reversed(ix): g = imp(s.D[i], g)
        k = s.add("taut", g)
        for i in ix: k = s.add("mp", i, k)
        return k
def recheck(E):
    D = []
    for r, a in E.S:
        need(all(0 <= i < len(D) for i in (a[:2] if r == "mp" else a[:1] if r not in ("prem", "taut", "ax") else ())), "order"); D.append(step(r, a, D))
    return D == E.D and not any(r == "prem" for r, _ in E.S)
def lift(E, p):
    """the eight cases of answer.md, written anew; line k of E becomes p -> line k"""
    L = Der(); m = []
    for (r, a), f in zip(E.S, E.D):
        if r == "prem": j = L.add("taut", imp(p, p))
        elif r in ("taut", "ax"): j = L.by(imp(p, f), L.add(r, *a))
        elif r == "mp": j = L.by(imp(p, f), m[a[0]], m[a[1]])
        elif r in ("subi", "subf"): j = L.add(r, m[a[0]], *a[1:])
        elif r == "ren": j = L.add("ren", m[a[0]], (2,) + a[1], a[2])
        else:
            _, l, g = E.D[a[0]]
            j = L.by(imp(conj(p, l), g) if r[:3] == "all" else imp(l, imp(p, g)), m[a[0]])
            j = L.by(imp(p, f), L.add(r, j, *a[1:]))
        need(L.D[j] == imp(p, f), "wrong line in case " + r); m.append(j)
    return L
# ---- truth in finite domains
def preds(d, k): return [frozenset(s) for m in range(d**k + 1) for s in it.combinations(list(it.product(range(d), repeat=k)), m)]
def ev(f, d, I):
    k = f[0]
    if k == "P": return tuple(I[a] for a in f[2]) in I[f[1]]
    if k in Q: return (all if k == "all" else any)(ev(f[2], d, {**I, f[1]: t}) for t in (range(d) if isinstance(f[1], str) else preds(d, f[1][1])))
    if k == "not": return not ev(f[1], d, I)
    x, y = ev(f[1], d, I), ev(f[2], d, I)
    return {"imp": not x or y, "and": x and y, "iff": x == y}[k]
def true(f, N=2):
    V = sorted(free(f), key=str)
    return all(ev(f, d, dict(zip(V, t))) for d in range(1, N+1) for t in it.product(*[range(d) if isinstance(v, str) else preds(d, v[1]) for v in V]))
def raises(g):
    try: g()
    except No as e: return str(e)

# J01-J03  case 6 of the lemma: what the cited condition gives, and what it does not
C = P("C"); X1 = ("X", 1); X0 = ("X", 0); A0 = ("A", 0); A1 = ("A", 1)
E = Der(); i = E.add("prem", Aa); i = E.by(imp(neg(Aa), C), i); E.add("ex", i, "a", "x")
J("a" not in free(C) and raises(lambda: lift(E, Aa)) == "ex: variable in consequent" and not true(imp(Aa, E.D[-1])),
  "case 6, thing-variable: P = A(a), step ~A(a)->C to (Ex)~A(x)->C meets the step's own condition; the lift is blocked and P->G is false")
E = Der(); i = E.add("prem", P("A")); i = E.by(imp(neg(P("A")), C), i); E.add("ex", i, A0, X0)
J(A0 not in free(C) and raises(lambda: lift(E, P("A"))) == "ex: variable in consequent" and not true(imp(P("A"), E.D[-1])),
  "case 6, formula variable: P = A, ~A->C to (EX)~X->C: the same failure")
at6 = [Aa, P("B", "a"), C, neg(Aa), P("A", "b"), conj(Aa, C), ("all", "y", P("A", "y")), ("ex", "y", neg(P("A", "y")))]
seen = fails = openfails = 0
for p, v, u in it.product(at6, at6, at6):
    if "a" in free(u): continue
    before = imp(p, imp(v, u)); after = imp(p, imp(("ex", "x", rep(v, "a", "x")), u))
    if not true(before): continue
    seen += 1; f = not true(after)
    if f: openfails += "a" in free(p); fails += "a" not in free(p)
J(fails == 0 and openfails > 0, f"case 6 on all triples P,V,U from 8 formulas with a not in U: {seen} true premises P->(V->U); failures with a not in P: {fails}, with a in P: {openfails}")

# J04-J06  the induction on random derivations with named bound variables and renaming
prem = [("all", X1, ("all", "x", P("X", "x"))), ("all", X1, ("ex", "x", imp(P("X", "x"), P("X", "x")))), ("ex", "x", ("all", "y", imp(P("R", "x"), P("R", "y")))),
        ("all", X0, imp(P("X"), P("X"))), ("ex", X1, ("ex", "x", P("X", "x")))]
prem[2] = ("ex", X1, prem[2]); prem[2] = rep(prem[2], ("R", 1), X1)
base = [Aa, P("B", "b"), C, P("B", "a"), ("all", "x", Ax), ("ex", "y", P("B", "y")), ("ex", X1, P("X", "a")), ("all", X0, P("X")), imp(Aa, P("A", "b"))]
def rnd(seed):
    R = random.Random(seed); p = R.choice(prem); E = Der(); E.add("prem", p)
    for _ in range(300):
        if len(E.D) >= 24: break
        i = R.randrange(len(E.D)); g = E.D[i]; r = R.choice("taut mp mp subi subf all ex allinv exinv ax ren ren weak chain".split())
        try:
            if r == "taut": a, b = R.choice(base), R.choice(base); E.add(r, R.choice([imp(a, a), imp(conj(a, b), a), imp(a, imp(b, a)), imp(a, imp(neg(a), b))]))
            elif r == "weak": E.by(imp(R.choice(base), g), i)
            elif r == "chain" and p in E.D: E.by(imp(neg(p), R.choice(base)), 0)
            elif r == "ax": E.add(r, R.choice((1, 2)))
            elif r == "mp":
                c = [(x, y) for x, f in enumerate(E.D) for y, h in enumerate(E.D) if h[0] == "imp" and h[1] == f]
                if c: E.add(r, *R.choice(c))
            elif r == "subi" and "a" in free(g): E.add(r, i, "a", "b")
            elif r == "subf":
                v = R.choice([A1, ("B", 1), ("C", 0)])
                if v in free(g): E.add(r, i, v, "p", rep(R.choice(base), "a", "p") if v[1] else R.choice(base))
            elif r in ("all", "ex"):
                v, x = R.choice([("a", "x"), ("a", "z"), ("b", "y"), (A1, X1), (("B", 1), ("Y", 1)), (("C", 0), ("Z", 0))]); E.add(r, i, v, x)
            elif r in ("allinv", "exinv"): E.add(r, i, R.choice([A1, ("B", 1), ("C", 0)]))
            elif r == "ren":
                paths = []
                def walk(f, q):
                    if f[0] in Q: paths.append((q, f[1])); walk(f[2], q + (2,))
                    elif f[0] != "P": [walk(h, q + (k,)) for k, h in enumerate(f[1:], 1)]
                walk(g, ())
                if paths: q, v = R.choice(paths); E.add(r, i, q, R.choice("xyzuw") if isinstance(v, str) else (R.choice("XYZU"), v[1]))
        except No: pass
    return E, p
cnt = collections.Counter(); ok = sem = True; N = 300; sm = 0; dep = 0; why = ""
for s in range(N):
    E, p = rnd(s)
    try: L = lift(E, p); ok &= recheck(L) and L.D[-1] == imp(p, E.D[-1])
    except No as e: ok = False; why = str(e)
    cnt.update(r for r, _ in E.S)
    for f in E.D:
        if len(free(f)) <= 3 and sm < 1500: sm += 1; sem &= true(imp(p, f)); dep += not true(f)
RR = "prem taut ax mp subi subf ren all ex allinv exinv".split()
J(ok and min(cnt[r] for r in RR) >= 20, f"{N} random derivations from closed P lifted by the eight cases, bound variables named: " + " ".join(f"{r}:{cnt[r]}" for r in RR) + " " + why)
J(sem and dep > 20, f"P -> G true in 1 and 2 things for {sm} lines of these derivations; {dep} of the lines are false without P")

# J06  the example of r19-r20 through the lemma, with my lifter
AB = conj(P("A"), P("B")); T = imp(P("Q"), P("Q")); clA = ("all", X0, P("X")); clB = ("all", X0, ("all", ("Y", 0), conj(P("X"), P("Y"))))
def drop(E, i, v): j = E.add("allinv", E.by(imp(T, E.D[i]), i), v); return E.by(E.D[j][2], j)
def gen(E, i, v, x): j = E.add("all", E.by(imp(T, E.D[i]), i), v, x); return E.by(E.D[j][2], j)
E = Der(); i = drop(E, E.add("prem", clA), A0); i = E.add("subf", i, A0, None, AB); i = gen(E, gen(E, i, ("B", 0), ("Y", 0)), A0, X0); L1 = lift(E, clA)
E2 = Der(); i = drop(E2, drop(E2, E2.add("prem", clB), A0), ("B", 0)); i = gen(E2, E2.by(P("A"), i), A0, X0); L2 = lift(E2, clB)
J(recheck(L1) and recheck(L2) and L1.D[-1] == imp(clA, clB) and L2.D[-1] == imp(clB, clA) and true(("iff", clA, clB)) and not true(("iff", P("A"), AB)),
  "r19-r20: both implications between (X)X and (X)(Y)(X & Y) derived without premise; the open formulas are not equivalent")

# J07  the statement on every pair of truth functions of A, B (all propositional formulas in two variables)
V2 = list(it.product((0, 1), repeat=2)); FN = list(it.product((0, 1), repeat=4)); ap = lambda f, a, b: f[2*a+b]
def conseq(f):
    inst = [tuple(ap(f, g[k], h[k]) for k in range(4)) for g in FN for h in FN]        # all substitutions
    m = tuple(min(x[k] for x in inst) for k in range(4)); return {g for g in FN if all(g[k] >= m[k] for k in range(4))}
K = {f: conseq(f) for f in FN}
pairs = [(f, g) for f in FN for g in FN]
J(all((g in K[f] and f in K[g]) == (all(f) == all(g)) for f, g in pairs), f"statement on all {len(pairs)} pairs of truth functions of A,B: deductively equal (substitution + inference) exactly when (X)(Y)F ~ (X)(Y)G")
# J08  necessity of 'closed' in cases 4 and 5
J(not true(imp(P("A"), neg(P("A")))) and not true(imp(Aa, ("all", "x", Ax))), "cases 4 and 5 fail for an open premise too: A -> ~A and A(a) -> (x)A(x) have countermodels")
print(f"{n-bad} of {n} pass")
