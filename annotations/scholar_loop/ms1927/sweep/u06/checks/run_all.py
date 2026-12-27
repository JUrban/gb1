"""Checks for item (c)6, result line R062.  Exact arithmetic; all searches bounded."""
import os
from fractions import Fraction
from itertools import product

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def report(name, ok, what):
    print(name, 'PASS' if ok else 'FAIL', what)


# K01  subsets of {1..n} and 0/1 functions of the places 1..n are inverse to each other
ok = True
for n in range(0, 11):
    places = range(1, n + 1)
    funs = list(product((0, 1), repeat=n))
    subs = [frozenset(i for i in places if f[i - 1]) for f in funs]
    back = [tuple(1 if i in s else 0 for i in places) for s in subs]
    ok = ok and back == funs and len(set(subs)) == 2 ** n
report('K01', ok, 'subset <-> 0/1 function, all n <= 10')


def digits(x):
    """page 16 rule on x in (0,1]: digits, remainders, start of the cycle"""
    seen, ds, ms, m = {}, [], [], x
    while m not in seen:
        seen[m] = len(ds)
        ms.append(m)
        a = 0 if 2 * m <= 1 else 1
        ds.append(a)
        m = 2 * m - a
    ms.append(m)
    return ds, ms, seen[m]


# K02  invariant x = sum a_k 2^-k + M_{n+1} 2^-n, M in (0,1], a 1 in the period
ok, cases = True, 0
for q in range(1, 65):
    for p in range(1, q + 1):
        x = Fraction(p, q)
        ds, ms, s = digits(x)
        head = Fraction(0)
        for n, a in enumerate(ds, 1):
            head += Fraction(a, 2 ** n)
            ok = ok and x == head + ms[n] / 2 ** n and 0 < ms[n] <= 1
        ok = ok and 1 in ds[s:]
        cases += 1
report('K02', ok, 'digit rule on %d fractions p/q, q <= 64: invariant, no period 0' % cases)

# K03  converse: a periodic 0/1 function with a 1 in the period is the digit row of its value
ok, cases = True, 0
for i in range(0, 5):
    for j in range(1, 5):
        for pre in product((0, 1), repeat=i):
            for per in product((0, 1), repeat=j):
                if 1 not in per:
                    continue
                head = sum(Fraction(a, 2 ** k) for k, a in enumerate(pre, 1))
                block = sum(Fraction(a, 2 ** k) for k, a in enumerate(per, 1))
                x = head + block / (1 - Fraction(1, 2 ** j)) / 2 ** i
                ds, ms, s = digits(x)
                L = len(ds) - s
                got = [ds[k] if k < len(ds) else ds[s + (k - s) % L] for k in range(40)]
                want = [pre[k] if k < i else per[(k - i) % j] for k in range(40)]
                ok = ok and 0 < x <= 1 and got == want
                cases += 1
report('K03', ok, '%d periodic rows recovered from their values (40 places)' % cases)

# K04  without the restriction two different functions give one number
a = Fraction(1, 2)                                        # 1000...
b = Fraction(1, 4) / (1 - Fraction(1, 2))                 # 0111...
report('K04', a == b, 'the rows 1000... and 0111... have the same value')

# K05  the diagonal row differs from every row of a list (finite squares)
ok, cases = True, 0
for n in range(1, 5):
    for bits in product((0, 1), repeat=n * n):
        rows = [bits[n * i:n * (i + 1)] for i in range(n)]
        d = tuple(1 - rows[i][i] for i in range(n))
        ok = ok and d not in rows
        cases += 1
report('K05', ok, 'diagonal row outside the list, %d square lists' % cases)

# K06  the running text of the manuscript carries the words the argument uses
with open(os.path.join(TOP, 'units', 'n03', 'whole.md'), encoding='utf-8') as fh:
    t = ' '.join(fh.read().split())
need = ['nun kann man versuchen', 'das gesetz der funktion', 'welche 0 oder 1 ist',
        'endliches mathematisches gebilde', 'eine funktion mit werten 0, 1',
        'ausschluss der periode $0$']
report('K06', all(w in t for w in need), 'quoted phrases found in units/n03/whole.md')
