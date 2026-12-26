"""Checks for answer.md.  A sentence is (frozenset premises, conclusion).  Derivable = the conclusion lies in the least set that
contains the premises and respects the axioms (trivial sentences, immediate inference and syllogism are thereby free)."""
import itertools, random
from fractions import Fraction as F
random.seed(1)
S = lambda K, b: (frozenset(K), b)

def close(K, B, skip=None):
    M = set(K); ch = True
    while ch:
        ch = False
        for i, (p, c) in enumerate(B):
            if i != skip and c not in M and p <= M: M.add(c); ch = True
    return M
def der(s, B, skip=None): return s[1] in close(s[0], B, skip)
def equiv(A, B): return all(der(s, B) for s in A) and all(der(s, A) for s in B)
def indep(B): return not any(der(B[i], B, i) for i in range(len(B)))
def subs(E, lo=0):
    E = list(E); return (c for r in range(lo, len(E) + 1) for c in itertools.combinations(E, r))
def closed_system(E, B): return [S(K, b) for K in subs(E, 1) for b in sorted(close(K, B) - set(K), key=str)]
def inabundant(T):
    T0 = set(T); return [s for s in T if not any((frozenset(q), s[1]) in T0 for q in subs(s[0], 1) if len(q) < len(s[0]))]
def reduce_random(T):
    B = list(T); random.shuffle(B); i = 0
    while i < len(B):
        if der(B[i], B, i): B.pop(i)
        else: i += 1
    return B
OUT = []
def K(n, ok, txt): print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {txt}")

# first example, p. 38
def ex1(N): return [S([0], k) for k in range(1, N + 1)] + [S([k + 1], k) for k in range(1, N)]
T = closed_system(range(6), ex1(5)); lin = [S([0], k) for k in range(1, 6)] + [S([j], k) for j in range(1, 6) for k in range(1, j)]
K(1, set(inabundant(T)) == set(lin), "p38: inabundant non-trivial sentences of the closed system = a_0->a_k, a_j->a_k (j>k>=1); indices <=5")

lin4 = [s for s in lin if s[1] < 5 and 5 not in s[0]]; base = ex1(4); n = bad = 0
for c in subs(lin4):
    B = list(c)
    if all(der(s, B) for s in base):
        n += 1
        if S([0], 4) not in B: bad += 1
        bad += sum(1 for i, s in enumerate(B) if s[0] == {0} and s[1] < 4 and not der(s, B, i))
K(2, n > 0 and not bad, f"p38: all {n} axiom systems of inabundant sentences, indices <=4: the last a_0->a_4 occurs, every earlier a_0->a_m is superfluous")

D = [S([k + 1], k) for k in range(1, 30)]
K(3, not der(S([0], 1), D) and all(der(S([0], k), [S([0], k + l), S([k + l], k)]) for k in range(1, 9) for l in range(1, 9)),
  "p38 r12-r16: a_0->a_k from the two sentences of r13; a_0->a_1 not from the remainder")

chain = [S([x], y) for x in range(5) for y in range(x + 1, 5)]; step = [S([x], x + 1) for x in range(4)]; n = bad = 0
for c in subs(chain):
    B = list(c)
    if all(der(s, B) for s in step):
        n += 1; bad += sum(1 for i, s in enumerate(B) if s[1] - min(s[0]) > 1 and not der(s, B, i))
K(4, n > 0 and not bad, f"p39: chain of 5 points, all {n} one-premise axiom systems: a sentence with a point between its ends is superfluous")

# the recipe for one-premise systems, elements added one after another
def recipe(order, le, whole):
    B = []; E = []
    for m in order:
        U = [y for y in E if le(m, y)]; L = [x for x in E if le(x, m)]
        Y = []; X = []
        for y in U:
            if all(le(y, z) or not le(z, y) for z in U) and not any(le(y, z) for z in Y): Y.append(y)
        for x in L:
            if all(le(z, x) or not le(x, z) for z in L) and not any(le(x, z) and le(z, x) for z in X): X.append(x)
        B += [S([x] + (U if whole else Y), m) for x in X] + [S([m], y) for y in Y]; E.append(m)
    return B
def good(E, le, whole):
    B = recipe(E, le, whole)
    return indep(B) and equiv(B, [S([x], y) for x in E for y in E if x != y and le(x, y)])
n = bad = 0
for N in (1, 2, 3, 4):
    P = [(i, j) for i in range(N) for j in range(N) if i != j]
    for bits in itertools.product((0, 1), repeat=len(P)):
        R = {p for p, b in zip(P, bits) if b} | {(i, i) for i in range(N)}
        if all((a, d) in R for (a, b) in R for (c, d) in R if b == c):
            n += 1; bad += sum(not good(list(range(N)), lambda x, y: (x, y) in R, w) for w in (0, 1))
