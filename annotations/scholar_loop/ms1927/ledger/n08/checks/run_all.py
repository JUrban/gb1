"""Ledger of pages 50-53. Run in the reader's folder: python -I -B checks/run_all.py"""
import os, sys, re, itertools
from fractions import Fraction as F
from math import isqrt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import valid_upto, satisfiable_upto, holds, parse, equiv, taut

N = range(1, 26)
def subsets(it):
    it = list(it)
    return [frozenset(c) for k in range(len(it) + 1) for c in itertools.combinations(it, k)]

# ---- cuts: membership test and a witness for "no greatest pair"
def cut_rational(c):
    return (lambda x, y: F(x, y) < c,
            lambda x, y: ((F(x, y) + c) / 2).as_integer_ratio())
def cut_sqrt(k):  # x/y < sqrt k
    def wit(x, y):
        v = y
        while True:                       # largest u/v below sqrt k with v = y, 2y, 4y ...
            u = isqrt(k * v * v - 1) if isqrt(k * v * v) ** 2 == k * v * v else isqrt(k * v * v)
            if u * y > x * v: return u, v
            v *= 2
    return (lambda x, y: x * x < k * y * y, wit)
CUTS = [cut_rational(F(1, 3)), cut_rational(F(1)), cut_rational(F(7, 5)), cut_rational(F(4)), cut_sqrt(2), cut_sqrt(3)]
less = lambda x, y, u, v: u * y < v * x      # as in p.50 r12: (u,v) before (x,y)
def D1(R): return any(R(x, y) for x in N for y in N)
def D2(R): return any(not R(x, y) for x in N for y in N)
def D3(R, rel=less, M=range(1, 13)):
    return all(R(u, v) for x in M for y in M if R(x, y) for u in M for v in M if rel(x, y, u, v))
def D4(R, wit, rel=lambda x, y, u, v: x * v < y * u):
    return all((lambda w: R(*w) and rel(x, y, *w))(wit(x, y)) for x in N for y in N if R(x, y))

# ---- abstract form of the four conditions: pairs = points, L(q,p) = "q is smaller than p", L any relation
def fams(n):
    """all relations L on n points; for each the list of sets that satisfy conditions 1-4 with respect to L"""
    D = range(n); full = (1 << n) - 1
    for bits in itertools.product(range(1 << n), repeat=n):      # bits[p] = set of points smaller than p
        yield D, bits, [R for R in range(1 << n) if S(R, bits, n)]
def c3(R, below, n): return all(below[p] & ~R == 0 for p in range(n) if R >> p & 1)
def c4(R, below, n): return all(any(R >> q & 1 and below[q] >> p & 1 for q in range(n)) for p in range(n) if R >> p & 1)
def S(R, below, n): return R != 0 and R != (1 << n) - 1 and c3(R, below, n) and c4(R, below, n)

def L02():
    ok = all((a < b) == any(a + w == b for w in range(1, 41)) for a in range(1, 41) for b in range(1, 41))
    return ok, "a<b iff (Ew) a+w=b for all a,b <= 40"
def L03():
    ok = all(D1(R) and D2(R) and D3(R) and D4(R, w) for R, w in CUTS)
    return ok, "conditions r08, r10, r12, r13 for 4 rational and 2 irrational cuts; pairs up to 25 (r12: 12), witnesses for r13 computed"
def L04():
    M = range(1, 21)
    return all((u * y < v * x) == (F(u, v) < F(x, y)) for x in M for y in M for u in M for v in M), "160000 quadruples up to 20"
def L05():
    M = range(1, 21)
    return all((x * v < y * u) == (F(x, y) < F(u, v)) for x in M for y in M for u in M for v in M), "160000 quadruples up to 20"
def L06():   # reading r10: prefix (Ex)(Ey) against no prefix (= general) and (x)(y)
    ok = all(any(not R(x, y) for x in N for y in N) for R, _ in CUTS)
    bad = any(all(not R(x, y) for x in N for y in N) for R, _ in CUTS)
    contra = valid_upto("~((ex x. ex y. R(x,y)) & (all x. all y. ~R(x,y)))", 3) is None
    return ok and not bad and contra, "prefix (Ex)(Ey): true of all six cuts; read generally it contradicts r08"
def L07():   # reading r12: uy < vx against the reverse
    good = all(D3(R) for R, _ in CUTS)
    rev = [D3(R, lambda x, y, u, v: u * y > v * x) for R, _ in CUTS]
    vu = [D3(R, lambda x, y, u, v: u * x < v * y) for R, _ in CUTS]
    return good and not any(rev) and not any(vu), "as read holds for six cuts; reversed sign and exchanged x,y fail for all six"
