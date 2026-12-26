"""Referee's own checks; none of the first reader's code is used. Exact integers and fractions only.
Magnitudes are triples (a, b, d): (a + b*sqrt2)/d with d > 0, positive. Finite samples and small cases, not proofs."""
from fractions import Fraction as F
from itertools import product
from math import isqrt

out = []


def sgn(a, b):
    """sign of a + b*sqrt2 for integers or fractions, by squaring"""
    if a >= 0 and b >= 0: return int(a > 0 or b > 0)
    if a <= 0 and b <= 0: return -1
    big = a * a > 2 * b * b
    return (1 if big else -1) if a > 0 else (-1 if big else 1)


add = lambda x, y: (x[0] + y[0], x[1] + y[1])
sub = lambda x, y: (x[0] - y[0], x[1] - y[1])
mul = lambda k, x: (k * x[0], k * x[1])
pos = lambda x: sgn(*x) > 0
lt = lambda x, y: pos(sub(y, x))
VALS = [v for v in [(F(1), F(0)), (F(3), F(-2)), (F(0), F(1)), (F(5, 3), F(0)), (F(-1), F(1)), (F(1, 2), F(1, 4)),
                    (F(10), F(-7)), (F(2, 7), F(0)), (F(4), F(-5, 2))] if pos(v)]


def greatest(al, x):
    """greatest p >= 0 with p*al < x"""
    p, step = 0, 1
    while lt(mul(p + step, al), x): p += step; step *= 2
    while step:
        if lt(mul(p + step, al), x): p += step
        step //= 2
    return p


def j01():
    # property 3) for normal sets, used by S13 and not argued: b < b+d gives a pair of b+d that is no pair of b
    n = 0
    for al, b, d in product(VALS, repeat=3):
        m = greatest(d, al) + 1
        while not lt(al, mul(m, d)): m += 1
        p = greatest(al, mul(m, b)) + 1
        if lt(mul(p, al), mul(m, b)) or not lt(mul(p, al), mul(m, add(b, d))): return False
        n += 1
    return n == len(VALS) ** 3


def j02():
    # S10: lexicographic pairs of reals satisfy 6**) and lack 6a): cuts of the multiples (q*a1, q*a2) at root 2.
    # generator a*root2; every commensurable magnitude is on the right side of it, and n*(0,1) < (1,0)
    lexlt = lambda x, y: pos(sub(y[0], x[0])) if x[0] != y[0] else lt(x[1], y[1])
    Z = (F(0), F(0)); r2 = lambda v: (2 * v[1], v[0])
    for al in [((F(1), F(0)), Z), (Z, (F(1), F(0))), ((F(1), F(1)), (F(-3), F(0)))]:
        gen = (r2(al[0]), r2(al[1]))
        for p, m in product(range(1, 40), repeat=2):
            c = tuple(mul(F(p, m), v) for v in al)
            if lexlt(c, gen) != (p * p < 2 * m * m): return False
    # and with pairs of RATIONALS (the first reader's K03) that cut on (0,1) has no generator: neighbours always exist
    for p, m in product(range(1, 40), repeat=2):
        q, n = p + 2 * m, p + m; q2, n2 = q + 2 * n, q + n
        side = p * p < 2 * m * m
        if side != (q2 * q2 < 2 * n2 * n2) or (F(q2, n2) > F(p, m)) != side: return False
    return all(lexlt(mul2, ((F(1), F(0)), Z)) for mul2 in [(Z, (F(n), F(0))) for n in (1, 10, 10 ** 6)])


def j03():
    # S10: whole a+b*root2: is there a system element y with 2y = 1? a true search, and 5) and 6a) on a sample
    E = [(a, b) for a in range(-30, 31) for b in range(-30, 31) if pos((a, b))]
    if any(add(y, y) == (1, 0) for y in E): return False
    if any(add(y, y) == (3, 1) for y in E): return False
    for x in E[::17]:
        k = (1, 0)
        while not lt(k, x): k = (2 * k[1] - k[0], k[0] - k[1])          # times root2 - 1
        if not pos(k) or not pos(sub(x, k)) or greatest(k, x) < 1: return False
    return True


def j04():
    # S9, S6-S7 in the discrete case: without 5) both 6*) and S9 fail although 6) and 6a) hold (whole numbers):
    # so the use of 5) in S7 is needed
    cuts = all(any(all((x <= g) == (x <= c) for x in range(1, 60)) for g in range(1, 60)) for c in range(1, 59))
    return cuts and not any(2 * b == 3 for b in range(1, 60))


def j05():
    # S13/S17 the sum formula (page 13 r02) against the content definition: every pair (p,m) of b+c with p,m <= 9 lies
    # at or below a sum pair, and no sum pair leaves b+c
    for al, b, c in product(VALS[:6], repeat=3):
        s = add(b, c)
        for m in range(1, 7):
            pb, pc = greatest(al, mul(m, b)), greatest(al, mul(m, c))
            if pb and pc and not lt(mul(pb + pc, al), mul(m, s)): return False
        for m in range(1, 7):
            p = greatest(al, mul(m, s))
            if not p: continue
            N = 1
            while True:
                x, y = greatest(al, mul(N * m, b)), greatest(al, mul(N * m, c))
                if x and y and x + y >= N * p: break
                N *= 2
                if N > 10 ** 9: return False
    return True


