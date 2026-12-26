"""Matters across units, part B (pages 29-81)."""
import sys, itertools as it, math, random
sys.path.insert(0, 'tools')
import logic
from logic import taut, valid_upto, satisfiable_upto, equiv, matrix_taut
from fractions import Fraction as F
C = {}
def X(k):
    def d(f): C[k] = f; return f
    return d
def subs(D):
    D = list(D)
    for k in range(len(D)+1):
        for c in it.combinations(D, k): yield frozenset(c)
imp = lambda a, b: (not a) or b
ONE = {'p.36': "ex x. all y. (P(y) <-> y = x)", 'p.47/52, 113': "(ex x. P(x)) & (all x. all y. (P(x) & P(y) -> x = y))"}

@X('X10')
def _():
    # p.39 counts 0..n (n+1 things, p.37), not the numbers before n; and v exceeds every represented number, itself among them
    cnt = all(len(range(0, n+1)) == n+1 for n in range(20))
    # p.40 kernel: v is represented (v in R), every represented r has G(b,r) with b represented, b<=v ; G excludes <= backwards; <= transitive
    k = taut("(Gbv & Lbv) & (Gbv -> ~Lbv) -> Z")
    # Dedekind: T part of S and T not equinumerous with a part of S, taken for T itself (identity map)
    d = taut("(TpartS & (TpartS -> ~TeqT)) & TeqT -> Z")
    return cnt and k and d, "n+1 numbers from 0 to n; a greatest number of things refutes itself (b=v); T within S and equal to itself refutes p.34's totality (p.40)"
@X('X11')
def _():
    n = 3; D = range(n); P = list(it.product(D, D)); cnt = [0]*4
    for bits in range(1 << 9):
        R = {P[i] for i in range(9) if bits >> i & 1}
        refl = all((x,x) in R for x in D); sym = all((y,x) in R for x,y in R)
        tr = all((x,z) in R for x,y in R for y2,z in R if y == y2)
        ii = all((x,y) in R for x,z in R for y,z2 in R if z == z2)
        a, b = refl and ii, sym and tr
        if a and not b: return False, 'x'
        if (b and refl) != a: return False, 'y'
        cnt[0] += a; cnt[1] += b
        # both pairs make the rows R(x,.) equal or disjoint kinds
        if b:
            rows = {frozenset(y for y in D if (x,y) in R) for x in D} - {frozenset()}
            if any(r & s and r != s for r in rows for s in rows): return False, 'z'
    return cnt[0] < cnt[1], f"on 3 things {cnt[0]} relations have p.29's pair, {cnt[1]} have symmetry and transitivity; they agree exactly on things that stand in the relation to themselves"
@X('X12')
def _():
    a, b = ONE.values(); f = f"({a}) <-> ({b})"
    two = "ex x. ex y. (~(x = y) & P(x) & P(y) & (all z. (P(z) -> x = z | y = z)))"
    ok = valid_upto(f, 6) is None
    from itertools import product
    sat1 = valid_upto(f"~(({a}) & ({two}))", 5) is None
    return ok and sat1, "one-ness of p.36, p.47/52, Sol of p.113 and the two conditions of p.47 r14-r16: the same (no countermodel up to 6); two-ness excludes one-ness"
@X('X13')
def _():
    S = "(S(a,b) & ~S(a,a) & S(b,b) & ~S(b,a))"
    res = {}
    for n in range(1, 5):
        res[n] = set()
        for s in it.product(range(n), repeat=n):
            nop = [x for x in range(n) if x not in s]
            if len(nop) != 1: continue
            seen = {nop[0]}; x = nop[0]
            while s[x] not in seen: x = s[x]; seen.add(x)
            if len(seen) == n: res[n].add(len(set(s)) == n)
    return res[1] == set() and res[2] == {False} and True not in res[3] | res[4], "1), 2), 4) without 3): no model with 1 thing, one with 2 things (1'=2'=2, pp.6 and 68); all four together: no model with 1-4 things"
@X('X14')
def _():
    r = valid_upto("~(all x. (E(x,r) <-> ~E(x,x)))", 3) is None and taut("~(Err <-> ~Err)")
    b = taut("(Ebb <-> Eba & ~Ebb) -> ~Eba")                 # restriction 1 of p.52: b = {x in a: x not in x} is not in a
    noset = valid_upto("(all a. ex b. all x. (E(x,b) <-> E(x,a) & ~E(x,x))) -> ~(ex s. all x. E(x,s))", 3) is None
    return r and b and noset, "p.41: R in R iff not; p.52: with separation the same set only shows b not in a, and that no thing contains all things"