K(5, n == 1 + 4 + 29 + 355 and not bad, f"recipe: independent and complete for all {n} preorders on 1-4 elements, both variants")
bad = 0
for _ in range(400):
    N = random.randint(5, 8); R = {(i, i) for i in range(N)} | {(random.randrange(N), random.randrange(N)) for _ in range(random.randint(2, 14))}
    while True:
        new = {(a, d) for (a, b) in R for (c, d) in R if b == c} - R
        if not new: break
        R |= new
    bad += sum(not good(list(range(N)), lambda x, y: (x, y) in R, w) for w in (0, 1))
K(6, not bad, "recipe: the same for 400 random preorders on 5-8 elements")
page38 = [S(range(k), k) for k in range(1, 13)] + [S([k + 1], k) for k in range(1, 12)]
K(7, set(recipe(range(13), lambda x, y: x == y or x == 0 or x > y > 0, True)) == set(page38),
  "recipe on a_0,a_1,...,a_12 (all elements above as premises) = the system of p38 r19-r22")
order = [F(0), F(1)]; page40 = [S([F(0)], F(1))]
for q in (2, 4, 8, 16):
    for p in range(1, q, 2):
        l, m, r = F(p - 1, q), F(p, q), F(p + 1, q); order.append(m); page40 += [S([l, r], m), S([m], r)]
K(8, set(recipe(order, lambda x, y: x <= y, False)) == set(page40), "recipe on 0,1,1/2,1/4,3/4,... (least elements above as premises) = the system of p40 r02-r08, to 1/16")

# counterexample a_n->a_{n+1}, a_n c->b
def cx(N): return [S([i], i + 1) for i in range(N)] + [S([i, 'c'], 'b') for i in range(N + 1)]
ok = True
for N in (2, 3, 4):
    E = list(range(N + 1)) + ['b', 'c']; C = cx(N)
    for k in subs(E):
        a = [x for x in k if isinstance(x, int)]
        want = set(k) | (set(range(min(a), N + 1)) if a else set()) | ({'b'} if a and 'c' in k else set())
        ok &= close(k, C) == want
K(9, ok, "counterexample: closure = K, all later a's, and b if c and some a are in K (windows N=2,3,4)")
ok = True; cnt = 0; sizes = set()
for N in (2, 3, 4):
    TT = closed_system(list(range(N + 1)) + ['b', 'c'], cx(N))
    for _ in range(150 if N < 4 else 40):
        extra = set(random.sample(TT, min(len(TT), random.randint(0, 20))))
        B = list(extra | set(reduce_random(random.sample(TT, len(TT)))))
        Kb = [(i, s) for i, s in enumerate(B) if s[1] == 'b']; cnt += 1
        lo = lambda s: min(x for x in s[0] if x not in ('b', 'c'))
        for i, s in Kb:
            if any(lo(t) > lo(s) for _, t in Kb): ok &= der(s, B, i)
        R = reduce_random(B); L = [s for s in R if s[1] == 'b']; sizes.add(len(L)); ok &= equiv(R, cx(N)) and len(L) == 1 and lo(L[0]) == N
K(10, ok, f"counterexample, {cnt} random axiom systems in windows N=2,3,4: K1->b superfluous when a K2->b starts later; independent ones keep exactly one ..->b, with the last a")
B = [S([i], 'b') for i in range(9)] + [S([i, 'b'], i + 1) for i in range(8)]
K(11, indep(B) and equiv(B, [S([i], i + 1) for i in range(8)] + [S([i], 'b') for i in range(9)]),
  "contrast: with a_n->b instead of a_n c->b the system a_n->b, a_n b->a_{n+1} is independent")

# finitely many elements: independent without abundant sentences
E = range(3); al = [S(k, b) for k in subs(E, 1) for b in E if b not in k]; seen = set(); ok = True
for c in subs(al):
    TT = closed_system(E, list(c)); key = frozenset(TT)
    if key in seen: continue
    seen.add(key); I = inabundant(TT); R = reduce_random(I); ok &= equiv(R, TT) and indep(R)
K(12, ok, f"three elements: all {len(seen)} closed systems have an independent axiom system of inabundant sentences")
A = page38
K(13, not any(s[1] == t[1] and t[0] < s[0] for s in A for t in A) and all(s[0] > {0} for s in A if len(s[0]) > 1),
  "sense of 'abundant': a_0..a_{k-1}->a_k is abundant with respect to the closed system, not with respect to the axiom system itself")
