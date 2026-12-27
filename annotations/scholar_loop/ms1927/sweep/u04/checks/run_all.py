"""Finite instances of the steps of the proofs in answer.md. Exact rational arithmetic.
Instances only: the general statements rest on the written proofs."""
from fractions import Fraction as F
from itertools import product
from math import gcd

def report(name, ok, text):
    print(name, "PASS" if ok else "FAIL", text)

GRID = sorted({F(m, n) for m in range(1, 25) for n in range(1, 13)})
# sample normal sets, as membership tests on positive fractions
SETS = {
    "below 1/7": lambda q: q < F(1, 7),
    "below 1": lambda q: q < 1,
    "below 7/3": lambda q: q < F(7, 3),
    "root 2": lambda q: q * q < 2,
    "root 30": lambda q: q * q < 30,
}

# K01 axiom 7 in the model: the set below m/n is a proper part of S iff m/n is in S
ok = True
for S in SETS.values():
    for r in GRID:
        inS = S(r)
        below_subset = all(S(p) for p in GRID if p < r)
        proper = below_subset and any(S(s) and not s < r for s in GRID)
        if inS:
            # r itself witnesses properness (downward closure gives the inclusion)
            ok &= proper
        else:
            ok &= not proper
report("K01", ok, "model of axiom 7: (m/n)<S iff (m,n) in S, 5 sets on a grid")

# K02 axiom 6 in the model: a fraction a/b outside S gives S inside the set below a+1, properly
ok = True
for S in SETS.values():
    out = [q for q in GRID if not S(q)]
    ok &= bool(out)
    for r in out[:40]:
        k = r.numerator + 1
        ok &= all(p < k for p in GRID if S(p)) and r < k and not S(r)
report("K02", ok, "model of axiom 6: a whole number exceeds S")

# K03 the sequence built from an enumeration of the pairs
def pairs():
    s = 2
    while True:
        for m in range(1, s):
            yield F(m, s - m)
        s += 1

def first(pred, limit=200000):
    for i, q in enumerate(pairs()):
        if pred(q):
            return q
        if i > limit:
            raise RuntimeError("search bound")

def build(S, K):
    enum = pairs()
    e = [next(enum) for _ in range(K)]
    q = [first(S)]
    for k in range(K):
        low = max(q[-1], e[k]) if S(e[k]) else q[-1]
        q.append(first(lambda x: S(x) and x > low))
    return e, q

ok = True
for name in ("below 1", "below 7/3", "root 2", "below 1/7"):
    S = SETS[name]
    e, q = build(S, 6)
    ok &= all(a < b for a, b in zip(q, q[1:]))
    ok &= all(S(a) for a in q)
    ok &= all(q[k + 1] > e[k] for k in range(len(e)) if S(e[k]))
report("K03", ok, "constructed sequence increases, lies in S, passes the k-th pair of S")

# K04 the two conditions on f, g cannot be dropped
const = [F(1, 2)] * 20
in_constant = lambda p: any(p < x for x in const)
ok = in_constant(F(1, 3)) and not in_constant(F(1, 2))      # term not in its own set
unb = [F(k, 1) for k in range(1, 40)]
ok &= all(any(p < x for x in unb) for p in GRID)            # every pair: not a normal set
report("K04", ok, "constant sequence: term not in the set; unbounded sequence: all grid pairs")

# K05 two sequences, one real
a = [1 - F(1, k + 1) for k in range(1, 100)]
b = [1 - F(1, 2 ** k) for k in range(1, 7)]
ok = a != b and all(any(x < y for y in a) for x in b) and all(any(x < y for y in b) for x in a[:50])
report("K05", ok, "different sequences exceed one another: same real")

# K06 digits j_n - g*j_(n-1) from the greatest multiple of g^-n below M
def jn(M, g, n):
    x = M * g ** n
    return -((-x.numerator) // x.denominator) - 1     # greatest whole number < x

vals = [F(p, q) for q in range(1, 41) for p in range(1, 3 * q + 1) if gcd(p, q) == 1]
ok = True
for g in (2, 10):
    for M in vals:
        for n in range(1, 13):
            a_n = jn(M, g, n) - g * jn(M, g, n - 1)
            d = F(jn(M, g, n), g ** n)
            ok &= 0 <= a_n <= g - 1 and d < M <= d + F(1, g ** n)
report("K06", ok, f"digits in range and d_n<M<=d_n+g^-n, bases 2 and 10, {len(vals)} fractions")

# K07 the page's recursion g*M_n = a_n + M_(n+1) gives the same digits
ok = True
for g in (2, 10):
    for M in vals:
        a0 = jn(M, 1, 0)
        Mn = M - a0
        for n in range(1, 13):
            an = jn(g * Mn, 1, 0)
            ok &= 0 < Mn <= 1 and an == jn(M, g, n) - g * jn(M, g, n - 1)
            Mn = g * Mn - an
report("K07", ok, "page recursion equals the greatest-multiple digits, rest in (0,1]")

# K08 the row of the value is the row one started from (eventually periodic rows)
def value(a0, pre, per, g):
    v = F(a0)
    for i, d in enumerate(pre, 1):
        v += F(d, g ** i)
    block = 0
    for d in per:
        block = block * g + d
    return v + F(block, (g ** len(per) - 1) * g ** len(pre))

ok = True
count = 0
for g, maxpre, maxper in ((2, 4, 4), (10, 1, 2)):
    for a0 in range(3):
        for lp, lq in product(range(maxpre + 1), range(1, maxper + 1)):
            for pre in product(range(g), repeat=lp):
                for per in product(range(g), repeat=lq):
                    if not any(per):
                        continue
                    M = value(a0, pre, per, g)
                    row = [pre[i] if i < lp else per[(i - lp) % lq] for i in range(10)]
                    got = [jn(M, g, n) - g * jn(M, g, n - 1) for n in range(1, 11)]
                    ok &= got == row and jn(M, 1, 0) == a0
                    count += 1
report("K08", ok, f"digits of the value give back a0 and the row, {count} rows")

# K09 one function with digits only gives (0,1]; a0 must be carried or coded
ok = value(0, (), (9,), 10) == 1 and value(0, (), (1,), 2) == 1 and F(11) > 1
def code(a0, row):
    return [1] * a0 + [0] + row
def decode(b):
    a0 = b.index(0)
    return a0, b[a0 + 1:]
for a0 in range(8):
    for row in product(range(2), repeat=6):
        ok &= decode(code(a0, list(row))) == (a0, list(row))
report("K09", ok, "digit rows alone reach at most 1; the code 1^a0 0 row is decodable")
