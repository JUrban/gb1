"""Referee's own checks; nothing taken from proof/checks. Exact arithmetic, finite samples except where said."""
from fractions import Fraction as F
from itertools import product
from math import gcd, isqrt


def out(name, ok, text):
    print(name, "PASS" if ok else "FAIL", text)


# normal sets as membership tests: below p/q, and below the root of d/e
RAT = [F(p, q) for q in range(1, 13) for p in range(1, 3 * q + 1) if gcd(p, q) == 1]
SETS = [("r", c, lambda x, c=c: x < c) for c in RAT]
SETS += [("s", F(d, e), lambda x, c=F(d, e): x * x < c) for d in range(1, 30) for e in range(1, 5) if gcd(d, e) == 1]


def digits(S, g, n):
    """j_0..j_n by a search from 0 upwards over all j, membership only; no use of the claimed bounds."""
    js = []
    for k in range(n + 1):
        j = 0
        while S(F(j + 1, g ** k)):
            j += 1
        js.append(j)
    return js


ok, cnt = True, 0
for g, n in ((2, 6), (3, 4), (10, 2)):
    for _, _, S in SETS:
        js = digits(S, g, n)
        ok &= all(0 <= b - g * a <= g - 1 for a, b in zip(js, js[1:]))
        cnt += 1
out("J01", ok, f"j_(n+1)-g*j_n is a digit, greatest j found by membership alone ({cnt} cases, roots included)")

# all 0/1 functions on the pairs m,n<=3: closed downwards and equal on equal fractions = initial segments
P = [(m, n) for m in range(1, 4) for n in range(1, 4)]
good = set()
for v in product((0, 1), repeat=9):
    c = dict(zip(P, v))
    if all(not (c[q] and F(*p) <= F(*q)) or c[p] for p in P for q in P):
        good.add(v)
vals = sorted({F(*p) for p in P})
cuts = vals + [F(100)]
seg = {tuple(int(F(*p) < x) for p in P) for x in cuts}
out("J02", good == seg and len(good) == len(vals) + 1, f"all 512 functions on a 3x3 grid: the {len(good)} admitted ones are the traces of normal sets")

# fundamental sequences by a construction of my own (page's three conditions)
ALL = [F(m, s - m) for s in range(2, 40) for m in range(1, s)]
ok = True
for kind, c, S in SETS[::5]:
    q = [next(x for i in range(1, 1000) for x in [F(1, i)] if S(x))]
    for k in range(25):
        low = max(q[-1], ALL[k]) if S(ALL[k]) else q[-1]
        i = 1
        while not S(low + F(1, i)):
            i *= 2
        q.append(low + F(1, i))
    ok &= all(a < b for a, b in zip(q, q[1:])) and all(map(S, q))
    ok &= all(any(e < x for x in q) for e in ALL[:25] if S(e)) and all(x < 100 for x in q)
out("J03", ok, "every sampled normal set has a strictly increasing bounded sequence with the three conditions (first 25 pairs)")

# strictness: a weakly increasing bounded sequence that becomes constant misses condition 3
con = [F(1, 3), F(1, 2), F(1, 2), F(1, 2)]
hit = lambda x: any(x < y for y in con)
out("J04", not hit(F(1, 2)) and hit(F(1, 3)) and hit(F(49, 100)), "a sequence that stops growing: its last term is in no set it determines")

