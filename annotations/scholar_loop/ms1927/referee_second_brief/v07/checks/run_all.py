"""Referee v07: own checks of proof/answer.md.   python -I -B checks/run_all.py
Everything is written afresh; only J03 (marked) loads the first reader's proof checker, to let it judge my counterexample."""
import os, sys, itertools, random
HERE = os.path.dirname(os.path.abspath(__file__))
CH = []
def check(n, w):
    def g(f): CH.append((n, w, f)); return f
    return g
B2 = (False, True)
I = lambda p, q: (not p) or q

# ---------- one obstacle G -> (a)Ba, G = (F -> A) & ((F & E) v -A), A = (a)Ba ; A stands in G twice, outside other quantifiers
def G(a1, a2, F, E): return I(F, a1) and ((F and E) or not a2)
def upper(ax, a1, a2):   # (A->Bt) -> ((E->(Bt->Ba)) -> ((-F->Ba) -> (G->Ba)))      A->Bt is the axiom, t = a'
    return all(I(I(ax, t) and I(E, I(t, b)) and I(not F, b), I(G(a1, a2, F, E), b)) for t, b, F, E in itertools.product(B2, repeat=4))
def lower(a1, a2, a, n1, n2):   # (G->A) -> ((F->N) -> ((A->N) -> N))
    return all(I(I(G(a1, a2, F, E), a) and I(F, N) and I(n1, N), N) for F, E, N in itertools.product(B2, repeat=3))
def partitions(k):
    if k == 0: yield (); return
    for p in partitions(k - 1):
        for c in range(max(p, default=-1) + 2): yield p + (c,)

@check("J01", "one obstacle, the list formula in G outside all other quantifiers: every admissible splitting still joins the axiom's quantifier with the obstacle's (circle forced)")
def _():
    # places: 0 axiom, 1 and 2 the two places in G, 3 conclusion of the rule, 4 the A of A->N
    good = []
    for p in partitions(5):
        ok = True
        for v in itertools.product(B2, repeat=max(p) + 1):
            x = [v[c] for c in p]
            if not (upper(x[0], x[1], x[2]) and lower(x[1], x[2], x[3], x[4], None)): ok = False; break
        if ok: good.append(p)
    return len(good) > 0 and (0,) * 5 in good and all(p[0] == p[3] for p in good)

@check("J02", "the same example: the list of its one quantifier takes in a' for every a in it; no finite list is closed (all lists inside 0..9)")
def _():
    S = [set(c) for r in range(1, 11) for c in itertools.combinations(range(10), r)]
    return not any({a + 1 for a in X} <= X for X in S)

@check("J03", "the same example as a full proof of 0=0, judged by the first reader's own checker: correct, 1 rule, 1 quantifier axiom, circle, no end in 40 rounds")
def _():
    sys.path.insert(0, os.path.join(HERE, "..", "proof", "checks"))
    import ptree as T
    P, Q, R, U, W, M = [T.L(c) for c in "PQRUWM"]
    An = lambda x, y: T.neg(T.imp(x, T.neg(y)))
    g = lambda A, F, E: An(T.imp(F, A), T.imp(T.neg(An(F, E)), T.neg(A)))
    a, zero = T.V("a"), T.eq(T.Z, T.Z); body = lambda t: T.neg(T.eq(T.s(t), T.Z)); A = T.al("a", body(a))
    mp = lambda i, *ps: mp(("mp", ps[0], i), *ps[1:]) if ps else i
    ta = lambda S, **m: ("taut", S, m)
    N0 = ("ax", zero); weak = lambda p, X, Y: mp(ta(T.imp(P, Q, P), P=X, Q=Y), p)
    up = ta(T.imp(T.imp(P, Q), T.imp(W, Q, R), T.imp(T.neg(U), R), g(P, U, W), R), P=A, Q=body(T.s(a)), R=body(a), U=zero, W=zero)
    ba = ("ax", body(a))
    top = mp(up, ("qa", "a", body(a), T.s(a)), weak(weak(ba, body(a), body(T.s(a))), T.imp(body(T.s(a)), body(a)), zero), weak(ba, body(a), T.neg(zero)))
    low = ta(T.imp(T.imp(g(P, U, W), P), T.imp(U, M), T.imp(P, M), M), P=A, U=zero, W=zero, M=zero)
    pr = T.Proof(mp(low, ("ra", top, "a"), weak(N0, zero, zero), weak(N0, zero, A)))
    ls, end, n = pr.lists(40)
    return T.strip(pr.end) == zero and len(pr.rules) == 1 and sum(1 for x in pr.starts if x[2]) == 1 and pr.cyclic() and not end and n == list(range(1, 41))

