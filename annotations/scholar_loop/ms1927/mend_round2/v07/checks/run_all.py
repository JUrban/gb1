"""Pages 91-92: lists for each quantifier, and an elimination that ends.  python -I -B checks/run_all.py"""
import os, sys, itertools, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ptree import *
C = []
def claim(n, w):
    def g(f): C.append((n, w, f)); return f
    return g
a, x, y = V("a"), V("x"), V("y"); T0 = eq(Z, Z); N0 = ("ax", T0)
T1 = eq(s(Z), s(Z)); N1 = ("ax", T1); T2 = eq(s(s(Z)), s(s(Z))); N2 = ("ax", T2)     # with T0 three different right formulas
def mp(imp_, *ps):
    for p in ps: imp_ = ("mp", p, imp_)
    return imp_
def taut(S, **m): return ("taut", S, m)
P_, Q_, R_, M_ = L("P"), L("Q"), L("R"), L("M")
CHAIN = imp(imp(P_, Q_), imp(Q_, R_), imp(P_, R_)); WEAK = imp(P_, Q_, P_)
def chain(p, q, P, Q, R): return mp(taut(CHAIN, P=P, Q=Q, R=R), p, q)
def weak(p, P, Q): return mp(taut(WEAK, P=P, Q=Q), p)

# ---- E0: the five-line proof of n18 (L11)
Cx = eq(x, Z); Al = al("x", Cx); Suc = al("a", eq(s(a), Z)); one = eq(s(Z), Z)
E0 = mp(taut(imp(imp(P_, Q_), imp(Q_, R_), neg(R_), M_, M_), P=Al, Q=Suc, R=one, M=T0),
        ("ra", ("qa", "x", Cx, s(a)), "a"), ("qa", "a", eq(s(a), Z), Z), ("ax", neg(one)), N0)
# ---- E1: (x)Cx -> (x)Cx by way of C(a'), C(x) : x' not 0
Dx = neg(eq(s(x), Z)); D = al("x", Dx); Da = lambda t: neg(eq(s(t), Z))
E1 = mp(weak(N0, T0, imp(D, al("x", Dx))),
        ("ra", chain(("qa", "x", Dx, s(x)), weak(("ax", Da(x)), Da(x), Da(s(x))), D, Da(s(x)), Da(x)), "x"))
# ---- E2: A = (x)(Ew) w=x' used twice, the second time for the thing y that the first use gives
g = ex("w", eq(V("w"), s(x))); A = al("x", g); at = lambda t: sub(g, "x", t)
pA = mp(("ra", weak(mp(("qe", "w", eq(V("w"), s(x)), s(x)), ("ax", eq(s(x), s(x)))), g, T0), "x"), N0)     # A
second = chain(("qa", "x", g, y), weak(N0, T0, at(y)), A, at(y), T0)                                      # A -> N by A at y
opened = ("re", weak(second, imp(A, T0), eq(y, s(Z))), "y", "w")                                          # (Ew)w=0' -> (A -> N)
E2 = mp(taut(imp(P_, imp(P_, Q_), imp(Q_, P_, M_), M_), P=A, Q=at(Z), M=T0), pA, ("qa", "x", g, Z), opened)
# ---- E3: no quantifier inside another, D = (x) x' not 0, B = (x) x'' not 0, C = (0=0):  D & -C -> B,  B & C -> D
Bx = neg(eq(s(s(x)), Z)); B = al("x", Bx); Ba = lambda t: neg(eq(s(s(t)), Z)); K_ = L("K")
ONLY = imp(imp(P_, Q_), neg(imp(P_, K_)), Q_)                                        # (P->Q) -> (P & -K -> Q)
DB = ("ra", mp(taut(ONLY, P=D, Q=Ba(a), K=T0), ("qa", "x", Dx, s(a))), "a", "x")
BD = ("ra", mp(taut(ONLY, P=B, Q=Da(y), K=neg(T0)),
               chain(("qa", "x", Bx, s(y)), weak(("ax", Da(y)), Da(y), Ba(s(y))), B, Ba(s(y)), Da(y))), "y", "x")
