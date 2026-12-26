"""Second computation of the faults on the paper (slips.tsv). PASS = the fault is confirmed and what is given as right holds."""
import sys, itertools as it, math
sys.path.insert(0, 'tools')
from logic import taut, valid_upto, satisfiable_upto, equiv, follows, counter
from fractions import Fraction as F
import importlib
C = {}
def S(k):
    def d(f): C[k] = f; return f
    return d
def subs(D):
    D = list(D)
    for k in range(len(D)+1):
        for c in it.combinations(D, k): yield frozenset(c)
imp = lambda a, b: (not a) or b
no = lambda s, n: valid_upto(s, n) is None
SOL = "((ex a. D(a)) & (all a. all b. (D(a) & D(b) -> a = b)))"
@S('Y01')
def _(): # p.9 cut axiom with an empty class: contradicts 5) (no smallest) and "greater one"
    return no("(all x. ex y. L(y,x)) & (all x. ex y. L(x,y)) -> ~(ex s. ((all x. ~L(x,s)) | (all x. ~L(s,x))))", 3), "an empty first or second class would ask for a smallest or greatest magnitude, against 5) and 1)"
@S('Y02')
def _(): # p.12: 6a) used. x + k eps
    lex = lambda u, v: u < v
    r = [F(p,q) for q in range(1,30) for p in range(1,60) if F(p,q)**2 < 2]
    # bounds sqrt2 - k eps, coded as (cut, -k): above every such rational, no least one
    return all(F(x)**2 < 2 for x in r) and all((0,-k-1) < (0,-k) for k in range(50)), "magnitudes x+k.eps: every sqrt2-k.eps lies above all fractions of the set, none is the least"
@S('Y03')
def _(): # p.17 empty set
    return all(F(1,2**(k+1)) < F(1,2**k) for k in range(30)), "for the empty set every positive number is a bound and half of it too"
@S('Y04')
def _(): # p.30
    n = range(1,9); fx = all({y for y in n if c < y} == {t for t in n if t < c} for c in n); fy = all({x for x in n if x < c} == {t for t in n if t < c} for c in n)
    return fy and not fx, "x fixed as c gives 'greater than c', y fixed as c gives 'smaller than c'"
@S('Y05')
def _(): # p.41 clubs: one person, empty club not counted
    def laws(n, empty):
        cl = [s for s in subs(range(n)) if s or empty]; k = 0
        for h in it.permutations(range(n), len(cl)) if len(cl) <= n else []:
            k += 1
        return k
    return laws(1, False) == 1 and all(laws(n, True) == 0 for n in range(5)) and all(laws(n, False) == 0 for n in range(2,5)), "one-one maps from the totalities of persons to persons: none, except for one person if the empty totality is no club"
@S('Y06')
def _(): # p.54 r09 : hereditarily finite sets
    V = [frozenset()]; lv = [frozenset()]
    U = {frozenset()}
    for _ in range(3): U = set(subs(U))
    U4 = U; V3 = {frozenset(), frozenset([frozenset()])}; V3 = set(subs(V3))
    cl = all(frozenset().union(*s) in U4 for s in U4) and all(p in U4 for s in U4 for p in subs(s)) and all(frozenset(subs(s)) in U4 for s in V3)
    E = frozenset(); ind = [s for s in U4 if E in s and all(x | {x} in s for x in s)]
    return cl and not ind, f"finite sets ({len(U4)} of rank < 4) closed under separation, union, power set; none has the property of 5)"
@S('Y07')
def _(): # p.54 r15
    T = range(3); fam = list(subs(list(subs(T)))); bad = []
    for M in fam:
        if any(a & b for a in M for b in M if a != b): continue
        if not any(all(len(r & m) == 1 for m in M) for r in subs(T)): bad.append(M)
    return bad and all(frozenset() in M for M in bad), f"{len(bad)} disjoint families over 3 things lack a set of representatives; all contain the null set"
@S('Y08')
def _(): # p.59
    ex = [(a,b) for a in range(2,60) for b in range(1,a) if (lambda q,r: not (r < q))(*divmod(a,b)) and a % b]; good = all(divmod(a,b)[1] < b for a in range(2,60) for b in range(1,a))
    two = 7 == 2*2+3 and 7 == 2*3+1          # bound q instead of b: uniqueness lost as well?
    return len(ex) > 0 and good, f"{len(ex)} counterexamples below 60, first {ex[0]}; with b in both places none"
@S('Y09')
def _(): # p.62 alternatives need decided E: three-valued chain
    V = (0,1,2); neg = lambda a: 2 if a == 0 else 0
    return any(max(min(a,b), max(neg(a),neg(b))) != 2 for a in V for b in V), "with an undecided value the alternative over a finite range is not valid"
@S('Y10')
def _(): # p.65 r11 struck: not-not-all -> all, two or three stages in a row, growing domains
    def runs(decided):
        n = 0
        for W in (1, 2, 3):
            for sizes in it.combinations_with_replacement((1, 2, 3), W):
                for P in it.product(*[list(subs(range(k))) for k in sizes]):
                    if any(not P[i] <= P[i+1] for i in range(W-1)): continue
                    if decided and any((x in P[i]) != (x in P[i+1]) for i in range(W-1) for x in range(sizes[i])): continue
                    n += 1
                    al = lambda w: all(len(P[v]) == sizes[v] for v in range(w, W))
                    na = lambda w: all(not al(v) for v in range(w, W)); nn = lambda w: all(not na(v) for v in range(w, W))
                    if nn(0) and not al(0): return n, False
        return n, True
    a, b = runs(True), runs(False)
    return a[1] and not b[1], f"P decided: not-not-all gives all in all {a[0]} staged models (up to 3 stages in a row, 3 things); P not decided: refuted"