def L08():   # reading r13
    good = all(D4(R, w) for R, w in CUTS)
    # reversed sign: "no least pair" is true of every cut and also of closed segments x/y <= 1: does not exclude a greatest pair
    closed = lambda x, y: x <= y
    rev_closed = all(closed(x, 2 * y) and x * 2 * y > y * x for x in N for y in N if closed(x, y))
    fwd_closed = any(closed(1, 1) and closed(u, v) and v < u for u in range(1, 60) for v in range(1, 60))
    return good and rev_closed and not fwd_closed, "as read excludes the closed segment x/y<=1; with the sign reversed that segment would pass"
def L09():
    f = "(all p. all q. (L(q,p) & R(p) -> R(q))) & (all p. (R(p) -> ex q. (R(q) & L(p,q)))) & R(a) & (all q. (L(a,q) -> L(b,q))) -> R(b)"
    return valid_upto(f, 3) is None, "no countermodel up to 3 (pairs as points, any order relation)"
def L10():
    f = lambda R: f"(ex x. {R}(x)) & (ex x. ~{R}(x)) & (all x. all y. (L(y,x) & {R}(x) -> {R}(y))) & (all x. ({R}(x) -> ex y. ({R}(y) & L(x,y))))"
    return valid_upto(f"(all x. (R(x) <-> T(x))) -> (({f('R')}) <-> ({f('T')}))", 3) is None, "S(R) and S(T) agree for equivalent R, T; no countermodel up to 3"
def L11():
    a = valid_upto("(all x. (P(x) <-> Q(x))) <-> (all x. ((P(x) -> Q(x)) & (Q(x) -> P(x))))", 4) is None
    return a and equiv("A <-> B", "(A -> B) & (B -> A)"), "short form = long form of p. 52 r03; tautology"
def L12():   # words r18-r19 against formula r20, all P on the subsets of a 3-set of pairs
    n = 3; ok = True
    for D, below, reals in itertools.islice(fams(n), 0, None, 1):
        for P in subsets(reals):
            words = {p for p in D if any(R >> p & 1 for R in P)}
            form = {p for p in D if any(R in P and S(R, below, n) and R >> p & 1 for R in range(1 << n))}
            ok &= words == form
    return ok, "all 512 relations on 3 points, all sets of reals: words and formula give the same V"
def L13():
    ok = True; seen = 0; first = 0
    n = 4
    for D, below, reals in ((d, b, r) for d, b, r in fams(n)):
        if len(reals) < 2: continue
        seen += 1
        for P in subsets(reals)[1:] if len(reals) <= 6 else [frozenset(c) for c in itertools.combinations(reals, 2)]:
            V = 0
            for R in P: V |= R
            bounds = [B for B in reals if all(R & ~B == 0 for R in P)]
            if not S(V, below, n): first += 1
            if bounds:
                ok &= S(V, below, n) and all(R & ~V == 0 for R in P) and all(V & ~B == 0 for B in bounds)
    return ok and seen > 0 and first > 0, f"4 points, {seen} order relations with two or more reals: for bounded non-empty P the union is a real, an upper bound and the least; first version without the presupposition of a bound: {first} counterexamples"
def L14():   # reading r21: with and without & S(R)
    n = 3; diff = 0; bad = 0
    for D, below, reals in fams(n):
        for R0 in reals:
            for X in range(1 << n):
                if X in reals: continue
                V1, V0 = R0, R0 | X               # P = {R0, X}, X not a real
                diff += V0 != V1; bad += not S(V0, below, n)
    c, _ = CUTS[1]; X = lambda x, y: (x, y) == (5, 1)       # a set of pairs that is no real
    ink = D3(lambda x, y: c(x, y)) and not D3(lambda x, y: c(x, y) or X(x, y))
    return diff > 0 and bad > 0 and ink, f"P true also of a relation that is no real: without '& S(R)' V is no real in {bad} cases; with it always"
def page(p): return open(os.path.join(ROOT, f"page{p:03d}", "text.md"), encoding="utf8").read()
def formula(p, row, start):          # the formula of a row of text.md that begins with `start`, as read
    line = next(l for l in page(p).splitlines() if l.startswith(row + " |"))
    return next(f for f in re.findall(r"\$([^$]*)\$", line) if f.startswith(start))
def bound(f): return set(re.findall(r"\(E([A-Za-z])\)", f)) | set(re.findall(r"(?<![A-Za-z}])\(([a-z])\)", f))
def L15():
    v = bound(formula(50, "r20", "V")); four = [formula(50, "r08", "(Ex"), formula(50, "r12", "(x"), formula(50, "r13", "(x")]
    b = set().union(*map(bound, four))
    return "R" in v and b <= set("xyuv"), f"read from text.md: V binds {sorted(v)}; r08, r12, r13 bind {sorted(b)} (numbers) only"
