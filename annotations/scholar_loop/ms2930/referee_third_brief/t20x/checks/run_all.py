"""Referee's own checks for item 12 (page 118, r15-r18).  Uses no code of the first reader.
Formulas have NAMED bound variables.  ('P',name,args) ('not',f) ('imp',f,g) ('and',f,g) ('iff',f,g) ('all'|'ex',var,f)
Names: a b free things, x y z bound things, 0 a proper name; A B free nullary, F G free unary formula variables,
X bound nullary, Y bound unary formula variable (primes give fresh ones)."""
import itertools, collections, sys
n = good = 0
def J(ok, s):
    global n, good
    n += 1; good += bool(ok); print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {s}")

# ---------- 1. the statement itself, complete for formula variables without argument
def truthfns(k): return range(2 ** (2 ** k))
def subst(f, k, gs, m):
    """f a truth function of k letters (bit mask), gs k functions of m letters: the function f(gs) of m letters"""
    r = 0
    for v in range(2 ** m):
        i = sum(((g >> v) & 1) << j for j, g in enumerate(gs))
        r |= ((f >> i) & 1) << v
    return r
def meet(f, k, m, pool):
    """conjunction of the substitution instances of f; what is derivable from f is what this conjunction implies"""
    r = 2 ** (2 ** m) - 1
    for gs in itertools.product(pool, repeat=k): r &= subst(f, k, gs, m)
    return r
def closed_true(f, k):                          # (X)(Y).. f, read with the letters running over the two truth values
    return all((f >> v) & 1 for v in range(2 ** k))
full = {f: meet(f, 2, 2, truthfns(2)) for f in truthfns(2)}
bad = both = 0
for f in truthfns(2):
    for g in truthfns(2):
        ded = (full[f] & ~g) == 0 and (full[g] & ~f) == 0
        both += ded; bad += ded != (closed_true(f, 2) == closed_true(g, 2))
J(bad == 0, f"statement, all 256 pairs of truth functions of A,B, all substitutions: deductively equal iff closures equivalent ({both} equal pairs)")
def letters(m): return [0, 2 ** (2 ** m) - 1] + [sum(((v >> j) & 1) << v for v in range(2 ** m)) for j in range(m)]
f3 = {f: meet(f, 2, 3, letters(3)) for f in truthfns(2)}       # instances in A,B,C
g2 = {g: meet(g, 3, 2, letters(2)) for g in truthfns(3)}       # instances in A,B
bad = sum(((f3[f] & ~g) == 0 and (g2[g] & ~f) == 0) != (closed_true(f, 2) == closed_true(g, 3)) for f in truthfns(2) for g in truthfns(3))
J(bad == 0, "statement in the page's shape (X)(Y)A ~ (X)(Y)(Z)B: all 4096 pairs of a function of A,B and one of A,B,C (substituting letters and constants)")

# ---------- formulas
P = lambda s, *a: ("P", s, a)
imp = lambda f, g: ("imp", f, g); conj = lambda f, g: ("and", f, g); no = lambda f: ("not", f)
ar = lambda v: 1 if v[0] in "FGY" else 0
isP = lambda v: v[0].isupper()
def names(f, S=None):
    S = set() if S is None else S
    if f[0] == "P": S.add(f[1]); S.update(f[2])
    elif f[0] in ("all", "ex"): S.add(f[1]); names(f[2], S)
    else:
        for g in f[1:]: names(g, S)
    return S
def free(f):
    if f[0] == "P": return {f[1], *f[2]} - {"0"}
    if f[0] in ("all", "ex"): return free(f[2]) - {f[1]}
    return set().union(*(free(g) for g in f[1:]))
def ren(f, u, v):
    """free u by v"""
    if f[0] == "P": return ("P", v if f[1] == u else f[1], tuple(v if t == u else t for t in f[2]))
    if f[0] in ("all", "ex"): return f if f[1] == u else (f[0], f[1], ren(f[2], u, v))
    return (f[0],) + tuple(ren(g, u, v) for g in f[1:])
def put(f, u, body):
    """formula variable u by body; its argument is written p in body (bodies have no bound variables: no capture)"""
    if f[0] == "P": return (ren(body, "p", f[2][0]) if f[2] else body) if f[1] == u else f
    if f[0] in ("all", "ex"): return f if f[1] == u else (f[0], f[1], put(f[2], u, body))
    return (f[0],) + tuple(put(g, u, body) for g in f[1:])
