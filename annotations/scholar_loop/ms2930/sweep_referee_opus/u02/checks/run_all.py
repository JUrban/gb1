"""Own checks on R287 (page 122, r11-r15). No code of the first reader is used."""
import itertools as I
from math import factorial as f

def rep(k, ok, t): print(f"J{k:02d} {'PASS' if ok else 'FAIL'} {t}")

def crossed(n, pairs, oneway=False):
    """literal second clause: for all U, V (V = complement, both non-empty) a pair leads across"""
    for U in range(1, (1 << n) - 1):
        V = ((1 << n) - 1) ^ U
        if not any((U >> x & 1 and V >> y & 1) or (not oneway and V >> x & 1 and U >> y & 1) for x, y in pairs):
            return False
    return True

def F(n, R, atmost=False):
    c = [sum(1 for (x, y) in R if x == a) for a in range(n)]
    return all(k <= 1 if atmost else k == 1 for k in c)

def rels(n):
    P = list(I.product(range(n), repeat=2))
    for b in range(1 << len(P)):
        yield [p for i, p in enumerate(P) if b >> i & 1]

def models(n, atmost=False):
    return [R for R in rels(n) if F(n, R, atmost) and F(n, [(y, x) for x, y in R], atmost) and crossed(n, R)]

def cycles(n):
    """all cycles through all things, built from the orders of the other things after 0"""
    return {tuple(sorted(zip((0,) + q, q + (0,)))) for q in I.permutations(range(1, n))}

rep(1, all({tuple(sorted(R)) for R in models(n)} == cycles(n) and len(cycles(n)) == f(n - 1) for n in range(1, 5)),
    "literal formula, every relation, n=1..4: models = the cycles built directly, (n-1)! of them")

ok2 = ok3 = ok4 = ok5 = True
for n in range(1, 7):
    C = cycles(n)
    for p in I.permutations(range(n)):
        R = tuple(enumerate(p)); full = (1 << n) - 1
        orb = set(); x = 0
        while x not in orb: orb.add(x); x = p[x]
        img = lambda U: sum(1 << p[x] for x in range(n) if U >> x & 1)
        inv = [U for U in range(full + 1) if img(U) == U]
        ok2 &= (inv == sorted({0, full})) == (len(orb) == n)
        two, one = crossed(n, R), crossed(n, R, True)
        ok3 &= two == (R in C)
        ok4 &= two == one and all(img(U) == U for U in range(full + 1) if img(U) & ~U == 0)
        if two: ok5 &= any(p[x] == x for x in range(n)) == (n == 1)
rep(2, ok2, "steps 2-4, all permutations n=1..6: only the empty and the full set invariant <=> one orbit")
rep(3, ok3, "permutations n=1..6: second clause <=> cycle through all things")
rep(4, ok4, "permutations n=1..6: one-way and two-way forms agree; a set carried into itself is carried onto itself")
rep(5, ok5, "single cycles n=1..6: a thing going into itself occurs only for n=1")

ok = True
for n in range(2, 13):
    for w in range(1, (1 << n) - 1):
        ok &= any((w >> i & 1) != (w >> i + 1 & 1) for i in range(n - 1))
rep(6, ok, "successor on the integers: every 0/1 word of length 2..12 with both classes has a crossing at neighbours")

# U = {m >= 0} on the integers, truth constant for m <= -2 and for m >= 0
U = lambda m: m >= 0
rep(7, not any(U(m) and not U(m + 1) for m in (-2, -1, 0)) and (not U(-1) and U(0)),
    "integers, U = {m >= 0}: no pair from U to V, but the pair (-1, 0) from V to U")

c = [len(models(n, True)) for n in range(1, 5)]
rep(8, c == [f(n) + f(n - 1) for n in range(1, 5)],
    f"F read as 'at most one': counts {c} = n! open chains and (n-1)! cycles")