T3 = imp(imp(neg(imp(P_, K_)), Q_), imp(neg(imp(Q_, neg(K_))), P_), imp(neg(P_), neg(K_), M_), imp(neg(Q_), K_, M_), imp(Q_, P_, M_), M_)
def two(X, Y): return weak(weak(N1, T1, Y), imp(Y, T1), X)                           # X -> (Y -> N), N = (0'=0'), not C
E3 = mp(taut(T3, P=D, Q=B, K=T0, M=T1), DB, BD, two(neg(D), neg(T0)), two(neg(B), T0), two(B, D))
# ---- E4: equality axiom with a quantified formula;  E5: detachments with an end formula that is not 0=0
H = ex("w", eq(d(V("w")), x))
E4 = mp(taut(imp(P_, imp(P_, Q_), imp(Q_, M_), M_), P=eq(d(s(Z)), Z), Q=imp(sub(H, "x", d(s(Z))), sub(H, "x", Z)), M=T0), ("ax", eq(d(s(Z)), Z)),
        ("eq", "x", H, d(s(Z)), Z), weak(N0, T0, imp(sub(H, "x", d(s(Z))), sub(H, "x", Z))))
W = neg(eq(s(d(s(Z))), Z)); Wx = neg(eq(s(d(x)), Z))
E5 = mp(("qa", "x", Wx, s(Z)), mp(("ra", weak(("ax", Wx), Wx, T0), "x"), N0))
ALL = {"E0": E0, "E1": E1, "E2": E2, "E3": E3, "E4": E4, "E5": E5}


def finest(S):
    """no letter can be split into two (hence no finer splitting at all) with an identity left"""
    occ = []
    def mark(F):
        if F[0] == "letter": occ.append(F[1]); return ("letter", len(occ) - 1)
        return (F[0],) + tuple(mark(z) for z in F[1:])
    M = mark(S)
    for n in set(occ):
        w = [i for i, o in enumerate(occ) if o == n]
        for bits in itertools.product((0, 1), repeat=len(w) - 1):
            if any(bits):
                b = dict(zip(w, (0,) + bits))
                if entails([], fill(M, {i: ("letter", (o, b.get(i, 0))) for i, o in enumerate(occ)})): return False
    return True


@claim("K01", "E0..E5 are proofs: every step checked by the rules; end formulas numerical")
def _(): return [strip(Proof(t).end) for t in ALL.values()] == [T0] * 3 + [T1, T0, W]

@claim("K02", "E0 (the page's gap): end-piece list {0} for all quantifiers gives a wrong starting formula; own lists end, all right")
def _():
    p = Proof(E0); one_list = {p.find(i): {0} for i in range(1, 5000)}
    ls, end, _s = p.lists(50); return bool(p.wrong(one_list)) and end and not p.wrong(ls) and not p.cyclic()

@claim("K03", "E1, one list for each quantified formula: does not end (each round one new numeral, 40 rounds); 1 rule, 1 quantifier axiom")
def _():
    p = Proof(E1).by_formula(); ls, end, n = p.lists(40)
    q = [t for _, _, t in p.starts if t]; return not end and n == list(range(1, 41)) and len(p.rules) == len(q) == 1 and p.cyclic()

@claim("K04", "E1, one list for each quantifier followed through the inferences: ends, all starting formulas right")
def _():
    p = Proof(E1); ls, end, _s = p.lists(40); return end and not p.wrong(ls)

@claim("K05", "E2, one list for each quantifier followed through the inferences: does not end; 2 rules")
def _():
    p = Proof(E2); ls, end, n = p.lists(40); return not end and all(b > c for c, b in zip(n[1:], n[2:])) and len(p.rules) == 2 and p.cyclic()