@X('X15')
def _():
    A1b = "(all a. all x. ex c. all y. (E(y,c) <-> E(y,a) | y = x))"
    one = satisfiable_upto(A1b, 1) is not None
    sep0 = "(all a. ex n. all y. ~E(y,n))"                    # one instance of 2): the null set
    none = satisfiable_upto(f"{A1b} & {sep0}", 3) is None
    # without a finite bound: with 1b and the null set there is no finite model (set of all things would be a thing; its separation set r is no element)
    return one and none, "1a, 1b alone: a one-thing model x={x}; with the null set from 2): no model up to 3 things (no finite one at all: 1b would collect all things in one)"
@X('X18')
def _():
    n = 3; bad1 = 0; ok = True; least = True
    U = list(subs(range(n)))
    for ch in it.product(*[(sorted(s) if s else range(n)) for s in U]):
        e = dict(zip(U, ch)); ok &= all(imp(b in s, e[s] in s) for s in U for b in range(n))
    # equality of choice for a term that may depend on the predicate, not its extent: two names p,q of one extent, different values
    dep = valid_upto("(all x. (P(x) <-> Q(x))) & (ex x. (P(x) & x = e)) & (ex x. (Q(x) & x = f)) -> e = f", 2) is not None
    cnt = 0
    for s in subs(range(5)):                                  # p.98: three axioms leave one value
        v = [e for e in range(5) if all(imp(b in s, e in s) and imp(b in s, e <= b) for b in range(5)) and imp(e != 0, e in s)]
        cnt += 1
        if len(v) != 1: return False, 'values'
    return ok and dep and cnt == 32, "Ab -> A(eps A) holds for every choice function on sets (p.54/55 = p.81), equality of choice does not follow from it (2 things), but does from the three axioms of p.98 (value unique for all 32 sets below 5)"
@X('X19')
def _():
    ld = lambda a: next(d for d in range(2, a+1) if a % d == 0)
    ok = all((lambda p: p > n and all(p % d for d in range(2, int(p**.5)+1)))(ld(math.factorial(n)+1)) for n in range(1, 13))
    return ok, "least divisor other than 1 of n!+1 is prime and > n, n=1..12 (pp.59 and 66 name the same method)"
@X('X20')
def _():
    pr = [2,3,5,7]; ok = True
    for k in (1, 2):
        N = 2**(2**(k+1)); P = F(1)
        for p in pr[:k]: P *= sum(F(1, p**i) for i in range(2**(k+1)+1))
        H = sum(F(1, i) for i in range(1, N+1)); ok &= P < 2**k < H
        ok &= any(any(m % q == 0 for q in range(2, m+1) if all(q % d for d in range(2, q)) and q not in pr[:k]) for m in range(2, N+1))
    fac = all(sum(F(1, p**i) for i in range(20)) < 2 for p in (2,3,5,7,11))
    return ok and fac, "k=1,2: finite product < 2^k < harmonic sum up to 2^(2^(k+1)); every factor < 2: p.60 closes what p.109 begins"
@X('X21')
def _():
    # worlds 0 <= 1; one thing a; first model: P holds of a at 0 and 1, second thing b only at 1, without P
    D = {0: ['a'], 1: ['a','b']}; P = {0: {'a'}, 1: {'a'}}; up = {0: [0,1], 1: [1]}
    allP = lambda w: all(x in P[v] for v in up[w] for x in D[v])
    neg = lambda f: (lambda w: all(not f(v) for v in up[w]))
    notP = lambda x: neg(lambda w: x in P[w])
    exnot = lambda w: any(notP(x)(w) for x in D[w])
    s1 = neg(allP)(0) and not exnot(0)                         # p.63/64 and p.70: not-all without there-is-one-not
    fin = valid_upto("~(all x. P(x)) -> (ex x. ~P(x))", 4) is None
    nall = lambda w: all(imp(exnot(v), neg(allP)(v)) for v in up[w])
    return s1 and fin and nall(0), "one two-stage model refutes the step on pp.63-64 and on p.70 r16 alike; the converse step holds in it; classically the step holds"
@X('X22')
def _():
    # double negation and excluded middle as schemas: Heyting tables on chains, bar as pseudo-complement
    ok = True
    for n in (2, 3, 4):
        V = range(n); top = n-1; im = lambda a, b: top if a <= b else b; no = lambda a: im(a, 0)
        em = all(max(a, no(a)) == top for a in V); dn = all(im(no(no(a)), a) == top for a in V); ok &= em == dn == (n == 2)
    # stipulated negations of p.64/65: opposite of all is ex not, opposite of ex is all not: twice gives the formula back
    st = valid_upto("(all x. ~~P(x)) <-> (all x. P(x))", 3) is None and valid_upto("(ex x. ~~P(x)) <-> (ex x. P(x))", 3) is None
    der = taut("(~~(A | ~A) -> (A | ~A)) & ~~(A | ~A) -> A | ~A") and taut("(A | ~A) & (~A -> (~~A -> A)) & (A -> (~~A -> A)) -> (~~A -> A)")
    return ok and st and der, "as general laws the two stand and fall together (tables with 2, 3, 4 values); for the stipulated opposites double negation is trivial"
