"""Referee's own checks.  python -I -B checks/run_all.py   (J01-J08 own code; J09 alone feeds my proof into the first reader's ptree.py)"""
import itertools, os, random, sys
C = []
def claim(n, w):
    def g(f): C.append((n, w, f)); return f
    return g
# formulas: ("P",name,term) ("not",F) ("imp",F,G) ("ex",x,F); terms: numeral int, ("s",t), ("v",x), ("c",x,B) = constant named by (Ex)B
imp = lambda a, b: ("imp", a, b); neg = lambda a: ("not", a)
def tsub(t, a, b):
    """b for a (variable or constant) in a term, also inside names"""
    if t == a: return b
    if isinstance(t, int) or t[0] == "v": return t
    if t[0] == "s": return ("s", tsub(t[1], a, b))
    return ("c", t[1], fsub(t[2], a, b)) if a != ("v", t[1]) else t
def fsub(F, a, b):
    if F[0] == "P": return ("P", F[1], tsub(F[2], a, b))
    if F[0] == "ex": return F if a == ("v", F[1]) else ("ex", F[1], fsub(F[2], a, b))
    return (F[0],) + tuple(fsub(G, a, b) for G in F[1:])
def nt(t):
    """s(numeral) = numeral"""
    if isinstance(t, int) or t[0] == "v": return t
    if t[0] == "s": u = nt(t[1]); return u + 1 if isinstance(u, int) else ("s", u)
    return ("c", t[1], nf(t[2]))
def nf(F):
    if F[0] == "P": return ("P", F[1], nt(F[2]))
    if F[0] == "ex": return ("ex", F[1], nf(F[2]))
    return (F[0],) + tuple(map(nf, F[1:]))
def depth(F): return 0 if F[0] == "P" else 1 + depth(F[2]) if F[0] == "ex" else max(map(depth, F[1:]))
def cnf(F, sg, out):
    """clauses of F (sg=1) or of not F (sg=0)"""
    if F[0] == "not": return cnf(F[1], 1 - sg, out)
    if F[0] == "imp":
        a, b = [], []
        if sg: cnf(F[1], 0, a); cnf(F[2], 1, b); out += [x | y for x in a for y in b]; return out
        cnf(F[1], 1, out); return cnf(F[2], 0, out)
    out.append(frozenset({(F, sg)})); return out
def sat(cl):
    cl = [c for c in set(cl) if not any((a, 1 - s) in c for a, s in c)]
    while True:
        if any(not c for c in cl): return False
        if not cl: return True
        u = next((c for c in cl if len(c) == 1), None)
        if u is None: break
        (a, s), = u; cl = [c - {(a, 1 - s)} for c in cl if (a, s) not in c]
    a, s = next(iter(cl[0]))
    return any(sat([c - {(a, 1 - v)} for c in cl if (a, v) not in c]) for v in (s, 1 - s))
def follows(Fs, N):
    cl = []
    for F in Fs: cnf(F, 1, cl)
    return not sat(cnf(N, 0, cl))
# sets D: ("S",x,B) (Ex)B->B(c);  ("K",x,B,t) B(t)->(Ex)B;  ("N",F)
def form(e):
    if e[0] == "N": return e[1]
    E = ("ex", e[1], e[2]); t = ("c", e[1], e[2]) if e[0] == "S" else e[3]
    B = nf(fsub(e[2], ("v", e[1]), t)); return imp(E, B) if e[0] == "S" else imp(B, E)
def eput(e, c, t):
    if e[0] == "N": return ("N", nf(fsub(e[1], c, t)))
    r = (e[0], e[1], nf(fsub(e[2], c, t))); return r if e[0] == "S" else r + (nt(tsub(e[3], c, t)),)
def occurs(c, t):
    if t == c: return True
    if isinstance(t, int) or t[0] == "v": return False
    return occurs(c, t[1]) if t[0] == "s" else occf(c, t[2])
def occf(c, F): return occurs(c, F[2]) if F[0] == "P" else occf(c, F[2]) if F[0] == "ex" else any(occf(c, G) for G in F[1:])
def own(D): return {("c", e[1], e[2]) for e in D if e[0] != "N"}
def step(D):
    o = own(D); rk = lambda c: 1 + depth(c[2]); n = max(map(rk, o)); top = [c for c in o if rk(c) == n]
    c = min([c for c in top if not any(b != c and occf(c, b[2]) for b in top)], key=repr)
    D0 = {e for e in D if e[0] == "N" or e[1:3] != c[1:]}; new = set(D0)
    for t in {e[3] for e in D if e[0] == "K" and e[1:3] == c[1:]}: new |= {eput(e, c, t) for e in D0}
    if {b for b in own(new) if rk(b) >= n} != set(top) - {c}: raise AssertionError("measure")
    return new