@claim("K06", "E2: X, Y = lists of (x), (Ew): for ALL X, Y inside {0..5} (Y not empty) some starting formula is wrong")
def _():
    p = Proof(E2); o = p.find; cl = {o(i) for F, _, _ in p.starts for i in marks(F)} | {o(i) for _, i in p.rules}
    xs, ws = set(), set()
    for F, _, _ in p.starts:
        for b, i in marks2(F): (xs if b == "x" else ws).add(o(i))
    S = [set(c) for r in range(1, 7) for c in itertools.combinations(range(6), r)]
    main_x = {o(i) for a_, i in p.rules if a_ == "x"}; main_w = {o(i) for a_, i in p.rules if a_ == "y"}
    if not (len(main_x) == len(main_w) == 1): return False
    fx, fw = min(main_x), min(main_w)
    return all(p.wrong({**{c: {0} for c in cl}, **{c: Y for c in ws}, fx: X, fw: Y}) for X in S for Y in S)

@claim("K07", "E3, no quantifier inside another: does not end either; 2 rules, 2 quantifier axioms")
def _():
    p = Proof(E3); ls, end, n = p.lists(40); q = [t for _, _, t in p.starts if t]
    return not end and all(b > c for c, b in zip(n[1:], n[2:])) and len(p.rules) == 2 and len(q) == 2 and p.cyclic()

@claim("K08", "the identities used in E1, E2, E3 identify no more than they must: every finer splitting of letters is no identity")
def _(): return all(map(finest, [CHAIN, WEAK, imp(P_, imp(P_, Q_), imp(Q_, P_, M_), M_), ONLY, T3]))

@claim("K09", "(cited no longer) only if G is RISING in A: all such G, all side conditions H, one side letter: the A in G can be split off")
def _():
    B2 = (0, 1); fs = list(itertools.product(B2, repeat=4)); ap = lambda f, u, w: f[2 * u + w]
    for G_ in fs:
        if any(ap(G_, 0, w) > ap(G_, 1, w) for w in B2): continue
        for H_ in fs:
            for N_ in itertools.product(B2, repeat=2):
                same = all(N_[w] or not ((not ap(G_, u, w) or u) and ap(H_, u, w)) for u in B2 for w in B2)
                split = all(N_[w] or not ((not ap(G_, u1, w) or u) and ap(H_, u, w)) for u in B2 for u1 in B2 for w in B2)
                if same and not split: return False
    return True

RES = {}
@claim("K10", "elimination by constants on E0..E5: ends; the number of constants of highest rank falls by exactly 1 each round")
def _():
    for n, t in ALL.items():
        F, D_ = ground(t, {}); D2, r = eliminate(D_, F); RES[n] = (F, D_, D2, r)
    return all(e[0] == "nu" for v in RES.values() for e in v[2])

@claim("K11", "the end formula follows by propositional logic from the set before, during and after the elimination, E0..E5")
def _():
    for F, D_, _d, _r in RES.values():
        if not entails([form(e) for e in D_], F): return False
        eliminate(D_, F, watch=True)
    return True

@claim("K12", "what is left are right numerical formulas, and M1->(M2->..->N) is an identity: a figure as the page wants it, E0..E5")
def _(): return all(all(map(right, M)) and entails([], imp(*M, F)) for F, _, D2, _r in RES.values() for M in [numerical(D2)])


@claim("K13", "E2 with a list Y_x of (Ew) for each value x: X={0,1}, Y_0={1}, Y_1={2}, y over Y_0: closed and all right")
def _():
    X, Y = {0, 1}, {0: {1}, 1: {2}}; A_ = all(any(w == u + 1 for w in Y[u]) for u in X)
    return X == {0} | Y[0] and all(Y[u] == {u + 1} for u in X) and A_ and all(z in X and any(w == z + 1 for w in Y[z]) for z in Y[0])


def marks(F): return [i for _, i in marks2(F)]
def marks2(F):
    if F[0] in ("all", "ex"): return [(F[1], F[3])] + marks2(F[2])
    return [m for z in F[1:] if isinstance(z, tuple) for m in marks2(z)]