@X('X23')
def _():
    r = random.Random(1); ok = True
    for _ in range(200):
        A, B, D_, E, G, H = [r.randint(1, 30) for _ in range(6)]; v = lambda p: p[0]-p[1]
        add = lambda p, q: (p[0]+q[0], p[1]+q[1]); mul = lambda p, q: (p[0]*q[0]+p[1]*q[1], p[0]*q[1]+p[1]*q[0])
        p, q, s = (A,B), (D_,E), (G,H)
        ok &= v(add(p,q)) == v(p)+v(q) and v(mul(p,q)) == v(p)*v(q) and mul(p, add(q,s)) == add(mul(p,q), mul(p,s)) and min(mul(p,q)) > 0
        c = lambda x, y: (x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0]); ok &= c(p, c(q,s)) == c(c(p,q), s)
    return ok and c((0,1),(0,1)) == (-1,0) and c((1,2),(2,1))[0] == 0, "p.19's pairs satisfy the laws p.68 uses; the product of two complex pairs of positive reals can have first component 0, so p.68 needs the general reals of p.19 as components"
@X('X24')
def _():
    a = taut("F & ~F -> Z") and taut("~E00 & E00 -> F & ~F")
    return a, "with 0=0: some F with not-F provable iff 0 unequal 0 provable (p.72 = p.81 = p.87)"
@X('X25')
def _():
    AR = {'K':"A -> (B -> A)", 'W':"(A -> (A -> B)) -> (A -> B)", 'C':"(A -> (B -> C)) -> (B -> (A -> C))", 'B':"(B -> C) -> ((A -> B) -> (A -> C))"}
    NE = {'E':"A -> (~A -> B)", 'M':"(~A -> A) -> A", 'R':"(A -> B) -> ((A -> ~B) -> ~A)", 'N':"~~A -> A"}
    def tab(V, im, no): return {'imp': {(a,b): im(a,b) for a in V for b in V}, 'not': {a: no(a) for a in V}}
    T2 = lambda no: (range(2), {1}, tab(range(2), lambda a,b: int(a <= b), no))
    T = [T2(lambda a: 0), T2(lambda a: 1), (range(3), {2}, tab(range(3), lambda a,b: 2 if a <= b else b, lambda a: 2 if a == 0 else 0)),
         (range(4), {3}, tab(range(4), lambda a,b: (3 & ~a) | b, lambda a: 0 if a == 3 else 3))]
    ref = set(); g = lambda f, t: matrix_taut(f, t[2], t[1], t[0]) is None
    for t in T:
        if not all(g(f, t) for f in AR.values()): return False, 'arrow'
        h = {k for k, f in NE.items() if g(f, t)}
        for m in ('EN','ER','MN','MR'):
            if set(m) <= h and len(h) < 4: ref.add(m)
        if set('EM') <= h or set('RN') <= h:
            if len(h) < 4: return False, 'pair'
    return ref == {'EN','ER','MN','MR'}, "each of the four mixtures (one formula from each pair of p.112) is refuted by a table with 2 to 4 values; no such table refutes either pair"
@X('X26')
def _():
    fs = ["(A -> B) & (B -> C) -> (A -> C)", "(A & B -> S) <-> (A -> (B -> S))", "(A & B -> S) <-> ((~A | ~B) | S)", "(A -> B) -> ((A -> C) -> (A -> B & C))", "A -> (B -> A & B)"]
    return all(map(taut, fs)), "chain sentence (pp.74, 111), taking premises apart (pp.77, 112), joining conclusions (pp.76, 92): tautologies"
@X('X27')
def _():
    good = valid_upto("(all a. (G(a) -> F)) <-> ((ex a. G(a)) -> F)", 5) is None
    bad = valid_upto("(all a. (G(a) -> F)) <-> (ex a. (G(a) -> F))", 2) is not None
    dual = valid_upto("(ex a. (G(a) -> F)) <-> ((all a. G(a)) -> F)", 5) is None
    return good and bad and dual, "the form of p.77's rule holds, p.78 r23 as written fails with 2 things; the right side as written belongs to (a)G -> F"
@X('X28')
def _():
    # 114: (Ea)Aa := A(eps A), (a)Aa := A(eps not-A) for every choice function on 3 things; 99: the same as equivalences
    n = 3; U = list(subs(range(n))); D = frozenset(range(n)); k = 0
    for ch in it.product(*[(sorted(s) if s else range(n)) for s in U]):
        e = dict(zip(U, ch)); k += 1
        for A in U:
            if (e[A] in A) != bool(A) or (e[D-A] in A) != (A == D): return False, 'x'
    return True, f"for all {k} choice functions on 3 things A(eps A) is 'there is' and A(eps not-A) is 'all': p.114's notation and p.99's axioms give the same quantifiers"