def bind(q, u, f):
    c = ("Y" if ar(u) else "X") if isP(u) else "x"; used = names(f)
    v = c if c not in used else next(w for w in ([c + "'" * i for i in range(1, 9)]) if w not in used)
    return (q, v, ren(f, u, v))
def split(f, S):
    if f[0] in ("P", "all", "ex"): S.add(f)
    else:
        for g in f[1:]: split(g, S)
    return S
def pv(f, I):
    if f in I: return I[f]
    k = f[0]
    if k == "not": return not pv(f[1], I)
    a, b = pv(f[1], I), pv(f[2], I)
    return (not a or b) if k == "imp" else (a and b) if k == "and" else a == b
def taut(f):
    S = sorted(split(f, set()), key=str)
    return all(pv(f, dict(zip(S, b))) for b in itertools.product((False, True), repeat=len(S)))
def dom(v, N):
    if not isP(v): return range(N)
    return (False, True) if not ar(v) else [frozenset(i for i in range(N) if m >> i & 1) for m in range(2 ** N)]
def ev(f, N, I):
    k = f[0]
    if k == "P": return I[f[2][0]] in I[f[1]] if f[2] else I[f[1]]
    if k == "not": return not ev(f[1], N, I)
    if k in ("all", "ex"): return (all if k == "all" else any)(ev(f[2], N, {**I, f[1]: d}) for d in dom(f[1], N))
    a = ev(f[1], N, I)
    if k == "imp": return not a or ev(f[2], N, I)
    if k == "and": return a and ev(f[2], N, I)
    return a == ev(f[2], N, I)
memo = {}
def valid(f):
    """true in 1 and 2 things for all values of what is free"""
    if f not in memo:
        V = sorted(free(f))
        memo[f] = all(ev(f, N, {"0": 0, **dict(zip(V, c))}) for N in (1, 2) for c in itertools.product(*(dom(v, N) for v in V)))
    return memo[f]

# ---------- the rules, each as a partial function
def r_all(f, u): return imp(f[1], bind("all", u, f[2])) if f[0] == "imp" and u not in free(f[1]) else None
def r_ex(f, u): return imp(bind("ex", u, f[1]), f[2]) if f[0] == "imp" and u not in free(f[2]) else None
def r_allinv(f, u): return imp(f[1], ren(f[2][2], f[2][1], u)) if f[0] == "imp" and f[2][0] == "all" and isP(f[2][1]) and ar(f[2][1]) == ar(u) else None
def r_exinv(f, u): return imp(ren(f[1][2], f[1][1], u), f[2]) if f[0] == "imp" and f[1][0] == "ex" and isP(f[1][1]) and ar(f[1][1]) == ar(u) else None
def r_sub(f, u, t): return put(f, u, t) if isP(u) else ren(f, u, t)
A, B, Fa, Fb, Ga = P("A"), P("B"), P("F", "a"), P("F", "b"), P("G", "a")
AXALL, AXEX = imp(("all", "x", P("F", "x")), Fa), imp(Fa, ("ex", "x", P("F", "x")))
FREE = ("a", "b", "A", "F", "G")
TERMS = [("a", "b"), ("a", "0"), ("b", "a"), ("A", no(A)), ("A", Fa), ("F", no(P("F", "p"))), ("F", P("G", "p")), ("F", Fb), ("G", conj(P("F", "p"), A))]
def size(f): return 1 if f[0] == "P" else 1 + sum(size(g) for g in f[1:] if isinstance(g, tuple))

def successors(D):
    """every one-step result from the list D, with (rule, sources, data)"""
    S = set(D)
    for f in D:
        if f[0] == "imp" and f[1] in S: yield f[2], ("mp", (f[1], f), None)
        for u, t in TERMS:
            if u in free(f): yield r_sub(f, u, t), ("sub", (f,), (u, t))
        for u in FREE:
            for nm, r in (("all", r_all), ("ex", r_ex)):
                if u in free(f):
                    g = r(f, u)
                    if g: yield g, (nm, (f,), u)
            if isP(u):
                for nm, r in (("allinv", r_allinv), ("exinv", r_exinv)):
                    g = r(f, u)
                    if g: yield g, (nm, (f,), u)
def lifted(p, g, why):
    """the case of the Lemma: from p -> sources to p -> g by the listed calculation; True if every line is allowed"""
    nm, src, x = why; I = lambda h: imp(p, h)
    if nm == "mp": return taut(imp(I(src[0]), imp(I(src[1]), I(g))))
    if nm == "sub": return r_sub(I(src[0]), *x) == I(g)
    f = src[0]; rule = dict(all=r_all, ex=r_ex, allinv=r_allinv, exinv=r_exinv)[nm]
    mid = imp(conj(p, f[1]), f[2]) if nm in ("all", "allinv") else imp(f[1], imp(p, f[2]))
    if not taut(imp(I(f), mid)): return False
    h = rule(mid, x)
    return h is not None and taut(imp(h, I(g)))