# ==================== checks for the mended steps (answer_v2.md)
@claim("K14", "equality axiom t=u -> (At -> Au), At and Au one quantifier: right for 400 random quantified A, t, u and any lists; with two different lists it can be wrong")
def _():
    r = random.Random(1); n = 0
    def term(vs, k=2): return r.choice([s, d])(term(vs, k - 1)) if k and r.random() < .5 else r.choice([Z] + [V(v) for v in vs])
    def fm(vs, k):
        if k and r.random() < .7:
            w = "w%d" % k; return r.choice([al, ex])(w, fm(vs + [w], k - 1))
        c = r.random(); return neg(fm(vs, k)) if c < .2 else imp(fm(vs, k), fm(vs, k)) if c < .4 else eq(term(vs), term(vs))
    while n < 400:
        K = fm(["x"], 2)
        if not (marks(K) and "x" in fv(K)): continue
        n += 1; t, u = term(["b"], 3), term(["b"], 3); p = Proof(("eq", "x", K, t, u)); F = p.end
        A1, A2 = F[2][1], F[2][2]
        if marks(A1) != marks(A2): return False
        for _i in range(4):
            ls = {i: set(r.sample(range(5), r.randint(1, 3))) for i in marks(F)}
            if not all(p.true(F, {"b": z}, ls) for z in range(4)): return False
    H1, H2 = ex("w", eq(V("w"), Z)), ex("w", eq(V("w"), Z)); p = Proof(N0)
    return not p.true(imp(T0, H1, H2), {}, {H1[3]: {0}, H2[3]: {1}})

AND = lambda p, q: neg(imp(p, neg(q))); OR = lambda p, q: imp(neg(p), q)
GG = lambda A2, A3, F_, E_: AND(imp(F_, A2), OR(AND(F_, E_), neg(A3)))
PL = [L("A%d" % i) for i in range(1, 6)]; F_, E_, T_ = L("F"), L("E"), L("T")
UP = lambda a1, a2, a3: imp(imp(a1, T_), imp(E_, T_, R_), imp(neg(F_), R_), GG(a2, a3, F_, E_), R_)
LOW = lambda a2, a3, a4, a5: imp(imp(GG(a2, a3, F_, E_), a4), imp(F_, M_), imp(a5, M_), M_)
A6 = al("a", Da(a))
top6 = mp(taut(UP(P_, P_, P_), P=A6, T=Da(s(a)), R=Da(a), F=T0, E=T1), ("qa", "a", Da(a), s(a)),
          weak(weak(("ax", Da(a)), Da(a), Da(s(a))), imp(Da(s(a)), Da(a)), T1), weak(("ax", Da(a)), Da(a), neg(T0)))
E6 = mp(taut(LOW(P_, P_, P_, P_), P=A6, F=T0, E=T1, M=T2), ("ra", top6, "a"), weak(N2, T2, T0), weak(N2, T2, A6))

@claim("K15", "E6 is a proof of 0''=0'' by the rules, 1 rule, 1 quantifier axiom, no quantifier inside another; lists for each quantifier: circle, one new numeral a round (40 rounds)")
def _():
    p = Proof(E6); ls, end, n = p.lists(40); q = [t for _, _, t in p.starts if t]
    flat = all(not marks2(G) for F, _, _ in p.starts for G in bodies(F))
    return strip(p.end) == T2 and len(p.rules) == len(q) == 1 and flat and p.cyclic() and not end and n == list(range(1, 41))

def parts(k):
    if k == 0: yield (); return
    for q in parts(k - 1):
        for c in range(max(q, default=-1) + 2): yield q + (c,)