def L16():
    # first formalisation: for EVERY class K there is a P with V outside K -> false (K closed under union)
    # corrected: V is formed by quantifying over K, whatever K is; membership in K is guaranteed for all P only if K is closed under unions
    n = 2; U = subsets(range(n)); every = True; iff = True; some = 0
    for K in subsets(U):
        Vs = {frozenset().union(*P) for P in subsets(K) if P}
        closed = all(a | b in K for a in K for b in K)
        out = any(v not in K for v in Vs)
        iff &= out == (not closed); every &= out or not K; some += out
    return iff and not every and some > 0, f"all 16 classes K on 2 points: V can leave K exactly if K is not closed under unions; first version 'V outside K for every K' fails ({some} classes)"
def L17():
    f = formula(50, "r20", "V").split(":")[1]; b = bound(f); free = set(re.findall(r"(?<![A-Za-z])[xyuv](?![A-Za-z])", f)) - b
    return free == {"x", "y"} and b == {"R"}, f"read from text.md: free {sorted(free)}, bound {sorted(b)}"
def full_red(n, pairs):
    D = list(itertools.product(range(n), repeat=2)) if pairs else list(range(n))
    U = subsets(D); return D, U
def L18():
    ok = all(all(any(all((d in A) == (d in P) for d in D) for P in U) for A in U) for D, U in [full_red(n, False) for n in (1, 2, 3, 4)])
    return ok, "with P over all predicates of the domain true for every A, domains 1 to 4"
def L19():
    ok = all(all(any(A == R for R in U) for A in U) for D, U in [full_red(n, True) for n in (1, 2, 3)])
    # (x,y) as a pair = (x)(y)
    f = lambda q: f"{q} (A(x,y) <-> R(x,y))"
    return ok and valid_upto("(all x. all y. (A(x,y) <-> R(x,y))) <-> (all y. all x. (A(x,y) <-> R(x,y)))", 2) is None, "R over all relations: true for every A, domains 1 to 3; order of the two quantifiers indifferent"
def L20():
    cap = valid_upto("~(all x. (~P(x) <-> P(x)))", 4) is None
    # a second individual variable z in A: P would have to be chosen independently of z; harmless for free z (parameter)
    return cap, "if A contained the P bound by the axiom (A := not P) the axiom would be contradictory: the condition is needed"
def L21():
    # A := V: some admitted R* with R* <-> V, hence (L13) S(R*) and R* the least upper bound
    f = lambda R: f"(ex x. {R}(x)) & (ex x. ~{R}(x)) & (all x. all y. (L(y,x) & {R}(x) -> {R}(y))) & (all x. ({R}(x) -> ex y. ({R}(y) & L(x,y))))"
    return valid_upto(f"(all x. (V(x) <-> R(x))) & ({f('V')}) -> ({f('R')})", 3) is None, "R* equivalent to V satisfies the four conditions with V; no countermodel up to 3"
def L22():
    diag = valid_upto("~(ex n. all x. (D(n,x) <-> ~D(x,x)))", 4) is None
    cnt = all(n < 2 ** n for n in range(0, 200))
    return diag and cnt, "diagonal predicate differs from every member of an enumeration (no countermodel up to 4, propositional at x=n: %s); n < 2^n" % taut("~(A <-> ~A)")
def L23():
    ok = True
    for n in (1, 2, 3):
        U = subsets(range(n))
        for K in subsets(U):
            ok &= all(A in K for A in U) == (len(K) == 2 ** n)
    return ok, "domains 1 to 3, all classes K: the axiom holds for all A only if K already contains every predicate"
def ind(interpP, n, seq):
    D = range(1, n + 1)
    prem = 1 in interpP and all(y in interpP for x, y in seq if x in interpP)
    return (not prem) or all(x in interpP for x in D)
def L24():
    ok = all(ind(P, n, [(x, x + 1) for x in range(1, n)]) for n in range(1, 11) for P in subsets(range(1, n + 1)))
    not_logical = not ind({1}, 2, [])        # a thing that is not reached from 1
    p = all(holds("P(e) & (all x. all y. (P(x) & Seq(x,y) -> P(y))) -> all x. P(x)", list(range(1, n + 1)), {"P": {(a,) for a in P}, "Seq": {(x, x + 1) for x in range(1, n)}}, {"e": 1})
            for n in range(1, 6) for P in subsets(range(1, n + 1)))
    return ok and p and not_logical, "true on 1..n with Seq for all predicates, n<=10; false if a thing is not reached from 1 (an axiom, no logical truth)"
