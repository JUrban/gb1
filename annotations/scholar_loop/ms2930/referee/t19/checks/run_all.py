"""Referee's own checks.  J01-J09 use nothing of the first reader's; J10-J12 audit his programs."""
import os, sys, random
from itertools import product, combinations
HERE = os.path.dirname(os.path.abspath(__file__)); N = [0, 0]
def say(ok, text):
    N[0] += 1; N[1] += bool(ok); print(f"J{N[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)
def subsets(xs):
    xs = list(xs); return [frozenset(c) for k in range(len(xs) + 1) for c in combinations(xs, k)]
# ---- the statement itself
def iv1(F): return all(s in F for a in F for s in subsets(a))
def closed(F, n):
    """IV 2) for single-valued R with values among the n things: every image of a member of F is in F"""
    return all(im in F for a in F for im in images(a, n))
cache = {}
def images(a, n):
    if (a, n) not in cache: cache[a, n] = {frozenset(f) for f in product(range(n), repeat=len(a))}
    return cache[a, n]
# n things, F any family of classes of them that are extensions of sets (these sets need not be among the n things)
good = bad = need0 = fams = 0
for n in (1, 2, 3, 4):
    S = subsets(range(n))
    for code in range(1 << len(S)):
        F = {S[i] for i in range(len(S)) if code >> i & 1}; fams += 1
        if closed(F, n):
            if frozenset() in F: good += 1; bad += not iv1(F)
            else: need0 += bool(F) and not iv1(F)
say(bad == 0 and good > 0, f"all {fams} families of sets over 1-4 things: {good} have the set 0 and satisfy IV 2) (second members among the things), {bad} of them violate IV 1)")
say(need0 > 0, f"the same without the set 0: {need0} non-empty families satisfy IV 2) and violate IV 1), so I 1) is needed")
# ---- step 5.  Each clause, prenexed with witnesses x, c (domain) and y (range), speaks of at most x, y, z, c: 4 things decide it
ok = True; cnt = 0; U = range(4)
for a in subsets(U):
    for m in subsets(a):
        for c in m:
            cnt += 1; R = {(x, x) for x in m} | {(x, c) for x in a - m}
            ok &= {x for x, _ in R} == a and all(y == z for x, y in R for w, z in R if x == w) and {y for _, y in R} == m
say(ok, f"step 5, every m in a and every c in m over 4 things ({cnt} cases): domain a, single-valued, range m; 4 things decide the general case")
ok = True; cnt = 0
for n in (1, 2, 3):                                       # steps 1-4 with the class operations, things: n sets and their pairs
    things = list(range(n)) + [(x, y) for x in range(n) for y in range(n)]
    for bits in product((0, 1), repeat=n * n):
        eps = {(x, y) for x in range(n) for y in range(n) if bits[x * n + y]}
        for a in range(n):
            star = {p[0] for p in eps & {(v, a) for v in things}}
            ok &= star == {x for x in range(n) if (x, a) in eps}
            for m in subsets(star):
                for c in m:
                    cnt += 1
                    R = ({(v, v) for v in things} & {(x, y) for x in m for y in m}) | {(x, c) for x in star - m}
                    ok &= R == {(x, x) for x in m} | {(x, c) for x in star if x not in m}
say(ok, f"steps 1-4: a* and R formed from III 1)-6) for all relations on 1-3 sets, {cnt} cases (a, m, c)")
# ---- section 2
F0 = [frozenset(), frozenset([0])]                         # thing 0 = 0, thing 1 = (0); the pair (0,0) is no set
R = {(0, (0, 0))}
say({x for x, _ in R} == F0[1] and len(R) == 1 and {y for _, y in R} == {(0, 0)} and (0, 0) not in (0, 1), "IV 2) as worded: R = {(0,(0,0))}, set (0); the range has the non-set (0,0) as member")
# ---- the model with q = {q}: the axioms that do not name 0
D = ['q']; e = lambda x, y: True; sub = lambda x, y: all(not e(z, x) or e(z, y) for z in D)
ex = lambda f: any(f(b) for b in D)
g = all((x == y) == all(e(x, z) == e(y, z) for z in D) and (x == y) == all(e(z, x) == e(z, y) for z in D) for x in D for y in D)
g &= all(ex(lambda b: all(e(z, b) == (e(z, x) or z == y) for z in D)) for x in D for y in D)          # I 2)
g &= all(ex(lambda b: all(e(z, b) == sub(z, x) for z in D)) for x in D)                               # I 3)
g &= all(ex(lambda b: all(e(z, b) == any(e(z, w) and e(w, x) for w in D) for z in D)) for x in D)     # I 4)
say(g and not ex(lambda b: not e('q', b)), "model q = {q}: identity axioms, I 2), 3), 4) hold, no 0; (III with all collections as classes is trivial)")
# ---- page 112 with pairs as things of their own (nested tuples), classes as predicates: V is not cut off
isp = lambda u: isinstance(u, tuple); ist = lambda u: isp(u) and isp(u[0])
conv = lambda M: (lambda u: isp(u) and M((u[1], u[0])))
reb = lambda M: (lambda u: isp(u) and isp(u[1]) and M(((u[0], u[1][0]), u[1][1])))
rho = lambda M: conv(reb(M))
timesV = lambda M: (lambda u: isp(u) and M(u[0]))
T0 = [0, 1, (0, 1)]                                         # members of the triples: two sets and one pair
P = [(x, y) for x in T0 for y in T0]; T = [(p, z) for p in P for z in T0]
ok = True
for q in P:                                                # each identity depends on one bit of m only
    for v in (0, 1):
        m = lambda u, q=q, v=v: isp(u) and ((u == q) if v else (u != q))
        c1, c2 = rho(timesV(conv(m))), rho(rho(timesV(m)))
        ok &= all(c1(((x, y), z)) == m((x, z)) and c2(((x, y), z)) == m((y, z)) for (x, y), z in T)
say(ok, f"8): R n rho(conv m x V) and R n rho(rho(m x V)) pick (x,z), (y,z) in m, on {len(T)} triples, V not cut off")
def frho(R): return {((y, z), x) for (x, y), z in R}
rnd = random.Random(7); ok = True; small = [((x, y), z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
fam = [set(s) for s in subsets(small)] + [{t for t in T if rnd.random() < rnd.random()} for _ in range(3000)]
for R in fam:
    r = rho(lambda u, R=R: u in R); ok &= all(r(u) == (u in frho(R)) for u in T)
    dom = {u[0] for u in frho(R)}; dd = {u[0] for u in frho(frho(R))}
    ok &= dom == {(y, z) for (x, y), z in R} and {(q, p) for p, q in dd} == {(x, z) for (x, y), z in R}
    ok &= {u[0] for u in {(q, p) for p, q in R}} == {q for p, q in R}
say(ok, f"7) and range: all 256 classes of 8 triples, and a random sample of 3000 classes of {len(T)} triples")
say(all((a or b) == (not ((not a) and (not b))) for a in (0, 1) for b in (0, 1)), "union: V - ((V-m) n (V-n)), the four cases of one thing (these are all cases)")
# ---- audit of the first reader's programs
sys.path.insert(0, os.path.join(HERE, '..', 'proof', 'checks'))
import derive, fol
from theory import *
caught = []; orig = derive.fsub
def names(t): return {t} if isinstance(t, str) else set().union(*[names(x) for x in t[1:]])
def spy(f, s):
    if f[0] in ('all', 'ex') and {v for v, _ in f[1]} & set().union(set(), *[names(t) for t in s.values()]): caught.append((f, s))
    return orig(f, s)
derive.fsub = spy; lines = []
class Spy(derive.Kit):
    def line(self, name, params, hyps, goal): lines.append((name, hyps, goal)); return super().line(name, params, hyps, goal)
K = Spy()
for f in (derive.basics, derive.separation, derive.literal, derive.supplement, derive.simplify): f(K)
say(not caught and len(lines) == len(K.L), f"his derivations: {len(lines)} lines accepted, no term substituted is caught by a quantifier")
import signal
def alarm(*_): raise TimeoutError
signal.signal(signal.SIGALRM, alarm); wrong = []; saturated = cut_off = 0
for name, hyps, goal in lines:                             # do the hypotheses of a line alone already give anything whatever?
    signal.setitimer(signal.ITIMER_REAL, 0.6)
    try:
        r = fol.prove(hyps, A('fresh'), cap=6, rounds=2, limit=200)
        if r: wrong.append(name)
        else: saturated += 1
    except TimeoutError: cut_off += 1
    signal.setitimer(signal.ITIMER_REAL, 0)
say(not wrong and saturated > 0, f"his prover gets A(fresh thing) from the hypotheses of none of {saturated} lines (small search); {cut_off} more lines cut off by time, undecided")
s5 = [K.use('S5', 'a', 'm', 'c'), ax_typ] if (ax_typ := AX['typ']) else []
st = derive.star('a'); Rr = derive.un(derive.cut(derive.D, derive.prod('m', 'm')), derive.prod(derive.rest(st, 'm'), derive.sg('c')))
inc = al('y', imp(H('y', 'm'), E('y', 'a')))
def tries(h, g):
    signal.setitimer(signal.ITIMER_REAL, 5)
    try: return derive.attempt(h, g) is not None
    except TimeoutError: return False
    finally: signal.setitimer(signal.ITIMER_REAL, 0)
f1 = tries(s5, imp(an(A('a'), H('c', 'm'), inc), al('x y', imp(H(pr('x', 'y'), Rr), H('x', 'm')))))        # domain m: false
f2 = tries(s5, imp(an(A('a'), H('c', 'm'), inc), al('y', imp(E('y', 'a'), ex('x', H(pr('x', 'y'), Rr))))))  # range a: false
f3 = tries([K.use('S10', 'a', 'm', 'c')], imp(an(A('a'), inc), ex('b', an(A('b'), al('y', iff(H('y', 'm'), E('y', 'b')))))))  # c not in m
say(not (f1 or f2 or f3), "his prover does not prove three false variants within 5 s each (domain m; range a; m possibly empty without the set 0)")
print(f"{N[1]} of {N[0]} pass")