def good6(F, E, M):
    """the ways to tell the five places of A apart that keep (3) and (7), as filled in, identities"""
    f = lambda S: fill(S, {**{"A%d" % i: L("A%d" % i) for i in range(1, 6)}, "F": F, "E": E, "M": M, "T": Da(s(a)), "R": Da(a)})
    return [q for q in parts(5) for m in [[PL[i] for i in q]] if entails([], f(UP(m[0], m[1], m[2]))) and entails([], f(LOW(m[1], m[2], m[3], m[4])))]

@claim("K16", "E6 as filled in (F, E, N = 0=0, 0'=0', 0''=0''): of all 52 ways to tell the five places of A apart only the one that tells none apart keeps (3) and (7) identities")
def _(): return len(list(parts(5))) == 52 and good6(T0, T1, T2) == [(0,) * 5]

@claim("K17", "E6: every starting formula is right for every list inside {0..5} (so E6 does not replace E2 as the proof that no lists can help)")
def _():
    p = Proof(E6); cl = {p.find(i) for F, _, _ in p.starts for i in marks(F)} | {p.find(i) for _, i in p.rules}
    return all(not p.wrong({c: set(X) for c in cl}) for k in range(1, 7) for X in itertools.combinations(range(6), k))

# ---- substitutions moved up:  node ("put", p, letters {name: (z, F)}, variables {v: t});  letter with a place ("pl", ("letter", name), t)
PLA = lambda n, t: ("pl", ("letter", n), t)
def sig(F, S, W):
    """formulas for letters and terms for free variables, at the same time"""
    k = F[0]
    if k == "pl":
        z, G = S.get(F[1][1], (None, None)); t = sig(F[2], S, W); return ("pl", F[1], t) if z is None else sub(G, z, t)
    if k == "v": return W.get(F[1], F)
    if k in ("0", "letter"): return F
    if k in ("all", "ex"):
        W2 = {v: t for v, t in W.items() if v != F[1]}; assert all(F[1] not in fv(t) for t in W2.values()) and all(F[1] not in fv(G) - {z} for z, G in S.values()), "capture"
        return (k, F[1], sig(F[2], S, W2), F[3])
    return (k,) + tuple(sig(y, S, W) for y in F[1:])
_e = itertools.count(1)
def up(p, S, W, ren=True):
    """tree p without put-nodes, with S, W put in at its starting formulas; eigenvariables get new names"""
    k = p[0]; g = lambda F: sig(F, S, W)
    if k == "taut": return ("taut", p[1], {n: g(F) for n, F in p[2].items()})
    if k == "ax": return ("ax", g(p[1]))
    if k in ("qa", "qe"): return (k, p[1], sig(p[2], S, {v: t for v, t in W.items() if v != p[1]}), g(p[3]))
    if k == "eq": return ("eq", p[1], sig(p[2], S, {v: t for v, t in W.items() if v != p[1]}), g(p[3]), g(p[4]))
    if k == "mp": return ("mp", up(p[1], S, W, ren), up(p[2], S, W, ren))
    e = "e%d" % next(_e) if ren else p[2]; return (k, up(p[1], S, {**W, p[2]: V(e)}, ren), e, p[3] if len(p) > 3 else p[2])
def clear(p, ren=True):
    if p[0] == "put": return up(clear(p[1], ren), p[2], p[3], ren)
    if p[0] == "mp": return ("mp", clear(p[1], ren), clear(p[2], ren))
    if p[0] in ("ra", "re"): return (p[0], clear(p[1], ren)) + p[2:]
    return p

