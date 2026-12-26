"""Referee checks.  Exact integer arithmetic; finite instances only.  Own code."""
import itertools as it, random
from fractions import Fraction as F
random.seed(7)


def out(k, ok, s):
    print(k, "PASS" if ok else "FAIL", s)


# J01 step (f): the digit recovery, exhaustive, integers scaled by 2*3^N
N = 12
W = [2 * 3 ** (N - p) for p in range(N + 1)]          # W[p] = 3^-p, scaled
sums = [[0]]
for p in range(1, N + 1):
    sums.append(sums[-1] + [s + W[p] for s in sums[-1]])  # sums[p] = sums over subsets of 1..p
ok = True
for b in range(1 << N):
    c = sum(W[p] for p in range(1, N + 1) if b >> (p - 1) & 1)
    for p in range(1, N + 1):
        has = any(2 * (q + W[p]) <= 2 * c <= 2 * q + 3 * W[p] for q in sums[p - 1])
        ok &= has == bool(b >> (p - 1) & 1)
out("J01", ok, "recovery of a set from its sum holds for all 4096 subsets of 1..12")


def recover(c):
    return {p for p in range(1, N + 1) if any(2 * (q + W[p]) <= 2 * c <= 2 * q + 3 * W[p] for q in sums[p - 1])}


# J02 step S16 with a pairing that is not onto (p = 2^a 3^b): a junk number is invisible to Tr
codes = {2 ** a * 3 ** b for a in range(4) for b in range(3) if 2 ** a * 3 ** b <= N}
T_levels = [{1, 2}, {1, 2, 3, 6}]                     # stand-ins for the T_n, all pair codes
junk = 5
c = sum(W[p] for p in T_levels[1] | {junk})
X = recover(c)
tr_holds = (X & codes) == T_levels[1]                  # Tr(X,n) reads X only at pair codes
is_some_Rn = any(c == sum(W[p] for p in T) for T in T_levels)
out("J02", junk not in codes and tr_holds and not is_some_Rn,
    "non-onto pairing: a cut that satisfies P and S as stated but is no R_n (S16 needs 'pair codes only' or an onto pairing)")


# J03 with Cantor's pairing shifted to 1,2,... every number is a pair code, so J02 cannot happen
pair = lambda a, b: (a + b) * (a + b + 1) // 2 + b + 1
vals = sorted(pair(a, b) for a in range(150) for b in range(150) if a + b < 150)
out("J03", vals == list(range(1, len(vals) + 1)), "Cantor pairing is onto an initial segment: the repair of S16 is available")

# J04 finite list {=}: the only predicates invariant under all permutations are empty and all
ok = True
for n in range(2, 7):
    inv = [b for b in range(1 << n)
           if all(sum(1 << g[i] for i in range(n) if b >> i & 1) == b for g in it.permutations(range(n)))]
    ok &= inv == [0, (1 << n) - 1]
out("J04", ok, "with = alone every definable A(x) is empty or all, so 'no finite list satisfies the axiom' (S19, uses) is false unqualified")

# J05 step S8 'V is always in K': with an arbitrary P a class can hold each member and miss a union
K = [frozenset(), frozenset({1}), frozenset({2}), frozenset({1, 2, 3})]
P = [frozenset({1}), frozenset({2})]
out("J05", frozenset().union(*P) not in K,
    "union over an arbitrary P leaves a class; S8 needs P to be written in the language (finite analogue)")


# J06 step S10: clauses up to n have one solution only because X is empty off the formulas of rank <= n
def solutions(restrict):
    forms = ["a", "~a", "~~a", "~~~a"]                 # a: atomic, true at s=0 only
    keys = [(f, s) for f in forms for s in (0, 1)]
    n = 2
    sols = 0
    for bits in it.product((False, True), repeat=len(keys)):
        Y = dict(zip(keys, bits))
        good = True
        for (f, s) in keys:
            if f.count("~") > n:
                good &= (not Y[f, s]) if restrict else True
            elif f == "a":
                good &= Y[f, s] == (s == 0)
            else:
                good &= Y[f, s] == (not Y[f[1:], s])
        sols += good
    return sols


out("J06", solutions(True) == 1 and solutions(False) == 4, "Tr has one solution with the 'only' clause, four without it")


# J07 step (h): union of the increasing cuts is the cut of the total sum (exact, over a grid of rationals)
def cut(c):
    return {(x, y) for x in range(1, 40) for y in range(1, 120) if F(x, y) < c}


ok = True
for _ in range(25):
    T = set()
    cs = []
    for _ in range(5):
        T |= {random.randint(1, 8)}
        cs.append(sum(F(1, 3 ** p) for p in T))
    ok &= set().union(*map(cut, cs)) == cut(sum(F(1, 3 ** p) for p in T)) and max(cs) <= F(1, 2)
out("J07", ok, "union of the cuts of c_n = cut of the sum over the union, below 1/2 (finite chains only)")
