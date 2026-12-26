"""Referee's own checks for R249. Uses none of the first reader's code."""
import itertools, functools
from fractions import Fraction as Q

N = [0]
def out(ok, txt):
    N[0] += 1
    print(f"J{N[0]:02d} {'PASS' if ok else 'FAIL'} {txt}")

# ---- numbers as sets 0, (0), ((0)), ... ; order, sum, product only from the definitions of the page
num = [frozenset()]
for _ in range(400):
    num.append(frozenset([num[-1]]))
idx = {x: i for i, x in enumerate(num[:40])}
S = lambda x: frozenset([x])

def Z(b):
    """least set containing b and closed under elements"""
    seen, todo = {b}, [b]
    while todo:
        for e in todo.pop():
            if e not in seen:
                seen.add(e); todo.append(e)
    return seen

M = 12
ok = Z(num[0]) == {num[0]}
ok &= all(Z(S(num[b])) == Z(num[b]) | {S(num[b])} and S(num[b]) not in Z(num[b]) for b in range(M))
ok &= all(S(num[a]) != num[0] for a in range(M)) and len({S(num[a]) for a in range(M)}) == M
out(ok, "sets: Z(0)={0}, Z(Sb)=Z(b)+{Sb}, Sb not in Z(b), S one-one and never 0 (b<12)")

@functools.lru_cache(None)
def add(a, n):           # a+0=a, a+(n) = (a+n)
    if n == 0:
        return a
    return add(a, n - 1) + 1
@functools.lru_cache(None)
def mul(b, n):           # b.0=0, b.(n) = b.n + b
    if n == 0:
        return 0
    return add(mul(b, n - 1), b)
le = lambda a, b: num[a] in Z(num[b])
lt = lambda a, b: le(a, b) and a != b

# ---- fractions, exhaustive for members 1..5 (order from membership in Z)
R = range(1, 6)
F = list(itertools.product(R, R))
L = {(x, y): lt(mul(y[1], x[0]), mul(y[0], x[1])) for x in F for y in F}
E = {(x, y): mul(y[1], x[0]) == mul(y[0], x[1]) for x in F for y in F}
ok = all(E[x, x] for x in F) and all(E[x, y] == E[y, x] for x in F for y in F)
tr = True
for x, y, z in itertools.product(F, F, F):
    if E[x, y] and E[y, z]: tr &= E[x, z]
    if L[x, y] and L[y, z]: tr &= L[x, z]
    if E[x, y] and L[y, z]: tr &= L[x, z]
    if L[x, y] and E[y, z]: tr &= L[x, z]
out(ok and tr, "F1-F6: ~ an equivalence, < transitive and invariant (all fractions with members 1..5)")
out(all(L[x, y] + E[x, y] + L[y, x] == 1 for x in F for y in F), "F7: exactly one of x<y, x~y, y<x")
med = lambda x, y: (x[0] + y[0], x[1] + y[1])
less = lambda x, y: y[1] * x[0] < y[0] * x[1]
eqv = lambda x, y: y[1] * x[0] == y[0] * x[1]
ok = all(less(x, med(x, y)) and less(med(x, y), y) for x in F for y in F if L[x, y])
ok &= all(less(x, (2 * x[0], x[1])) and less((x[0], 2 * x[1]), x) and less(x, (x[0] + 1, 1)) for x in F)
out(ok, "F8-F11: mediant between, no greatest, no least, (m,n)<(Sm,1)")
ssum = lambda x, y: (y[1] * x[0] + y[0] * x[1], x[1] * y[1])
prod = lambda x, y: (x[0] * y[0], x[1] * y[1])
ok = True
for x, y, z in itertools.product(F, F, F):
    for op in (ssum, prod):
        ok &= min(op(x, z) + op(z, x)) > 0                 # closure, not stated in answer.md
        if E[x, y]: ok &= eqv(op(x, z), op(y, z)) and eqv(op(z, x), op(z, y))
        if L[x, y]: ok &= less(op(x, z), op(y, z)) and less(op(z, x), op(z, y))
out(ok, "F13-F16 in BOTH arguments, and sum and product have members != 0")

# ---- cuts: the sets {x<t}, {x<=t} on the rationals p/q, p,q<=12; thresholds rational or sqrt(k)
grid = sorted({Q(p, q) for p in range(1, 13) for q in range(1, 13)})
ts = [(Q(t) ** 2, t) for t in (Q(1, 3), Q(1, 2), 1, Q(3, 2), 2, 5)] + [(Q(2), None), (Q(3), None), (Q(7), None)]
sets = [frozenset(x for x in grid if x * x < s) for s, _ in ts]
out(all(a <= b or b <= a for a in sets for b in sets), "C2: the sets {x<t} are comparable by inclusion (sample of 9 cuts)")
ok = all(all(y in c for x in c for y in grid if y < x) for c in sets)
for r in range(1, 4):
    for fam in itertools.combinations(range(len(ts)), r):
        u = frozenset().union(*[sets[i] for i in fam])
        ok &= u == sets[max(fam, key=lambda i: ts[i][0])]
out(ok, "C5: union of a finite family is the cut of the largest threshold (sample)")
# witnesses of C6, with explicit larger/smaller members
S3 = [x for x in grid if 1 < x < 2]
ok = all(1 < (x + 2) / 2 < 2 and (x + 2) / 2 > x for x in S3) and Q(1) not in S3 and Q(3, 2) in S3
ok &= Q(1) <= 1 and not any(y > 1 and y <= 1 for y in grid)      # set of x<=1: 1 is greatest
out(ok, "C6: (1,2) lacks only downward closure; x<=1 has a greatest member")

# ---- induction is needed: a model of the nine equations where 0+w != w+0
A, B = "A", "B"                       # two extra things with S x = x
std = range(0, 7)
dom = list(std) + [A, B]
suc = lambda x: x if x in (A, B) else x + 1
@functools.lru_cache(None)
def p(a, n):
    if n == A: return B
    if n == B: return A
    if n == 0: return a
    return suc(p(a, n - 1))
@functools.lru_cache(None)
def t(b, n):
    if n in (A, B):
        if b in (A, B): return B if b == A else A
        return A
    if n == 0: return 0
    return p(t(b, n - 1), b)
def leq(a, b):
    if b in (A, B): return a == b or a not in (A, B)
    return a not in (A, B) and a <= b
ok = all(suc(a) != 0 for a in dom)
ok &= len({suc(a) for a in (list(range(6)) + [A, B])}) == 8
for a in dom:
    ok &= p(a, 0) == a and t(a, 0) == 0 and (leq(a, 0) == (a == 0))
    for n in list(range(6)) + [A, B]:
        ok &= p(a, suc(n)) == suc(p(a, n)) and t(a, suc(n)) == p(t(a, n), a)
        ok &= leq(a, suc(n)) == (leq(a, n) or a == suc(n))
out(ok and p(0, A) != p(A, 0), "the nine equations (< taken as defined) hold in N+{A,B} (tested on 0..5, A, B) and 0+A != A+0: induction is needed")