@claim("K18", "formulas for letters: put-steps moved up to the starting formulas (eigenvariables renamed) leave a proof with the same end formula, and Lemma 1 holds for it; without renaming the variable condition breaks")
def _():
    b = V("b"); Ax = PLA("A", x); p1 = ("ra", ("qa", "x", Ax, a), "a", "x")                       # (x)Ax -> (x)Ax, eigenvariable a
    p2 = ("re", ("qe", "x", PLA("A", s(x)), b), "b", "x")                                         # (Ex)Ax' -> (Ex)Ax'
    G = {"A": ("z", ex("w", imp(eq(V("w"), V("z")), eq(V("z"), a))))}; G2 = {"A": ("z", imp(eq(V("z"), b), PLA("C", a)))}
    for q in (p1, p2):
        e0 = Proof(q).end
        for S in (G, G2):
            t = clear(("put", ("put", q, S, {}), {"C": ("z", eq(V("z"), Z))}, {"a": s(Z)})); want = sig(sig(e0, S, {}), {"C": ("z", eq(V("z"), Z))}, {"a": s(Z)})
            if strip(Proof(t).end) != strip(want): return False
            F, D_ = ground(t, {})
            if F != inst(norm(want), {}) or not entails([form(e) for e in D_], F): return False
    try: Proof(clear(("put", p1, G, {}), ren=False)); return False
    except AssertionError as e: return "variable condition" in str(e)

# ---- Lemma 2, each step for itself
def own(D): return {("c", e[1], e[2]) for e in D if e[0] != "nu"}
def rk(c): return 1 + rank(c[2])
def parts_ex(F):
    """the (Ex)B that stand in F, names of constants not looked into"""
    return ({F} if F[0] == "ex" else set()).union(*[parts_ex(z) for z in F[1:] if isinstance(z, tuple)]) if F[0] in ("ex", "not", "imp") else set()
def choose(D):
    o = own(D); n = max(map(rk, o)); T = [c for c in o if rk(c) == n]
    return n, set(T), min((c for c in T if not any(inside(c, b) for b in T)), key=repr)
def split(D, c): return {e[3] for e in D if e[0] == "cr" and e[1:3] == c[1:]}, {e for e in D if e[0] == "nu" or e[1:3] != c[1:]}
END = eq(Z, s(Z))
def rand_sets(want, seed=5):
    """random contradictory sets of S, K and quantifier-free formulas, made small"""
    r = random.Random(seed); got = []
    for _ in range(6000):
        if len(got) == want: break
        D, T, at = set(), [Z, s(Z)], []
        def add(w, B, k):
            c = ("c", w, B); T.append(c); D.add(("sp", w, B)); ts = r.sample(T + [s(c)], min(k, len(T) + 1))
            for t in ts: D.add(("cr", w, B, t))
            at.extend(sub(B, w, t) for t in ts + [c]); return ts + [c]
        lf = lambda t: r.choice([eq(V("y"), t), neg(eq(V("y"), t)), imp(eq(V("y"), Z), eq(t, Z)), imp(eq(t, Z), eq(V("y"), Z))])
        if r.random() < .7:
            I_ = lf(x); X_ = ("ex", "y", I_, 0)
            for t in add("x", r.choice([X_, neg(X_)]), 1): add("y", sub(I_, "x", t), 1)
        else: add("y", lf(r.choice(T)), 2); add("y", lf(r.choice(T)), 2)
        q = [F for F in at if not rank(F)]; li = lambda: r.choice([lambda F: F, neg])(r.choice(q))
        for _j in range(7): D.add(("nu", li() if r.random() < .7 else imp(li(), li())))
        if not entails([form(e) for e in D], END): continue
        for e in sorted(D, key=lambda e: (e[0] != "nu", repr(e))):
            if entails([form(f) for f in D - {e}], END): D = D - {e}
        if own(D): got.append(D)
    return got
SETS = []
def rounds():
    if not SETS:
        for D in rand_sets(200):
            while own(D):
                n, T, c = choose(D); ts, D0 = split(D, c); new = set(D0).union(*[{put(e, c, t) for e in D0} for t in ts]); SETS.append((D, n, T, c, ts, D0, new)); D = new
    return SETS

