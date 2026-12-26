"""Referee's own checks (independent code). A sentence is (premise bitmask, conclusion). Elements are 0..n-1."""
import random, itertools
from fractions import Fraction as F
random.seed(20261226)

def clo(M, B):
    ch = True
    while ch:
        ch = False
        for p, c in B:
            if p & M == p and not M >> c & 1:
                M |= 1 << c; ch = True
    return M
def der(s, B): return clo(s[0], B) >> s[1] & 1
def indep(B): return all(not der(s, [t for t in B if t != s]) for s in B)
def gen(B, T): return all(der(t, B) for t in T)
def bits(m): return [i for i in range(m.bit_length()) if m >> i & 1]
def closed(n, G):
    return [(K, b) for K in range(1, 1 << n) for b in bits(clo(K, G) & ~K)]
def inab(T):
    S = set(T)
    return [(K, b) for K, b in T if not any((K & ~(1 << i), b) in S and K & ~(1 << i) for i in bits(K))]
def greedy(T):
    B = list(T); random.shuffle(B)
    for s in list(B):
        R = [t for t in B if t != s]
        if der(s, R): B = R
    return B
def one(x, y): return (1 << x, y)
def say(n, ok, t): print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {t}")

# p.38: closed system and inabundant part, indices <= 6
G = [one(0, k) for k in range(1, 7)] + [one(k + 1, k) for k in range(1, 6)]
L = [one(0, k) for k in range(1, 7)] + [one(j, k) for j in range(2, 7) for k in range(1, j)]
say(1, set(inab(closed(7, G))) == set(L), "S7: inabundant non-trivial sentences of the closed system (indices<=6) are a0->ak, aj->ak (j>k)")

# S8/S9 on random inabundant axiom systems, indices <= 9
L9 = [one(0, k) for k in range(1, 10)] + [one(j, k) for j in range(2, 10) for k in range(1, j)]
ok = True; cnt = 0
for _ in range(1500):
    B = list(set(greedy(L9)) | set(random.sample(L9, random.randint(0, 20))))
    A = [c for p, c in B if p == 1]; top = max(A)
    ok &= gen(B, L9) and top == 9 and all(der(one(0, m), [t for t in B if t != one(0, m)]) for m in A if m < top)
    cnt += 1
say(2, ok, f"S8,S9: {cnt} random inabundant axiom systems (indices<=9): top a0->a9 present, every lower a0->am superfluous")

def recipe(order, le, whole=False):
    E = []; B = []; stages = []
    def mins(U):
        out = []
        for u in U:
            if not any(le(v, u) and not le(u, v) for v in U) and not any(le(u, w) and le(w, u) for w in out): out.append(u)
        return out
    for m in order:
        U = [y for y in E if le(m, y)]; D = [x for x in E if le(x, m)]
        Y = mins(U); X = mins([x for x in D]) if False else []
        for x in D:
            if not any(le(x, v) and not le(v, x) for v in D) and not any(le(x, w) and le(w, x) for w in X): X.append(x)
        for y in Y: B.append(one(m, y))
        for x in X:
            p = 1 << x
            for y in (U if whole else Y): p |= 1 << y
            B.append((p, m))
        E.append(m); stages.append((list(E), list(B)))
    return stages
ok = True; cnt = 0
for _ in range(1200):
    n = random.randint(5, 10)
    R = [[i == j for j in range(n)] for i in range(n)]
    for _e in range(random.randint(1, 2 * n)):
        R[random.randrange(n)][random.randrange(n)] = True
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if R[i][k] and R[k][j]: R[i][j] = True
    order = list(range(n)); random.shuffle(order)
    for whole in (False, True):
        for E, B in recipe(order, lambda x, y: R[x][y], whole):
            want = [one(x, y) for x in E for y in E if x != y and R[x][y]]
            ok &= indep(B) and gen(B, want) and all(gen(want, [s]) or der(s, want) for s in B)
    cnt += 1
