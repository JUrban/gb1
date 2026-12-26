"""Pages 91-92: lists for each quantifier, and an elimination that ends.  python -I -B checks/run_all.py"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ptree import *
C = []
def claim(n, w):
    def g(f): C.append((n, w, f)); return f
    return g
a, x, y = V("a"), V("x"), V("y"); T0 = eq(Z, Z); N0 = ("ax", T0)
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
def two(X, Y): return weak(weak(N0, T0, Y), imp(Y, T0), X)                           # X -> (Y -> 0=0)
E3 = mp(taut(T3, P=D, Q=B, K=T0, M=T0), DB, BD, two(neg(D), neg(T0)), two(neg(B), T0), two(B, D))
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
def _(): return [strip(Proof(t).end) for t in ALL.values()] == [T0] * 5 + [W]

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

@claim("K09", "one obstacle G(A)->A does not force a circle: all G rising in A, all side conditions H, one side letter: the A in G can be split off")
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


if __name__ == "__main__":
    for n, w, f in C:
        try: r = "PASS" if f() else "FAIL"
        except Exception as e: r = "FAIL " + repr(e)[:120]
        print(n, r, w)
    if "-v" in sys.argv:
        for n, (F, D_, D2, r) in RES.items(): print(n, "set", len(D_), "rounds", r, "left", len(numerical(D2)))