@claim("K19", "Lemma 2, choice and 1: n = highest rank with a line in D; no line of D0 has (Ex)B; N follows from D0 and all B(ti)->B(c) (200 random sets, all rounds); a K alone, and a K of rank 2 above an S of rank 1, now give the right c")
def _():
    for D, n, T, c, ts, D0, new in rounds():
        E = ("ex", c[1], c[2], 0); B = lambda t: sub(c[2], c[1], t)
        if any(E in parts_ex(form(e)) for e in D0) or max(1 + rank(e[2]) for e in D if e[0] != "nu") != n: return False
        if not entails([form(e) for e in D0] + [imp(B(t), B(c)) for t in ts], END): return False
    B1 = eq(V("y"), Z); X_ = ("ex", "y", B1, 0); lone = {("cr", "y", B1, Z)}; c1 = ("c", "y", B1)
    two_ = {("sp", "y", B1), ("cr", "x", imp(eq(x, x), X_), Z)}
    old = any(X_ in parts_ex(form(e)) for e in split(two_, c1)[1])                       # choosing by constants that stand there: rank 1, and 1. fails
    return not any(inside(c1, form(e)) for e in lone) and choose(lone)[2] == c1 and old and choose(two_)[0] == 2 and any(1 + rank(c[2]) == 2 for D, n, T, c, *_r in rounds())

@claim("K20", "Lemma 2, 3: N follows from D0 and B(c), and from D0[ti] and B(ti), also when ti contains c (the same rounds); D0 = 'B(t) or N', which satisfied 2., now violates 1.")
def _():
    selfs = 0
    for D, n, T, c, ts, D0, new in rounds():
        B = lambda t: sub(c[2], c[1], t); f0 = [form(e) for e in D0]
        if inside(c, c[2]) or not entails(f0 + [B(c)], END): return False
        for t in ts:
            selfs += t == c or inside(c, t)
            if put(B(c), c, t) != B(t) or not entails([form(put(e, c, t)) for e in D0] + [B(t)], END): return False
    Bt, Bc, D_ = L("Bt"), L("Bc"), OR(L("Bt"), L("N")); N_ = L("N")
    return selfs > 0 and entails([D_, neg(Bt)], N_) and not entails([D_, Bt], N_) and not entails([D_, imp(Bt, Bc)], N_)

@claim("K21", "Lemma 2, 5: no rank rises; the constants of rank n that have a line are the old ones without c (the same rounds); c itself may still stand there, without a line")
def _():
    left = 0
    for D, n, T, c, ts, D0, new in rounds():
        if {b for b in own(new) if rk(b) >= n} != T - {c}: return False
        left += any(inside(c, form(e)) for e in new)
        if not entails([form(e) for e in new], END): return False
    return left > 0

def bodies(F):
    if F[0] in ("all", "ex"): return [F[2]] + bodies(F[2])
    return [m for z in F[1:] if isinstance(z, tuple) for m in bodies(z)]


# ==================== checks for the second mending (referee's marks)
@claim("K22", "equality axiom: At and Au carry the same quantifiers mark for mark, as the definition says, and so do the side formulas of a rule; lists {0} for At and {1} for Au (formula wrong) need two quantifiers there and are excluded; with one list, any inside {0..3}, it is right")
def _():
    K = ex("w", eq(V("w"), x)); F = Proof(("eq", "x", K, d(s(Z)), Z)).end; m1, m2 = marks(F[2][1]), marks(F[2][2])
    q = Proof(E4); pr = [G for G, _, _ in q.starts if G[0] == "imp"]; b = V("b")
    r_ = Proof(("ra", weak(("ax", eq(b, b)), eq(b, b), K), "b")); side = [G for G, _, _ in r_.starts if G[0] == "imp"][0][2][1]
    F2 = imp(F[1], F[2][1], ex("w", F[2][2][2])); m3 = marks(F2[2][2])
    S = [set(c) for n in range(1, 5) for c in itertools.combinations(range(4), n)]; p = Proof(N0)
    return m1 == m2 and m1 and [r_.find(i) for i in marks(side)] == [r_.find(i) for i in marks(r_.end[1])] and \
        not p.true(F2, {}, {m1[0]: {0}, m3[0]: {1}}) and all(p.true(F, {}, {m1[0]: X}) for X in S)