@check("J04", "the splitting of K09 holds if all places in G are rising (2 side letters) and fails without that condition: G = not-A")
def _():
    W = list(itertools.product(B2, repeat=2))
    for w in W:                                        # pointwise in the side letters, so all G, H, N at once
        for g0, g1, h0, h1, n in itertools.product(B2, repeat=5):
            if g0 and not g1: continue
            g, h = (g0, g1), (h0, h1)
            same = all(I(I(g[u], u) and h[u], n) for u in (0, 1)); sp = all(I(I(g[v], u) and h[u], n) for u in (0, 1) for v in (0, 1))
            if same and not sp: return False
    nA = lambda v, a, n: I(I(not v, a) and I(a, n), n)
    return all(nA(a, a, n) for a in B2 for n in B2) and not all(nA(v, a, n) for v in B2 for a in B2 for n in B2)

# ---------- E2, E3, E1 from the conditions written in answer.md
@check("J05", "E2: no non-empty X, Y inside {0..6} make its three quantified starting formulas right")
def _():
    S = [set(c) for r in range(1, 8) for c in itertools.combinations(range(7), r)]
    def right(X, Y):
        A = all(x + 1 in Y for x in X)
        return A and I(A, 1 in Y) and all(I(A, y + 1 in Y) for y in Y)
    return not any(right(X, Y) for X in S for Y in S)

@check("J06", "E3: lists of D and B closed under its two axioms (a' for a in B's list, y' for y in D's list): none inside {0..6}")
def _():
    S = [set(c) for r in range(1, 8) for c in itertools.combinations(range(7), r)]
    return not any({a + 1 for a in b} <= dd and {y + 1 for y in dd} <= b for dd in S for b in S)

# ---------- Lemma 2, own implementation.  terms "0" "x" "y" ("s",t) ("c",x,B); formulas ("p",t) ("r",t,u) ("n",F) ("i",F,G) ("e",x,F)
def put(e, a, b):
    if e == a: return b
    return tuple(put(z, a, b) for z in e) if isinstance(e, tuple) else e
def inst(F, x, t):
    """t for free x; the names of constants are closed and stay"""
    if F == x: return t
    if not isinstance(F, tuple) or F[0] == "c" or (F[0] == "e" and F[1] == x): return F
    return (F[0],) + ((F[1], inst(F[2], x, t)) if F[0] == "e" else tuple(inst(z, x, t) for z in F[1:]))
def rk(F): return 1 + rk(F[2]) if F[0] == "e" else max(map(rk, F[1:])) if F[0] in "ni" else 0
def occurs(c, e): return e == c or (isinstance(e, tuple) and any(occurs(c, z) for z in e))
def fml(d):
    if d[0] == "N": return d[1]
    E = ("e", d[1], d[2])
    return ("i", E, inst(d[2], d[1], ("c", d[1], d[2]))) if d[0] == "S" else ("i", inst(d[2], d[1], d[3]), E)
def ev(F, v):
    if F in v: return v[F]
    if F[0] == "n": a = ev(F[1], v); return None if a is None else not a
    if F[0] == "i":
        a, b = ev(F[1], v), ev(F[2], v)
        return True if a is False or b is True else (False if a and b is False else None)
    return None
def anatom(F, v):
    if F in v: return None
    if F[0] == "n": return anatom(F[1], v)
    if F[0] == "i": return anatom(F[1], v) or anatom(F[2], v)
    return F
def sat(fs, v=None):
    v = v or {}; op = []
    for f in fs:
        t = ev(f, v)
        if t is False: return False
        if t is None: op.append(f)
    if not op: return True
    a = anatom(op[0], v)
    return any(sat(op, {**v, a: b}) for b in B2)
def owned(D): return {("c", d[1], d[2]) for d in D if d[0] != "N"}
def pick(D):
    own = owned(D); n = max(1 + rk(c[2]) for c in own); top = [c for c in own if 1 + rk(c[2]) == n]
    return n, top, [c for c in sorted(top, key=repr) if not any(b != c and occurs(c, b) for b in top)][0]
def step(D):
    n, top, c = pick(D); mine = lambda d: d[0] != "N" and d[1:3] == c[1:]
    ts = {d[3] for d in D if d[0] == "K" and mine(d)}; D0 = {d for d in D if not mine(d)}
    new = set(D0).union(*[{put(d, c, t) for d in D0} for t in ts]) if ts else set(D0)
    nt = {b for b in owned(new) if 1 + rk(b[2]) >= n}
    return new, nt == set(top) - {c}