# no row ends in zeros: decide it completely for rationals by the cycle of rests
ok, cnt = True, 0
for g in (2, 3, 10):
    for q in range(1, 41):
        for p in range(1, 2 * q + 1):
            x = F(p, q)
            x -= -(-x.numerator // x.denominator) - 1
            seen, row = {}, []
            while x not in seen:
                seen[x] = len(row)
                a = max([a for a in range(0, 12) if a < g * x], default=0)
                row.append(a)
                x = g * x - a
                ok &= 0 < x <= 1 and a < g
            ok &= any(row[seen[x]:])
            cnt += 1
out("J05", ok, f"page's rule: rests in (0,1], the whole period is never 0 ({cnt} fractions, full cycle)")

# rows with no period at all, given by a rule: digits of the set of the row give back the row
ok, cnt = True, 0
rules = [lambda n: int(isqrt(n) ** 2 == n), lambda n: bin(n).count("1") % 2, lambda n: int(n & (n - 1) == 0),
         lambda n: n * n % 7, lambda n: isqrt(2 * n * n) % 10]
for g in (2, 10):
    for f in rules:
        for a0 in range(3):
            row = [f(n) % g for n in range(1, 61)]
            d = [F(a0)]
            for i, a in enumerate(row, 1):
                d.append(d[-1] + F(a, g ** i))
            S = lambda x: x < d[-1]            # q < d_n for some n<=60; enough for the first places
            for k in range(4 if g == 2 else 3):
                j = 0
                while S(F(j + 1, g ** k)):
                    j += 1
                ok &= j == d[k] * g ** k
            ok &= all(d[m] <= d[n] + F(1, g ** n) for n in range(0, 61, 7) for m in range(61))
            cnt += 1
out("J06", ok, f"rows without a period: j_n = g^n d_n and the tail bound, {cnt} rows")

# roots: exactly one digit continues the row, rests in (0,1]
ok, cnt = True, 0
for g in (2, 10):
    for d in range(2, 60):
        j = isqrt(d - 1)
        for n in range(1, 16):
            N = d * g ** (2 * n)
            c = [a for a in range(-3, g + 4) if (g * j + a) ** 2 < N <= (g * j + a + 1) ** 2]
            ok &= len(c) == 1 and 0 <= c[0] < g
            j = g * j + c[0]
        cnt += 1
out("J07", ok, f"roots: exactly one a with 0 < g*M_n - a <= 1, and it is a digit ({cnt} bases and radicands, 15 places)")

# the code with one 0/1 function: all words up to length 12
ok = True
seen = set()
for L in range(1, 13):
    for w in product((0, 1), repeat=L):
        if 0 in w:
            a0 = w.index(0)
            key = (L, a0, w[a0 + 1:])
            ok &= key not in seen and (1,) * a0 + (0,) + key[2] == w
            seen.add(key)
out("J08", ok, "code 1^a0 0 row: every word with a 0 up to length 12 is the code of exactly one (a0,row)")

# digit rows with a0 = 0 stay in (0,1], and every real there has a0 = 0
ok = all(0 < sum(F(a, 2 ** i) for i, a in enumerate(w, 1)) + t <= 1
         for w in product((0, 1), repeat=8) for t in (F(1, 2 ** 20), F(1, 2 ** 8)))
ok &= all((digits(S, 2, 0)[0] == 0) == (c <= 1) for _, c, S in SETS)
out("J09", ok, "a0 = 0 exactly for the reals up to 1; rows of 8 places with a non-zero tail lie in (0,1]")

# The step 'solvability is then axiom 3': another addition s*t/(s+t) on the same normal sets (by their bounds)
R = [F(p, q) for p in range(1, 7) for q in range(1, 7)]
R = sorted(set(R))
add = lambda s, t: s * t / (s + t)
laws = all(add(a, b) == add(b, a) and add(add(a, b), c) == add(a, add(b, c)) and c * add(a, b) == add(c * a, c * b)
           and add(a, b) != a for a in R for b in R for c in R)
sol = lambda m, n: F(1) / (F(1) / n - F(1) / m) if F(1) / n > F(1) / m else None     # m + X = n
three = all((sol(a, b) is None) != (sol(b, a) is None) and all(x is None or add(p, x) == r
            for p, r, x in ((a, b, sol(a, b)), (b, a, sol(b, a)))) for a in R for b in R if a != b)
fails = all(sol(a, b) is None for a in R for b in R if a < b)
out("J10", laws and three and fails, "counter-situation: 1)-5) hold, S properly inside (k), yet S+X=(k) is unsolvable; axiom 3 alone is too weak")

# the closing of that step: if (k)+X = S then a/b < k lies in S
ok = True
for a in range(1, 8):
    for b in range(1, 8):
        for x in R:
            r = (F(a, b) + a + 1) / 2                   # a member of (a+1) above a/b
            ok &= F(a, b) < r < a + 1 and r + x / 2 < a + 1 + x and F(a, b) < r + x / 2
out("J11", ok, "with the page's addition: (a+1)+X = S would put a/b into S, so S+X=(a+1) is the solvable one")