def rand_case(r):
    """a set D with constants of rank 1 and 2, names inside names, and numerical N"""
    x, y = ("v", "x"), ("v", "y"); P = lambda p, t: ("P", p, t); mk = lambda B, v: ("c", v, B)
    at = lambda t: r.choice([lambda: P(r.choice("PQ"), t), lambda: neg(P(r.choice("PQ"), t))])()
    B1 = r.choice([at(y), imp(at(y), at(("s", y)))]); c1 = mk(B1, "y")
    R2 = ("ex", "y", imp(P("P", x), P("Q", y))); B2 = r.choice([R2, neg(R2), imp(at(x), R2)]); c2 = mk(B2, "x")
    B3 = nf(fsub(imp(P("P", ("v", "z")), at(x)), ("v", "z"), r.choice([c1, c2]))); c3 = mk(B3, "x")
    names = [("y", B1), ("x", B2), ("x", B3)]
    for t in (0, c2, c1): names.append(("y", nf(fsub(R2[2], x, t))))
    T = [0, 1, c1, c2, c3, ("s", c1), ("s", c2), ("s", c3)] + [mk(B, v) for v, B in names[3:]]
    D = set()
    for v, B in r.sample(names, r.randint(2, 5)):
        D.add(("S", v, B))
        for t in r.sample(T, r.randint(1, 3)): D.add(("K", v, B, t))
    for _ in range(r.randint(5, 10)):
        F = at(r.choice(T)); F = r.choice([F, imp(at(r.choice(T)), F)]); D.add(("N", nf(F)))
    return D
@claim("J01", "Lemma 2 on random sets (ranks 1 and 2, names in names, depth as rank): each step keeps every numerical consequence, measure falls by 1 (run to the end except a few sets cut off above 400 lines, counted in the line above)")
def _():
    r = random.Random(7); used = nontriv = two = cut = 0
    Ns = [("P", p, t) for p in "PQ" for t in (0, 1, 2)]; Ns += [neg(F) for F in Ns]; Ns += [imp(neg(a), b) for a in Ns[:4] for b in Ns[:4] if a != b]
    for _i in range(6000):
        D = rand_case(r); Fs = [form(e) for e in D]; cl = []
        for F in Fs: cnf(F, 1, cl)
        if not sat(cl): Ng = [("P", "Z", 0)]                                # contradictory sets: any N
        else: Ng = [N for N in Ns if follows(Fs, N)]
        used += bool(Ng); Ng = [N for N in Ng if not follows([e[1] for e in D if e[0] == "N"], N)]
        if not Ng: continue                                                # only consequences that need the quantifier lines
        nontriv += 1; k = 0; two += max(1 + depth(c[2]) for c in own(D)) > 1
        while own(D):
            D = step(D); k += 1
            if len(D) > 400: cut += 1; break
            if not all(follows([form(e) for e in D], N) for N in Ng): return False
    print("     sets used", used, "really using quantifier lines", nontriv, "with rank 2", two, "cut off by size", cut); return nontriv > 50
@claim("J02", "Lemma 1 for the rule: A->B(c) and (S) give A->(a)Ba, B(c)->A and (S) give (Ex)B->A; both fail without (S)")
def _():
    x = ("v", "x"); A = ("P", "A", 0); ok = True
    for B, F, G in ((neg(("P", "B", x)), imp(A, ("P", "B", ("c", "x", neg(("P", "B", x))))), lambda E: imp(A, neg(E))),
                    (("P", "B", x), imp(("P", "B", ("c", "x", ("P", "B", x))), A), lambda E: imp(E, A))):
        N = G(("ex", "x", B)); ok &= follows([F, form(("S", "x", B))], N) and not follows([F], N)
    return ok
@claim("J03", "equality with A quantified: both directions of t=u -> (A(t)->A(u)) for A = (Ew)R from the S, K and quantifier-free lines alone")
def _():
    # R(t,w) as letter named by t; t=u is a letter e
    e = ("P", "e", 0); w = ("v", "w"); ok = True
    for t, u in (("Rt", "Ru"), ("Ru", "Rt")):
        Bt, Bu = ("P", t, w), ("P", u, w); c = ("c", "w", Bt)
        L = [form(("S", "w", Bt)), form(("K", "w", Bu, c)), imp(e, imp(("P", t, c), ("P", u, c)))]
        ok &= follows(L, imp(e, imp(("ex", "w", Bt), ("ex", "w", Bu)))) and not follows(L[1:], imp(e, imp(("ex", "w", Bt), ("ex", "w", Bu))))
    return ok
subsets = lambda n: [set(c) for k in range(1, n + 1) for c in itertools.combinations(range(n), k)]
@claim("J04", "E2, own evaluation: for all X, Y inside {0..6}, not empty, one of the three axiom lines is wrong")
def _():
    for X in subsets(7):
        for Y in subsets(7):
            A = all(x + 1 in Y for x in X)
            if A and (not A or 1 in Y) and all(not A or y + 1 in Y for y in Y): return False
    return True