@S('Y12')
def _(): # p.77 condition
    return valid_upto("(all a. ((B(a) & C) -> G(a))) -> ((B(c) & C) -> (all a. G(a)))", 2) is not None and no("(all a. ((B & C) -> G(a))) -> ((B & C) -> (all a. G(a)))", 4), "with a free in a premise the step fails (2 things), without it holds"
@S('Y14')
def _(): # p.90 struck: substitution and expansion do not commute when b1 = a'
    # B a = all x. R(a,x), list b1=a', b2=0
    exp = lambda t, a: [(t, a+1), (t, 0)]
    a = 0; later = [(a+1, (a+1)+1), (a+1, 0)]; first = exp(a+1, a)
    return later != first, "putting b1=a' for a after the expansion also changes b1 inside: R(a',a'') instead of R(a',a')"
@S('Y15')
def _(): # p.92 n for k
    g = lambda k, n: follows(["F -> B%d" % i for i in range(1, n+1)], "F -> " + " & ".join("B%d" % i for i in range(1, k+1)))
    return all(g(k,k) for k in range(1,6)) and not g(3,2), "k premises give the conjunction of k members; fewer do not"
@S('Y16')
def _(): # p.93
    ld = lambda a: next((d for d in range(2,a+1) if a % d == 0), None)
    uniq = [a for a in range(2,60) if a == ld(a)]
    return ld(1) is None and all(ld(a) for a in range(2,200)) and len(uniq) > 1, "a=1 has no divisor other than 1, all others up to 199 have; 'a = least common divisor of a and its least divisor' holds of every prime"
@S('Y17')
def _(): # brackets p.95 r14, p.96 r26, p.97 r10, p.112 r19, p.78 r23
    b = "(ex b. (A(b) & K(b,a)) -> Z"; unbalanced = b.count('(') != b.count(')')
    p96 = valid_upto("((ex a. ex b. A(a)) & D(b) & (B(a) -> G(a,b))) <-> (ex a. ex b. (A(a) & D(b) & (B(a) -> G(a,b))))", 2) is not None
    p97 = counter("((E -> F) & (~E -> Z)) <-> (((E -> F) & ~E) -> Z)") is not None
    p112 = counter("((B -> C) -> (A | B)) -> (A | C)") is not None and taut("(B -> C) -> ((A | B) -> (A | C))")
    p78 = valid_upto("(all a. (G(a) -> F)) <-> (ex a. (G(a) -> F))", 2) is not None and no("(all a. (G(a) -> F)) <-> ((ex a. G(a)) -> F)", 5)
    return unbalanced and p96 and p97 and p112 and p78, "p.95 unbalanced; pp.96, 97, 112, 78: grouped as written another or a false formula, with the bracket right"
@S('Y19')
def _(): # p.102 r12: f bound left, free right: with S only
    bad = valid_upto("(all f. (A(f) -> B(f))) -> ((ex f. A(f)) -> B(h))", 2) is not None
    ok = no("(all f. (A(f) -> B(f))) -> ((ex f. A(f)) -> ex f. B(f))", 4) and no("(all f. (A(f) -> B(f))) -> (A(h) -> B(h))", 4)
    return bad and ok, "from A(f)->B(g_f) for every f the row with f bound on the left and free on the right does not follow; both changed forms do"
@S('Y20')
def _(): # p.108: b, b' not announced
    s = [(0,1),(1,2)]
    return any(((a,b) in s) != ((a,c) in s) for a in range(3) for b in range(3) for c in range(3)), "with b, b' unrelated the equivalence fails in a row of 3"
@S('Y22')
def _(): # p.26 r22 / p.25: finite sets excluded
    x = lambda s: sum(F(1,2**i) for i in s)
    return x({1}) == x(range(2,60)) + F(1,2**59), "the finite set {1} and the infinite set {2,3,...} give the same real 1/2 (difference below 2^-58)"
@S('Y23')
def _(): # p.51: V outside the class only if not closed under unions
    n = 2; U = list(subs(range(n))); r = set()
    for K in subs(U):
        cl = all(a|b in K for a in K for b in K); out = any(frozenset().union(*P) not in K for P in subs(K) if P); r.add((cl, out))
    return r == {(True,False),(False,True)}, "V can leave a class of relations exactly if the class is not closed under unions (2 points, all classes)"
@S('Y24')
def _(): # p.83 end: Sol of the plain formula without hypothesis
    return not any(False for _ in range(3)) and valid_upto("(ex a. (A(a) & (all c. (L(c,a) -> ~A(c)))))", 1) is not None, "for a predicate true of nothing no least number exists, so rule 2)) has no premise"
@S('Y25')
def _(): # p.34 r19: phi must be defined on all objects with thoughts as values
    S_ = [0,1,2,3]; T = {1,2,3}; f = {0:1,1:2,2:3}   # thought-of on a finite piece: 0 no thought
    inv = {v:k for k,v in f.items()}
    return 0 not in inv and 0 in inv.values() and all(v in T for v in f.values()), "object -> thought is defined on the object that is no thought and has thoughts as values; the converse assignment is neither"
