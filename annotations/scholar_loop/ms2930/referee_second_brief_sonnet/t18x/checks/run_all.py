"""Referee's own checks of R249. No code of the first reader is used."""
from fractions import Fraction as Q
from itertools import product

N = [0]
def out(ok, txt):
    N[0] += 1
    print(f"J{N[0]:02d} {'PASS' if ok else 'FAIL'} {txt}")

# J01: numbers as the sets 0,(0),((0)),...; Z(b) as the closure; sum and product by recursion on them
S = lambda x: frozenset([x])
W = [frozenset()]
for i in range(80):
    W.append(S(W[-1]))
val = {w: i for i, w in enumerate(W)}
def Z(b):
    seen, todo = {b}, [b]
    while todo:
        for e in todo.pop():
            if e not in seen:
                seen.add(e)
                todo.append(e)
    return seen
def rec(a, g, n):
    f = {W[0]: a}
    for y in sorted(Z(n), key=val.get):
        if S(y) in Z(n):
            f[S(y)] = g(f[y])
    return f[n]
add = lambda a, n: rec(a, S, n)
mul = lambda b, n: rec(W[0], lambda y: add(y, b), n)
ok = all((W[a] in Z(W[b])) == (a <= b) for a in range(12) for b in range(12))
ok &= all(add(W[a], W[b]) == W[a + b] and mul(W[a], W[b]) == W[a * b] for a in range(8) for b in range(8))
out(ok, "on the sets 0,(0),..: a in Z(b) iff a<=b (<12); sum and product by recursion agree (<8)")

# fractions by the page's definitions only
R = range(1, 9)
P = list(product(R, R))
lt = lambda x, y: y[1] * x[0] < y[0] * x[1]
eq = lambda x, y: y[1] * x[0] == y[0] * x[1]
ok = all(eq(x, x) for x in P)
for x in P:
    for y in P:
        ok &= eq(x, y) == eq(y, x)
        ok &= [lt(x, y), eq(x, y), lt(y, x)].count(True) == 1
        for z in P:
            if eq(x, y) and eq(y, z):
                ok &= eq(x, z)
            if (lt(x, y) or eq(x, y)) and (lt(y, z) or eq(y, z)) and (lt(x, y) or lt(y, z)):
                ok &= lt(x, z)
out(ok, "components 1..8, all triples: ~ equivalence, < transitive and compatible with ~, trichotomy")

sm = lambda x, y: (y[1] * x[0] + y[0] * x[1], x[1] * y[1])
pr = lambda x, y: (x[0] * y[0], x[1] * y[1])
ok = True
for x in P:
    ok &= lt(x, (x[0] + x[0], x[1])) and lt((x[0], 2 * x[1]), x) and lt(x, (x[0] + 1, 1))
    for y in P:
        if lt(x, y):
            med = (x[0] + y[0], x[1] + y[1])
            ok &= lt(x, med) and lt(med, y)
        for op in (sm, pr):
            ok &= min(op(x, y)) > 0 and eq(op(x, y), op(y, x))
P4 = list(product(range(1, 6), range(1, 6)))
for x, y, z in product(P4, repeat=3):
    for op in (sm, pr):
        if eq(x, y):
            ok &= eq(op(x, z), op(y, z)) and eq(op(z, x), op(z, y))
        if lt(x, y):
            ok &= lt(op(x, z), op(y, z)) and lt(op(z, x), op(z, y))
out(ok, "mediant, no ends, (Sm,1); sum and product closed (not in proof), congruent and monotone in both places")

E3 = not eq((1, 1), (2, 1)) and eq((1, 1), (0, 0)) and eq((0, 0), (2, 1))
T = list(product(range(0, 7), range(1, 7)))
trans = all(eq(x, z) for x, y, z in product(T, repeat=3) if eq(x, y) and eq(y, z))
out(E3 and trans, "F17 holds; with numerator 0 but denominator != 0 ~ stays transitive (only (0,0) does the harm)")

# J05: step C1 as written cites F5 and property (3) only
B = list(product(range(1, 15), range(1, 15)))
inC = lambda x: Q(*x) < 1 or x == (1, 1)
p3 = all(inC(x) for y in B if inC(y) for x in B if lt(x, y))
p12 = inC((1, 1)) and not inC((2, 1))
out(p3 and p12 and eq((2, 2), (1, 1)) and not inC((2, 2)),
    "counterexample to C1 from (3) alone: {x<1} and (1,1) has (1),(2),(3), holds (1,1), not (2,2); (4) is needed")

# J06: step C3 cites F4, F8, F10 only: the relation 'every x below every y' satisfies all three
small = list(product(range(1, 4), range(1, 4)))
al = lambda x, y: True
f4 = all(al(x, z) for x, y, z in product(small, repeat=3) if al(x, y) and al(y, z))
f8 = all(al(x, (x[0] + y[0], x[1] + y[1])) and al((x[0] + y[0], x[1] + y[1]), y) for x, y in product(small, small))
f10 = all(al((x[0], 2 * x[1]), x) for x in small)
notall_fails = all(al(x, (1, 1)) for x in small)
out(f4 and f8 and f10 and notall_fails, "F4,F8,F10 do not give 'not all' in C3: irreflexivity (F7) is also needed")

# J07: C4 against a large box
big = list(product(range(1, 41), range(1, 41)))
sel = list(product(range(1, 7), range(1, 7)))
below = {u: frozenset(x for x in big if lt(x, u)) for u in sel}
out(all((below[u] <= below[v]) == (lt(u, v) or eq(u, v)) for u in sel for v in sel),
    "C4: cut below u part of cut below v iff u<v or u~v (u,v in 1..6, members in 1..40)")

# J08: sample cuts (rational and square-root bounds): C1, C2 on a box
cuts = [(lambda x, t=Q(a, b): Q(*x) < t) for a in range(1, 6) for b in range(1, 6)]
cuts += [(lambda x, k=k: Q(*x) ** 2 < k) for k in (2, 3, 5, 7)]
box = list(product(range(1, 16), range(1, 16)))
ext = [frozenset(x for x in box if c(x)) for c in cuts]
ok = all(a <= b or b <= a for a in ext for b in ext)
ok &= all(y in a for a in ext for x in a for y in box if eq(x, y) or lt(y, x))
out(ok, f"{len(ext)} sample cuts: comparable, closed under ~ and downward (a sample, not a proof)")

# J09: the four one-property-missing sets
one, two = (1, 1), (2, 1)
empty = []
alls = box
mid = [x for x in box if lt(one, x) and lt(x, two)]
upto = [x for x in box if not lt(one, x)]
def props(c, above):
    s = set(c)
    return (bool(s), len(s) < len(box),
            all(x in s for y in s for x in box if lt(x, y)),
            all(above(y) for y in s))
med = lambda y, t: (y[0] + t[0], y[1] + t[1])
r = [props(empty, lambda y: True),
     props(alls, lambda y: lt(y, (2 * y[0], y[1]))),
     props(mid, lambda y: lt(y, med(y, two)) and lt(one, med(y, two)) and lt(med(y, two), two)),
     props(upto, lambda y: (lt(y, one) and lt(y, med(y, one)) and lt(med(y, one), one)) if not eq(y, one)
           else any(lt(y, z) and not lt(one, z) for z in box))]
out(all(r[i] == tuple(j != i for j in range(4)) for i in range(4)),
    "C6: empty, all, between 1 and 2, up to 1 each miss exactly the one property (witnesses by mediant)")
print(f"-- {N[0]} checks")