@claim("J05", "E3: with X = {0} for both quantifiers every starting formula is already right: E3 is endless growth, not a wrong starting formula")
def _(): D = lambda t: t + 1 != 0; return all((not D(0)) or D(t) for t in range(9))
# splitting of A in one obstacle  G(A,A) -> A ; G given by its rising (p) and its falling (n) places
G_ = lambda p, n, s2, s3: (s2 or p) and (not n or s3)
UP = lambda ax, p, n: all(not (((not ax) or X) and (not s3 or not X or Y) and (not s2 or Y) and G_(p_, n_, s2, s3)) or Y
                          for ax, p_, n_ in [(ax, p, n)] for X in (0, 1) for Y in (0, 1) for s2 in (0, 1) for s3 in (0, 1))
LO = lambda p, n, c, u: all(not (s2 and (not G_(p, n, s2, s3) or c) and (not u or M)) or M for s2 in (0, 1) for s3 in (0, 1) for M in (0, 1))
def partitions(n):
    def go(i, a):
        if i == n: yield tuple(a); return
        for b in range(max(a, default=-1) + 2): yield from go(i + 1, a + [b])
    return go(0, [])
@claim("J06", "COUNTEREXAMPLE to section 2: E7 has ONE obstacle G->(x)Dx, (x)Dx in G outside quantifiers; of all 52 ways to split the five places of (x)Dx only the one with no split is a proof")
def _():
    good = [b for b in partitions(5) if all(UP(*(v[b[i]] for i in (0, 1, 2))) and LO(*(v[b[i]] for i in (1, 2, 3, 4))) for v in itertools.product((0, 1), repeat=5))]
    return good == [(0,) * 5]
@claim("J07", "E7: the axiom (x)Dx->D(a') puts a+1 into the list over which a runs: own simulation, one new numeral each of 60 rounds")
def _():
    X, sizes = {0}, []
    for _i in range(60): X = X | {a + 1 for a in X}; sizes.append(len(X))
    return sizes == list(range(2, 62))
@claim("J08", "K09's claim holds if G is rising in A (at each value of the side letters, so for any number of them), and fails for general G as soon as rising is dropped")
def _():
    # at one point of the side letters: g=(G(0),G(1)), h=(H(0),H(1)), N
    same = lambda g, h, N: all(N or not ((not g[u] or u) and h[u]) for u in (0, 1)); spl = lambda g, h, N: all(N or not ((not g[v] or u) and h[u]) for u in (0, 1) for v in (0, 1))
    B2 = list(itertools.product((0, 1), repeat=2)); bad = {g for g in B2 for h in B2 for N in (0, 1) if same(g, h, N) and not spl(g, h, N)}
    return bad == {(1, 0)}
@claim("J09", "E7 as a full proof tree, accepted by the first reader's rule checker: 1 rule, 1 quantifier axiom, end formula 0=0, lists grow for 40 rounds, circle; his elimination ends right")
def _():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "proof", "checks"))
    import ptree as t
    P, X, Y, S, R, M = map(t.L, "PXYSRM"); a, x = t.V("a"), t.V("x"); T0 = t.eq(t.Z, t.Z); D1 = lambda u: t.neg(t.eq(t.s(u), t.Z)); D = t.al("x", D1(x))
    mp = lambda i, *ps: mp(("mp", ps[0], i), *ps[1:]) if ps else i
    G = t.neg(t.imp(t.imp(t.neg(S), P), t.neg(t.imp(P, R)))); W = t.imp(P, Y, P)
    weak = lambda p, F, H: ("mp", p, ("taut", W, {"P": F, "Y": H}))
    u3 = weak(("ax", D1(a)), D1(a), T0); u2 = weak(weak(("ax", D1(a)), D1(a), D1(t.s(a))), t.imp(D1(t.s(a)), D1(a)), T0)
    up = mp(("taut", t.imp(t.imp(P, X), t.imp(R, X, Y), t.imp(S, Y), G, Y), dict(P=D, X=D1(t.s(a)), Y=D1(a), S=T0, R=T0)), ("qa", "x", D1(x), t.s(a)), u2, u3)
    E7 = mp(("taut", t.imp(S, t.imp(G, P), t.imp(P, M), M), dict(S=T0, R=T0, P=D, M=T0)), ("ax", T0), ("ra", up, "a", "x"), weak(("ax", T0), T0, D))
    p = t.Proof(E7); ls, end, n = p.lists(40); F, S0 = t.ground(E7, {}); D2, r = t.eliminate(S0, F, watch=True); Ms = t.numerical(D2)
    return t.strip(p.end) == T0 and not end and n[-1] >= 40 and len(p.rules) == 1 == sum(q is not None for _, _, q in p.starts) and p.cyclic() and all(map(t.right, Ms)) and t.entails(Ms, F)
if __name__ == "__main__":
    for n, w, f in C:
        try: r = "PASS" if f() else "FAIL"
        except Exception as e: r = "FAIL " + repr(e)[:150]
        print(n, r, w)