s = lambda t: ("s", t); p = lambda t: ("p", t); r = lambda t, u: ("r", t, u)
def pool(rg):
    """S, K for one or two bodies (two times in three with a quantifier inside: then S, K of the inner one for every term used), and literals"""
    b1 = lambda t: rg.choice([r("y", t), ("n", r("y", t)), ("i", p("y"), p(t)), ("i", p(t), p("y"))])
    out = set(); terms = ["0", s("0")]; ats = []
    def add(x, B, k):
        c = ("c", x, B); terms.append(c); out.add(("S", x, B)); ts = rg.sample(terms + [s(c)], min(k, len(terms) + 1))
        out.update(("K", x, B, t) for t in ts); ats.extend(inst(B, x, t) for t in ts + [c]); return ts + [c]
    if rg.random() < .67:
        F = b1("x"); neg = rg.random() < .5; X = ("e", "y", F); B = ("n", X) if neg else X
        for t in add("x", B, 1): add("y", inst(F, "x", t), 1)
    else:
        for _ in range(2): add("y", b1(rg.choice(terms)), 2)
    lit = lambda a: rg.choice([a, ("n", a)])
    qf = [a for a in ats if rk(a) == 0]
    for _ in range(7): out.add(("N", lit(rg.choice(qf)) if rg.random() < .7 else ("i", lit(rg.choice(qf)), lit(rg.choice(qf)))))
    return sorted(out, key=repr)
STAT = {}
@check("J07", "Lemma 2, own program: random minimal contradictory sets of S, K and quantifier-free formulas stay contradictory each round, S/K/N kept, number of owned constants of highest rank falls by 1")
def _():
    rg = random.Random(7); done = rounds = deep = selft = 0
    for _ in range(4000):
        if done >= 300: break
        D = pool(rg)
        if sat([fml(d) for d in D]): continue
        rg.shuffle(D)
        for d in sorted(D, key=lambda d: d[0] != "N"):         # quantifier-free ones go first, so that S and K are needed
            E = [e for e in D if e != d]
            if not sat([fml(e) for e in E]): D = E
        D = set(D)
        if not owned(D): continue
        done += 1; deep += any(1 + rk(c[2]) > 1 for c in owned(D))
        while owned(D):
            _n, _t, c = pick(D); selft += any(d[0] == "K" and d[1:3] == c[1:] and occurs(c, d[3]) for d in D)
            D, fine = step(D); rounds += 1
            if not fine or sat([fml(d) for d in D]) or len(D) > 3000: return False
    STAT.update(sets=done, rounds=rounds, rank2=deep, self_terms=selft)
    return done >= 200 and deep > 20

@check("J08", "the measure of Lemma 2 must count constants whose S or K stands in D: counted as 'constants in D' it need not fall, and a K alone gives no constant at all")
def _():
    B = ("n", p("y")); c = ("c", "y", B); has = lambda D: any(occurs(c, d if d[0] == "N" else fml(d)) for d in D)
    D = {("S", "y", B), ("K", "y", B, s(c)), ("N", ("i", p(c), p(s(c))))}
    D1, fine = step(D)
    return fine and has(D) and has(D1) and not owned(D1) and not has({("K", "y", B, "0")}) and owned({("K", "y", B, "0")}) == {c}

@check("J09", "Lemma 2.3 does not follow from 2.2 alone (D0 = B(t) v N); it follows from 2.1, since B(c) gives every B(ti)->B(c)")
def _():
    two = all(I((b or n) and not b, n) for b in B2 for n in B2); three = all(I((b or n) and b, n) for b in B2 for n in B2)
    one = all(I(bc, I(b1, bc) and I(b2, bc)) for bc, b1, b2 in itertools.product(B2, repeat=3))
    return two and not three and one

@check("J10", "Lemma 1, rules and axioms: S gives the 'all' rule and the 'there is' rule, K both axioms, with all = not-there-is-not (truth tables)")
def _():
    # e = (Ex)-B, bc = B(c), bt = B(t); f = (Ex)B
    all_rule = all(I(I(a, bc) and I(e, not bc), I(a, not e)) for a, bc, e in itertools.product(B2, repeat=3))
    ex_rule = all(I(I(bc, a) and I(f, bc), I(f, a)) for a, bc, f in itertools.product(B2, repeat=3))
    ax = all(I(I(not bt, e), I(not e, bt)) for bt, e in itertools.product(B2, repeat=2))
    return all_rule and ex_rule and ax

@check("J11", "Lemma 1, equality axiom with one quantifier: t=u -> ((Ey)r(y,t) -> (Ey)r(y,u)) from S, K and one quantifier-free instance; K or S left out: not")
def _():
    t, u = "0", s("0"); B, C = r("y", t), r("y", u); c = ("c", "y", B); q = ("p", ("eq", t, u))
    D = [fml(("S", "y", B)), fml(("K", "y", C, c)), ("i", q, ("i", r(c, t), r(c, u)))]
    g = ("n", ("i", q, ("i", ("e", "y", B), ("e", "y", C))))
    return not sat(D + [g]) and all(sat([d for d in D if d != e] + [g]) for e in D)

if __name__ == "__main__":
    for n, w, f in CH:
        try: x = "PASS" if f() else "FAIL"
        except Exception as e: x = "FAIL " + repr(e)[:150]
        print(n, x, w)
    if "-v" in sys.argv: print(STAT)
