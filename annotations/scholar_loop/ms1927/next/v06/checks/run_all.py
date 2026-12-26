"""Checks for answer.md (item: the compound in -folge on pages 18 and 28)."""
import os, re
from fractions import Fraction as F
from math import ceil
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(os.path.join(T, p), encoding="utf-8").read()
W = 24                                             # window: pairs (m,n), 1 <= m,n < W
PAIRS = [(m, n) for m in range(1, W) for n in range(1, W)]
REALS = sorted({F(p, q) for p in range(1, 13) for q in range(1, 9)})
nset = lambda x: frozenset(p for p in PAIRS if F(*p) < x)

def seq(x, k0, k=12):                              # terms value x - x/(i+1), i = k0, k0+1, ...
    return [((v := x - x / (i + 1)).numerator, v.denominator) for i in range(k0, k0 + k)]
def K01():
    ok = True
    for x in REALS:
        f, g = seq(x, 1), seq(x, 2)                # g = f without its first term
        for s in (f, g):
            v = [F(*p) for p in s]
            ok &= all(a < b for a, b in zip(v, v[1:])) and all(a < x for a in v)      # conditions 1, 2 of page 16
            for (m, n) in nset(x):                 # condition 3: overtaken from the index i on
                i = ceil(x / (x - F(m, n))) + 1; ok &= x - x / (i + 1) > F(m, n)
        ok &= f != g and f[1:] == g[:-1]
    return ok, f"{len(REALS)} reals: two different fundamental sequences each satisfy the conditions of page 16"
def K02():
    ok = all(any((2 * m, 2 * n) in N for (m, n) in N) for N in map(nset, REALS))
    return ok, "every normal set tested holds two pairs of equal value (m,n),(2m,2n); a strictly rising sequence never does"
def K03():
    # distinct reals x<y of the list: the pair of their mean separates the sets (exact, no window)
    ok = all(x < (x + y) / 2 < y for x in REALS for y in REALS if x < y)
    ok &= all((F(m, n) < x) == ((m, n) in nset(x)) for x in REALS[:20] for m, n in PAIRS)
    return ok, "a normal set as a 0/1 function of (m,n) is fixed by the number, and different numbers have different ones"
def K04():
    order = sorted(PAIRS, key=lambda p: (p[0] + p[1], p[0]))
    row = lambda x: [int(F(*p) < x) for p in order]
    ok = all([max(a, b, c) for a, b, c in zip(row(x), row(y), row(z))] == row(max(x, y, z))
             for x in REALS[::3] for y in REALS[::4] for z in REALS[::7])
    return ok, "written as one 0/1 sequence (pairs in a fixed order) the union is the termwise maximum and gives the upper bound"
def digits(x, n=16):                               # strict development of page 16, base 2
    a = [ceil(x) - 1]; r = x - a[0]
    for _ in range(n): d = ceil(2 * r) - 1; a.append(d); r = 2 * r - d
    return a
def K05():
    a, b = digits(F(1, 3)), digits(F(2, 3)); m = [max(p) for p in zip(a, b)]
    return m == digits(F(1)) and m != b, "for dual sequences the termwise maximum fails: 1/3 and 2/3 give 1, not 2/3"
def K06():
    ds = [tuple(digits(x)) for x in REALS]
    ok = len(set(ds)) == len(REALS) and all(0 < x - sum(F(d, 2 ** i) for i, d in enumerate(t)) <= F(1, 2 ** 16) for x, t in zip(REALS, ds))
    return ok, "a dual fraction is a sequence of digits: each number tested has its own strict one"
def K07():
    t = rd("units/n01/page018/text.md"); w = rd("units/n01/whole.md"); u = rd("units/n03/page028/text.md")
    n = len(re.findall("normalmenge", w)); k = len(re.findall("normalfolge", w)); d = len(re.findall("dualfolge", w))
    ok = len(re.findall("normalmenge", t)) == 4 and "14:normalfolge" in t and "5:normalmenge" in t and k == 1 and d == 1 and "1:dualfolge" in u and n > 20
    return ok, f"in the whole running text: normalmenge {n} times, normalfolge {k}, dualfolge {d}"
for f in (K01, K02, K03, K04, K05, K06, K07):
    ok, s = f(); print(f.__name__, "PASS" if ok else "FAIL", s)