say(3, ok, f"S15,S16: {cnt} random preorders (5-10 elements, random list order), every stage independent, sound and complete, both variants")

N = 9
le38 = lambda x, y: x == y or x == 0 or (y != 0 and x > y)
page38 = {(sum(1 << i for i in range(k)), k) for k in range(1, N)} | {one(k + 1, k) for k in range(1, N - 1)}
least = set(recipe(range(N), le38, False)[-1][1]); whole = set(recipe(range(N), le38, True)[-1][1])
say(4, whole == page38 and least != page38 and (0b101, 3) in least,
    "S17 p.38: only the variant with all elements above as premises gives a0...a(k-1)->ak; the construction of S15 gives a0 a(k-1)->ak")

vals = [F(0), F(1)]
for q in (2, 4, 8, 16, 32): vals += [F(p, q) for p in range(1, q, 2)]
ix = {v: i for i, v in enumerate(vals)}
page40 = {one(0, 1)}
for q in (2, 4, 8, 16, 32):
    for p in range(1, q, 2):
        l, m, r = ix[F(p - 1, q)], ix[F(p, q)], ix[F(p + 1, q)]
        page40 |= {(1 << l | 1 << r, m), one(m, r)}
got = set(recipe(range(len(vals)), lambda x, y: vals[x] <= vals[y], False)[-1][1])
say(5, got == page40 and indep(list(page40)) and gen(list(page40), [one(x, y) for x in ix.values() for y in ix.values() if vals[x] < vals[y]]),
    "S13,S17 p.40: construction = written system to 1/32; it is independent and complete there")

ok = True; cnt = 0
D = list(range(9))  # dyadics k/8
T = [one(x, y) for x in D for y in D if x < y]
for _ in range(800):
    B = list(set(greedy(T)) | set(random.sample(T, random.randint(0, 25))))
    for s in B:
        x = bits(s[0])[0]; y = s[1]
        if y - x > 1: ok &= bool(der(s, [t for t in B if t != s])); cnt += 1
say(6, ok, f"S12: {cnt} sentences with a point between their ends, in random axiom systems on k/8, all superfluous")

# counterexample: elements a0..aN, b=N+1, c=N+2
ok19 = ok20 = okone = True; cnt = 0
for N, runs in ((2, 1500), (3, 700), (4, 120), (5, 25)):
    b, c = N + 1, N + 2
    G = [one(i, i + 1) for i in range(N)] + [(1 << i | 1 << c, b) for i in range(N + 1)]
    T = closed(N + 3, G)
    low = lambda K: min(i for i in bits(K) if i <= N)
    for _ in range(runs):
        B = list(set(greedy(T)) | set(random.sample(T, min(len(T), random.randint(0, 25)))))
        Bb = [s for s in B if s[1] == b]
        for n in range(N + 1):
            ok19 &= any(s[0] >> c & 1 and low(s[0]) >= n for s in Bb)
        for s in Bb:
            if any(low(t[0]) > low(s[0]) for t in Bb): ok20 &= bool(der(s, [t for t in B if t != s]))
        R = greedy(B); okone &= indep(R) and len([s for s in R if s[1] == b]) == 1
        cnt += 1
say(7, ok19, f"S19: in {cnt} random axiom systems (N=2..5) some K->b has c and only a_m, m>=n, for every n")
say(8, ok20 and okone, "S20: K1->b superfluous whenever some K2->b starts later; greedy independent reducts keep exactly one ..->b")

# S18 closure description on N=7
N = 7; b, c = 8, 9
G = [one(i, i + 1) for i in range(N)] + [(1 << i | 1 << c, b) for i in range(N + 1)]
ok = True
for K in range(1 << 10):
    a = [i for i in bits(K) if i <= N]
    w = K
    if a:
        for i in range(min(a), N + 1): w |= 1 << i
        if K >> c & 1: w |= 1 << b
    ok &= clo(K, G) == w
say(9, ok, "S18: closure description on all 1024 sets, a0..a7, b, c")