def forced(F):
    """filled-in identity F: may two places that carry the same quantifier be told apart (all else left as equal as can be)?  True: never"""
    occ = []
    def mark(G):
        if G[0] in ("all", "ex"): occ.append((strip(G), G[3])); return ("letter", len(occ) - 1)
        return (G[0],) + tuple(mark(z) for z in G[1:]) if G[0] in ("not", "imp") else strip(G)
    M = mark(F)
    def full(G, m):
        if G[0] == "letter": return m[G[1]]
        return (G[0],) + tuple(full(z, m) for z in G[1:]) if G[0] in ("not", "imp") else G
    for f in {o for o, _ in occ}:
        w = [i for i, o in enumerate(occ) if o[0] == f]
        for bits in itertools.product((0, 1), repeat=len(w)):
            b = dict(zip(w, bits))
            if any(occ[i] == occ[j] and b[i] != b[j] for i in w for j in w) and entails([], full(M, {i: ("letter", (repr(o[0]), b.get(i, 0))) for i, o in enumerate(occ)})): return False
    return True

@claim("K23", "every identity in the figures E1, E2, E3, with the formulas filled in: no two places that the figure treats as one quantifier can be told apart")
def _(): return all(forced(F) for t in (E1, E2, E3) for F, _, q in Proof(t).starts if not q)

@claim("K24", "E3: with end formula 0=0 = C the referee's splitting keeps the main identity, with N other than C none does; the six assignments of the text make it wrong, whatever the letters left free are")
def _():
    main = lambda M: fill(T3, {"P": D, "Q": B, "K": T0, "M": M})
    # places in the order of (6): D1 B1 | B2 D2 | D3 | B3 | B4 D4
    def ok(v, C_):                                                   # premises of (6) all right while N is wrong
        return (not (v["D1"] and not C_) or v["B1"]) and (not (v["B2"] and C_) or v["D2"]) and (v["D3"] or C_) and (v["B3"] or not C_) and not (v["B4"] and v["D4"])
    Bs, Ds = ["B1", "B2", "B3", "B4"], ["D1", "D2", "D3", "D4"]; on = lambda ks: dict.fromkeys(ks, True); off = lambda ks: dict.fromkeys(ks, False)
    tab = [(("D1", "D3"), {**on(["D3"]), **off(["D1"] + Bs)}, False), (("D3", "D4"), {**on(["D3"] + Bs), **off(["D4"])}, False), (("D2", "D4"), {**on(["D2"] + Bs), **off(["D4"])}, True),
           (("B1", "B4"), {**on(["B1"] + Ds), **off(["B4"])}, False), (("B3", "B4"), {**on(["B3"] + Ds), **off(["B4"])}, True), (("B2", "B3"), {**on(["B3"]), **off(["B2"] + Ds)}, True)]
    for (p1, p2), v, C_ in tab:
        free = [k for k in Ds + Bs if k not in v]
        if v[p1] == v[p2] or not all(ok({**v, **dict(zip(free, b))}, C_) for b in itertools.product((False, True), repeat=len(free))): return False
    return not forced(main(T0)) and forced(main(T1)) and T0 != T1

@claim("K25", "E6: with F, E, N all 0=0 the referee's splitting A1=A2 apart from A3=A4=A5 keeps (3) and (7); with E other than F it does not: (3) becomes wrong")
def _():
    q = (0, 0, 1, 1, 1); return q in good6(T0, T0, T0) and q not in good6(T0, T1, T2) and q not in good6(T0, T1, T1) and q in good6(T0, T0, T2)


if __name__ == "__main__":
    for n, w, f in C:
        try: r = "PASS" if f() else "FAIL"
        except Exception as e: r = "FAIL " + repr(e)[:120]
        print(n, r, w)
    if "-v" in sys.argv:
        for n, (F, D_, D2, r) in RES.items(): print(n, "set", len(D_), "rounds", r, "left", len(numerical(D2)))