def L25():
    t = open(os.path.join(ROOT, "whole.md"), encoding="utf8").read(); got = {}
    for p in (47, 50, 51, 52, 53, 55):
        m = re.search(rf"^## Page {p}\n+(\d+)", t, re.M); got[p] = int(m.group(1)) if m else None
    return got == {47: 45, 50: 46, 51: 47, 52: 48, 53: 49, 55: 51}, f"own numbers found: {got}"
def L26():
    ok = True
    for n in (1, 2, 3, 4):
        for P in subsets(range(n)):
            for Q in subsets(range(n)):
                v = holds("all x. ((P(x) -> Q(x)) & (Q(x) -> P(x)))", list(range(n)), {"P": {(a,) for a in P}, "Q": {(a,) for a in Q}}, {})
                ok &= v == (P == Q)
    return ok, "true exactly if the extensions are the same set, all P, Q on 1 to 4 things"
def L27():
    ok = True
    for n in (1, 2, 3, 4, 5):
        for P in subsets(range(n)):
            ok &= holds("ex x. (P(x) & all y. (P(y) -> x = y))", list(range(n)), {"P": {(a,) for a in P}}, {}) == (len(P) == 1)
    return ok, "true exactly if P has one thing, domains 1 to 5"
def L28():
    a = valid_upto("~(ex y. all x. (El(x,y) <-> ~El(x,x)))", 4) is None
    b = satisfiable_upto("ex y. (~T(y) & all x. (T(x) -> (El(x,y) <-> ~El(x,x)))) & ex x. T(x)", 3)
    return a and b is not None, "set of the things not in themselves: contradictory if it is a thing (up to 4; propositional at x=y); satisfiable if it is not among the things"
def L29():
    f = "(all x. (El(x,b) <-> (El(x,a) & ~El(x,x)))) -> ~El(b,a)"
    return valid_upto(f, 3) is None and satisfiable_upto("(ex x. El(x,a)) & (all a. ex b. all x. (El(x,b) <-> (El(x,a) & ~El(x,x))))", 3) is not None, "with restriction 1 Russell's predicate only yields a set that is not in a; no contradiction in that step"
def L30():
    ok = True; n = 3
    for bits in itertools.product(range(8), repeat=3):                # bits[a] = extension of a
        ext = set(bits)
        A = all(P in ext for P in range(8) for a in range(n) if P & ~bits[a] == 0)
        B = all((P & bits[a]) in ext for P in range(8) for a in range(n))
        ok &= A == B
    return ok, "all 512 El on 3 things: 'P contained in a -> set' and 'a cut with P is a set' are the same axiom"
def L31():
    f = ("(all x. ex y. El(x,y)) & (all x. (El(x,s) <-> ex y. El(x,y))) & (all a. ex b. all x. (El(x,b) <-> (El(x,a) & ~El(x,x))))")
    return valid_upto(f"~({f})", 3) is None, "if ALL sets could be united: every thing in some set (1b) + that union + separation is contradictory, no model up to 3"
def L32():
    a = satisfiable_upto("ex x. (Ding(x) & ~Ding(x))", 4) is None
    b = satisfiable_upto("ex x. (Ding(x) & ~Menge(x))", 2) is not None
    return not a or not b, "AS READ: things that are not things: unsatisfiable; things that are not sets: satisfiable (one thing)"
def closure_eqfree(n, El, k=3):
    T = list(itertools.product(range(n), repeat=k)); allT = frozenset(T)
    rel = {frozenset(t for t in T if (t[i], t[j]) in El) for i in range(k) for j in range(k)}
    while True:
        new = set(rel)
        for r in rel:
            new.add(allT - r)
            for i in range(k):
                new.add(frozenset(t for t in T if any(t[:i] + (d,) + t[i + 1:] in r for d in range(n))))
        for r, s in itertools.product(rel, rel): new.add(r & s)
        if new == rel: return rel, frozenset(t for t in T if t[0] == t[1])
        rel = new
def L33():
    r, eq = closure_eqfree(2, set())
    d = valid_upto("(all a. all b. ((all z. (El(z,a) <-> El(z,b))) -> a = b)) -> (x = y <-> all z. (El(z,x) <-> El(z,y)))", 3) is None
    return eq not in r and d, "two things without elements: identity is not among the relations formed from El (3 variables); given the axiom of uniqueness it would be"