Yx = P("Y", "x")
START = [AXALL, AXEX, imp(Fa, Fa), imp(conj(Fa, A), Fa), imp(A, A), imp(("all", "Y", P("Y", "a")), ("all", "Y", P("Y", "a"))),
         imp(("ex", "Y", conj(P("Y", "a"), A)), ("ex", "Y", conj(P("Y", "a"), A)))]
def derive(p, levels, cap):
    """all formulas reachable from p and the basic formulas START in so many rounds (B -> p and F(a) -> p, which follow from p, are put in
    at the start; formulas over size 12 are not used further, and at most cap formulas are)"""
    D = [p] + START + [imp(B, p), imp(Fa, p), imp(p, p), imp(p, imp(A, p))]; seen = dict.fromkeys(D); steps = []
    for _ in range(levels):
        new = []
        for g, why in successors(D):
            steps.append((g, why))
            if g not in seen and size(g) <= 12: seen[g] = None; new.append(g)
        D = (D + new)[:cap]
    return steps
CLOSED = [("all", "Y", ("all", "x", Yx)), ("all", "X", P("X")), ("ex", "x", ("all", "Y", imp(Yx, P("Y", "0")))),
          ("all", "Y", ("ex", "x", Yx)), ("all", "Y", imp(P("Y", "0"), ("all", "x", Yx)))]
cnt = collections.Counter(); ok = sem = True
for p in CLOSED:
    assert not free(p)
    for g, why in derive(p, 3, 700):
        cnt[why[0]] += 1; ok &= bool(lifted(p, g, why)); sem &= valid(imp(p, g))
J(ok and all(cnt[r] > 50 for r in ("mp", "sub", "all", "ex", "allinv", "exinv")),
  f"Lemma, cases 3-7, named bound variables: every step of a bounded three-round search from {len(CLOSED)} closed premises lifts; " + " ".join(f"{k}:{v}" for k, v in sorted(cnt.items())))
J(sem, "Lemma: for each of these steps P -> G is true in all domains with 1 and 2 things")

# ---------- case 6: what its cited reason gives
p, given = no(Fa), imp(Fa, A)
J(taut(imp(p, imp(given[1], ("P", "A", ())))) and "a" not in free(A) and r_ex(given, "a") is not None
  and r_ex(imp(Fa, imp(p, A)), "a") is None and not valid(imp(p, r_ex(given, "a"))),
  "case 6, P = not-F(a) open: the given step F(a)->A to (Ex)F(x)->A keeps its condition, yet a is in P->A, the schema is barred, and P -> ((Ex)F(x)->A) is false in 2 things")
bad = 0; tot = 0
for p in CLOSED:
    for g, why in derive(p, 2, 700):
        if why[0] == "ex":
            tot += 1; bad += why[2] in free(imp(p, why[1][0][2]))
J(bad == 0 and tot > 50, f"case 6 mended: with P closed the variable is absent from P -> U in all {tot} there-is steps of the search")
OPEN = [no(Fa), Fa, A, imp(A, Fb)]
c = collections.Counter(); fails = collections.Counter()
for p in OPEN:
    for g, why in derive(p, 2, 400):
        c[why[0]] += 1; fails[why[0]] += not lifted(p, g, why)
J(fails["sub"] and fails["all"] and fails["ex"] and not fails["allinv"] and not fails["exinv"] and not fails["mp"],
  f"open premises: cases 4, 5 AND 6 fail ({fails['sub']}, {fails['all']}, {fails['ex']} times), cases 3 and 7 never: 'closed' is needed in case 6 too")

# ---------- the theorem, direction =>, by truth in small domains
def cl(f):
    for u in sorted(free(f)): f = bind("all", u, f)
    return f
bad = tot = 0
for p in OPEN + [conj(Fa, Ga), imp(Fa, Fb), conj(Fa, conj(Fb, A))]:
    for g in {g for g, _ in derive(p, 2, 400)}: tot += 1; bad += not valid(imp(cl(p), cl(g)))
J(bad == 0, f"Theorem =>: for {tot} formulas B derived from 7 open premises A, clA -> clB is true in 1 and 2 things")
print(f"{good} of {n} pass")
sys.exit(good != n)
