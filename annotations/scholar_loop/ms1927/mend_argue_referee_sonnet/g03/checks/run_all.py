"""Referee checks, independent of the first reader's code.  Finite instances only."""
from fractions import Fraction as F
import itertools as it
import random

random.seed(7)


def out(k, ok, s):
    print(k, "PASS" if ok else "FAIL", s)


def w3(p):
    return F(1, 3 ** p)


# J01 step (f)/S15 with INFINITE tails: c = sum over a finite part up to N, plus all p > N (= 3^-N / 2), or none
N = 8
sig = {p: [sum((w3(j) for j in range(1, p) if w >> (j - 1) & 1), F(0)) for w in range(1 << (p - 1))] for p in range(1, N + 4)}
ok = True
for b in range(1 << N):
    base = sum((w3(p) for p in range(1, N + 1) if b >> (p - 1) & 1), F(0))
    for tail in (F(0), w3(N) / 2):
        c = base + tail
        for p in range(1, N + 4):
            has = any(q + w3(p) <= c <= q + w3(p) * F(3, 2) for q in sig[p])
            want = bool(b >> (p - 1) & 1) if p <= N else tail > 0
            ok &= has == want
out("J01", ok, "interval criterion recovers p in T for p <= 11, finite and infinite tails, 512 sets")

# J02 step S16: the pairing is a bijection from pairs e,s>=1 onto p>=1
codes = sorted((e + s - 2) * (e + s - 1) // 2 + s for e in range(1, 80) for s in range(1, 80) if e + s <= 80)
out("J02", codes == list(range(1, len(codes) + 1)), f"p=(e+s-2)(e+s-1)/2+s hits 1..{len(codes)} once each")

# J03 steps S14, S17: conditions of page 50 on the cuts, the 'no greatest' one by an actual search for a larger pair
ok = True
for _ in range(40):
    T = {random.randint(1, 6) for _ in range(random.randint(1, 4))}
    c = sum(w3(p) for p in T)
    ok &= c <= F(1, 2) and F(1, 1) >= c
    R = [(x, y) for x in range(1, 7) for y in range(1, 25) if F(x, y) < c]
    for x, y in R:
        v = next(v for v in range(1, 10 ** 7) if F((x * v) // y + 1, v) < c)   # u/v > x/y and below c
        u = (x * v) // y + 1
        ok &= x * v < y * u and F(u, v) < c
out("J03", ok, "c <= 1/2 so (1,1) is out; for sampled pairs in the cut a strictly larger pair in the cut is found")

# J04 steps S16, S17 on a toy satisfaction: e=1 atom true of s=1, e=2 its negation, e=3 negation of that; s=1,2
pair = {(e + s - 2) * (e + s - 1) // 2 + s: (e, s) for e in range(1, 8) for s in range(1, 8)}
M = 10
sigm = {p: [sum((w3(j) for j in range(1, p) if w >> (j - 1) & 1), F(0)) for w in range(1 << (p - 1))] for p in range(1, M + 1)}


def recover(c):
    return frozenset(p for p in range(1, M + 1) if any(q + w3(p) <= c <= q + w3(p) * F(3, 2) for q in sigm[p]))


def tr(X, n):
    for p in range(1, M + 1):
        e, s = pair[p]
        if e > 3 or s > 2 or e - 1 > n:
            want = False
        elif e == 1:
            want = s == 1
        else:
            q = (e - 1 + s - 2) * (e - 1 + s - 1) // 2 + s
            want = q not in X
        if (p in X) != want:
            return False
    return True


cuts = [sum((w3(p) for p in range(1, M + 1) if b >> (p - 1) & 1), F(0)) for b in range(1 << M)]
good = [c for c in cuts if any(tr(recover(c), n) for n in range(3))]
top = sum(w3(p) for p in set().union(*[recover(c) for c in good]))
out("J04", len(good) == 3 and max(good) == top and all(recover(c) for c in good),
    "of 1024 cuts exactly three satisfy P (the c_n of n=0,1,2) and the largest is the cut of the union of the sets")

# J05 steps S10, S11 with v, -> and a quantifier: the clauses have one solution (2^20 candidates, mod 2)
S = list(it.product(range(2), repeat=2))
# formulas: a: x0+x0=x1 ; b: x0*x1=x0 ; o: a v b ; i: o -> a ; q: (x0) i
forms = "aboiq"
idx = {(f, s): k * 4 + j for k, f in enumerate(forms) for j, s in enumerate(S)}
ok_count = 0
for bits in range(1 << 20):
    g = lambda f, s: bits >> idx[f, s] & 1
    good_ = True
    for s in S:
        x, y = s
        if g("a", s) != int((x + x) % 2 == y) or g("b", s) != int((x * y) % 2 == x) or g("o", s) != (g("a", s) | g("b", s)) \
                or g("i", s) != ((1 - g("o", s)) | g("a", s)) or g("q", s) != (g("i", (0, y)) & g("i", (1, y))):
            good_ = False
            break
    ok_count += good_
out("J05", ok_count == 1, f"solutions of the clauses among 1048576 relations: {ok_count}")


# J06 the '= only' case for the two-place form of the axiom (r08), which the first reader's K09 does not test
def binary_ok(n):
    D = range(n)
    E = [lambda a, b: False, lambda a, b: True, lambda a, b: a == b, lambda a, b: a != b]   # the class K
    pts = [(x, y, z, U) for x in D for y in D for z in D for U in range(4)]
    block = {p: (p[0] == p[1], p[1] == p[2], p[0] == p[2]) + tuple(E[p[3]](p[i], p[j]) for i in range(3) for j in range(3)) for p in pts}
    while True:                                   # coarsest partition closed under all four quantifiers
        sigs = {p: [block[p]] for p in pts}
        for k in range(4):
            fib = {}
            for p in pts:
                fib.setdefault(p[:k] + p[k + 1:], set()).add(block[p])
            for p in pts:
                sigs[p].append(frozenset(fib[p[:k] + p[k + 1:]]))
        ids = {}
        new = {p: ids.setdefault(tuple(sigs[p]), len(ids)) for p in pts}
        if len(ids) == len(set(block.values())):
            break
        block = new
    of_pair = {}
    for p in pts:
        of_pair.setdefault((p[0], p[1]), set()).add(block[p])
    # every definable predicate of x,y is a union of blocks: it must not separate two pairs of the same kind
    return all(of_pair[a] == of_pair[b] for a in of_pair for b in of_pair if (a[0] == a[1]) == (b[0] == b[1]))


out("J06", all(binary_ok(n) for n in (2, 3, 4)), "with = alone every expressible A(x,y), bound R included, has an equivalent in K (2,3,4 things)")