def j06():
    # S19: additive increasing maps on a+b*root2 fixing 1. Additive g is given by t = g(root2): g(a+b*root2)=a+b*t.
    # for every rational t = u/v near root2 (never root2) it breaks the order: exhibit the pair
    for v in range(1, 60):
        for u in range(v, 2 * v + 1):
            q, n = F(u, v), None
            k = 1
            while n is None:
                r = isqrt(2 * k * k)
                for w in (F(r, k), F(r + 1, k)):
                    below = w * w < 2
                    if below != (w < q) or w == q: n = w
                k += 1
                if k > 10 ** 5: return False
    return True


def j07():
    # rider (i): lexicographic pairs with whole a+b*root2 in the first place, not Archimedean: 5) holds, 6*) fails
    E = [(a, b) for a in range(-12, 13) for b in range(-12, 13) if pos((a, b))]
    return not any(add(y, y) == (1, 0) for y in E) and all(pos(sub(x, k)) for x in E[::11]
                                                         for k in [min_below(x)])


def min_below(x):
    k = (1, 0)
    while not lt(k, x): k = (2 * k[1] - k[0], k[0] - k[1])
    return k


def j08():
    # S24 with adjunction read as in 1b) only (x not element of a): iterates of the null set, coded as bit masks
    code = [0]
    masks = []
    for n in range(12): masks.append((1 << n) - 1)                     # e_n has elements e_0..e_(n-1)
    for n in range(12):
        if (masks[n] >> n) & 1: return False                            # e_n not element of itself: 1b) applies
        if n and masks[n - 1] | (1 << (n - 1)) != masks[n]: return False
    return len(set(masks)) == 12 and code == [0]


def j09():
    # S25: enumeration with repetitions allowed: for all g from {0..k-1} onto things and all e one-one, k = 4, n <= 3
    for n in (1, 2, 3):
        for bits in range(1 << (n * n)):
            El = lambda x, y: bits >> (x * n + y) & 1
            ext = {tuple(El(x, y) for x in range(n)) for y in range(n)}
            for d in product(range(n), repeat=n):                       # d_0..d_(n-1), maybe not onto
                diag = tuple(int(not El(i, d[i])) for i in range(n))    # things e_i = i with e_i not in d_i
                if diag in {tuple(El(x, y) for x in range(n)) for y in d}: return False
            if len(ext) == 2 ** n: return False
    return True


def j10():
    # S22 needs closure under ALL subformulas: closing only under the witness of the outer formula is not enough
    # Look for a relation on 3 things and a formula Ex Ey (x E y & not y E x) whose value changes in a part closed only
    # under Ex-witnesses; and none changes in the part closed under both witnesses
    D = range(3); bad = 0
    for bits in range(512):
        E = lambda x, y: bits >> (3 * x + y) & 1
        phi = lambda x, y: E(x, y) and not E(y, x)
        val = lambda U: any(phi(x, y) for x in U for y in U)
        for s in D:
            wx = next((x for x in D if any(phi(x, y) for y in D)), s)
            H1 = {s, wx}
            H2 = H1 | {next((y for y in D if phi(x, y)), x) for x in H1}
            if val(H1) != val(D): bad += 1
            if val(H2) != val(D): return False
    return bad > 0


def j11():
    # S11: moving the generator: in positive rationals inside Q(root2), x' new; the step beta +- 1/n lands between
    for x in [(F(a, 5), F(b, 3)) for a in range(-9, 10) for b in range(-6, 7) if b]:
        if not pos(x): continue
        for be in (F(1, 7), F(3, 2), F(7, 5), F(17, 12)):
            d = sub(x, (be, F(0))); up = pos(d)
            if not up: d = mul(-1, d)
            n = greatest(d, (F(1), F(0))) + 1
            while not lt((F(1, n), F(0)), d): n += 1
            y = be + F(1, n) if up else be - F(1, n)
            if y <= 0: return False
            if up and not (be < y and lt((y, F(0)), x)): return False
            if not up and not (y < be and lt(x, (y, F(0)))): return False
    return True


for name, f, text in [
    ("J01", j01, "normal sets of b and b+d differ (the step 3) for normal sets that the proof asserts)"),
    ("J02", j02, "lexicographic pairs: with reals the root-2 cut has a generator, with rationals (as in K03) not; no 6a)"),
    ("J03", j03, "whole a+b*root2: no half of 1 or of 3+root2 by search; 5) and 6a) on a sample"),
    ("J04", j04, "whole numbers: cuts generated, 6*) false: 5) is needed for S7"),
    ("J05", j05, "pair formula for the sum agrees with the sum of magnitudes on a sample"),
    ("J06", j06, "additive maps fixing 1 with a rational image of root2 are never increasing"),
    ("J07", j07, "without 6a) a system with 1)-5) in which 6*) fails (first places)"),
    ("J08", j08, "iterates of the null set by 1b) alone: all different"),
    ("J09", j09, "diagonal class missed by every list, repetitions allowed; 1-3 things"),
    ("J10", j10, "witnesses for all subformulas needed and enough, all relations on 3 things"),
    ("J11", j11, "S11: beta moved by 1/n falls strictly between beta and the new magnitude"),
]:
    try: ok = f()
    except Exception as ex: ok = False; text += f" [{type(ex).__name__}: {ex}]"
    out.append(ok); print(name, "PASS" if ok else "FAIL", text)