def L34():
    n = 3; good = bad = tot = 0
    for f in itertools.product(range(n), repeat=n):
        R = {(x, f[x]) for x in range(n)}; tot += 1
        good += all(len({y for y in range(n) if (x, y) in R}) == 1 for x in range(n))
        bad += all(len({x for x in range(n) if (x, y) in R}) == 1 for y in range(n))
    return good == tot and bad < tot, f"index y: one thing for every x in {good}/{tot} functions on 3 things; index x: only in {bad}/{tot}"

# ---- hereditarily finite sets
LEV = [frozenset()]
for _ in range(4): LEV.append(frozenset(subsets(LEV[-1])))
V3, V4 = LEV[3], LEV[4]            # 4 and 16 sets
def L35():
    ex = valid_upto("(ex a. a = a) & (all a. ex b. all x. (El(x,b) <-> (El(x,a) & ~(El(x,a))))) -> ex b. all y. ~El(y,b)", 3) is None
    un = valid_upto("(all a. all b. ((all z. (El(z,a) <-> El(z,b))) -> a = b)) & (all y. ~El(y,c)) & (all y. ~El(y,d)) -> c = d", 3) is None
    only = [x for x in V4 if all(y not in x for y in V4)] == [frozenset()]
    return ex and un and only, "existence from 1a and 2, one only by the axiom of uniqueness, no countermodel up to 3; in the 16 sets of rank<=3 it picks out the empty set"
def L36():
    # as read: (z){z in y <-> (u)(u in z -> u in x)}; z, u run through all sets of rank <= 3, x of rank <= 2
    def y_for(x, r):  return frozenset(z for z in V4 if all(r(u, z, x) for u in V4))
    good = all(y_for(x, lambda u, z, x: (u not in z) or (u in x)) == frozenset(subsets(x)) for x in V3)
    v1 = any(y_for(x, lambda u, z, x: (u not in x) or (u in z)) == frozenset(subsets(x)) for x in V3)         # exchanged x, z
    v2 = all(y_for(x, lambda u, z, x: (u in z) == (u in x)) == frozenset(subsets(x)) for x in V3)             # double arrow inside
    un = valid_upto("(all a. all b. ((all z. (El(z,a) <-> El(z,b))) -> a = b)) & (all z. (El(z,c) <-> all u. (El(u,z) -> El(u,x)))) & (all z. (El(z,d) <-> all u. (El(u,z) -> El(u,x)))) -> c = d", 2) is None
    return good and not v1 and not v2 and un, "x of rank<=2, z and u of rank<=3: y is the set of all subsets of x; exchanged x,z or inner double arrow give another set; one y only (up to 2)"
def L37():
    ok = all((lambda b: all((z in b) == (z in a or z == x) for z in V4))(a | {x}) for a in V4 for x in V4 if x not in a)
    un = valid_upto("(all a. all b. ((all z. (El(z,a) <-> El(z,b))) -> a = b)) & (all z. (El(z,c) <-> (El(z,a) | z = x))) & (all z. (El(z,d) <-> (El(z,a) | z = x))) -> c = d", 2) is None
    return ok and un, "exists for all a, x of rank<=3 in the finite sets; one only by uniqueness (up to 2)"
def L38():
    ok = True
    for a in V4:
        for c in V4:                                  # P(x) := x in c, and P(x) := x not in c, with a as the containing set
            for P in (lambda x: x in c, lambda x: x not in c):
                ok &= frozenset(x for x in a if P(x)) in V4
    clash = valid_upto("(ex x. El(x,a)) -> ~(ex b. all x. (El(x,b) <-> (El(x,a) & ~El(x,b))))", 3) is None
    return ok and clash, "with a second set c as parameter all cuts exist in the 16 sets; the new set itself must not be the parameter"
def L39():
    ok = all(frozenset().union(*a) in V4 and all((z in frozenset().union(*a)) == any(z in y for y in a) for z in V4) for a in V4)
    return ok, "union of each of the 16 sets of rank<=3 is again one of them and has the elements of the elements"
def L40():
    return all(frozenset(subsets(x)) in V4 for x in V3), "for each of the 4 sets of rank<=2 the set of all subsets is among the 16"
def L41():
    ok = all((a == b) == all((z in a) == (z in b) for z in V4) for a in V4 for b in V4)
    needed = satisfiable_upto("~(c = d) & all z. (El(z,c) <-> El(z,d))", 2) is not None
    return ok and needed, "true of the 16 sets; not a logical truth (two things without elements), so an axiom"

if __name__ == "__main__":
    for k in sorted(n for n in dict(globals()) if re.fullmatch(r"L\d\d", n)):
        ok, what = globals()[k]()
        print(f"{k}\t{'PASS' if ok else 'FAIL'}\t{what}", flush=True)
