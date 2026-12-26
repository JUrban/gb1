"""Referee's own checks for R249 (page 107). No code of the first reader is used."""
import itertools

N = 0
def out(ok, txt):
    global N
    N += 1
    print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {txt}")

def less(x, y): return y[1] * x[0] < y[0] * x[1]
def same(x, y): return y[1] * x[0] == y[0] * x[1]
def add(x, y): return (y[1] * x[0] + y[0] * x[1], x[1] * y[1])
def mul(x, y): return (x[0] * y[0], x[1] * y[1])
fr = lambda k: [(m, n) for m in range(1, k + 1) for n in range(1, k + 1)]

# J01 order laws, all triples of fractions with members 1..6
A = fr(6); bad = 0
for x in A:
    bad += not same(x, x) or not less(x, (x[0] + 1, 1))
    bad += less((x[0], 1), (x[1], 1)) != (x[0] < x[1])
    bad += same((x[0], 1), (x[1], 1)) != (x[0] == x[1])
    for y in A:
        bad += same(x, y) != same(y, x)
        bad += [less(x, y), same(x, y), less(y, x)].count(True) != 1
        if less(x, y):
            med = (x[0] + y[0], x[1] + y[1])
            bad += not (less(x, med) and less(med, y))
        for z in A:
            if same(x, y) and same(y, z): bad += not same(x, z)
            if less(x, y) and less(y, z): bad += not less(x, z)
            if same(x, y) and less(y, z): bad += not less(x, z)
            if less(x, y) and same(y, z): bad += not less(x, z)
out(bad == 0, f"order and equivalence laws, members 1..6: {bad} failures")

# J02 sum and product respect ~ and < in BOTH places; results are fractions; no greatest, no least
B = fr(5); bad = 0
for x in B:
    bad += not less(x, (2 * x[0], x[1])) or not less((x[0], 2 * x[1]), x)
    for z in B:
        for y in B:
            for op in (add, mul):
                bad += min(op(x, y)) < 1
                for rel in (less, same):
                    if rel(x, z):
                        bad += not rel(op(x, y), op(z, y)) or not rel(op(y, x), op(y, z))
                bad += op(x, y) != op(y, x)
out(bad == 0, f"F9, F10, F13-F16 in both arguments, members 1..5: {bad} failures")

# J03 where 'members != 0' is needed
def nontrans(P): return sum(same(x, y) and same(y, z) and not same(x, z) for x in P for y in P for z in P)
both = [(m, n) for m in range(4) for n in range(4)]
numzero = [(m, n) for m in range(4) for n in range(1, 4)]
out(nontrans(both) > 0 and nontrans(numzero) == 0 and not any(less(y, (0, 1)) for y in numzero),
    "~ fails to be transitive only through (0,0)-like pairs; numerator 0 keeps transitivity but gives a least fraction")

# J04 Z(x) on the sets 0,(0),((0)),...: intersection of closed sets containing x, universe of 9 numerals
def num(k):
    x = frozenset()
    for _ in range(k): x = frozenset([x])
    return x
W = [num(i) for i in range(9)]
closed = []
for bits in range(1 << 9):
    M = frozenset(W[i] for i in range(9) if bits >> i & 1)
    if all(e in M for y in M for e in y): closed.append(M)
Zs = [frozenset.intersection(*[M for M in closed if W[b] in M]) for b in range(9)]
out(all(Zs[b] == frozenset(W[:b + 1]) for b in range(9)) and all(W[i] != W[j] for i in range(9) for j in range(i)),
    f"Z(b) = first b+1 numerals for b<9 ({len(closed)} closed sets)")

# J05 the nine equations do NOT give induction: the numbers plus one extra two-way chain
# elements ('n',k) k>=0, ('z',k) k any integer
def S(x): return (x[0], x[1] + 1)
zero = ('n', 0)
def plus(a, b):
    if b[0] == 'n':
        return (a[0], a[1] + b[1])
    # a + z_k := z_(k+1+a') : any choice with a+S b = S(a+b) will do
    return ('z', b[1] + 1 + a[1])
def le(a, b):
    if b[0] == 'n': return a[0] == 'n' and a[1] <= b[1]
    return a[0] == 'z' and a[1] <= b[1]
dom = [('n', k) for k in range(6)] + [('z', k) for k in range(-6, 7)]
# product on the chain: a fixed definition per a, by a.z_k = z_(k*c), with plus(z_j, a) solved directly
def times(a, b):
    if b[0] == 'n':
        r = zero
        for _ in range(b[1]): r = plus(r, a)
        return r
    if a[0] == 'n': return ('z', a[1] * b[1])
    # a in the chain: u+a = z_(a'+1+u'), so a.z_k := the k-th iterate of u -> u+a from z_0
    u = 0
    if b[1] >= 0:
        for _ in range(b[1]): u = a[1] + 1 + u
    else:
        for _ in range(-b[1]): u = u - a[1] - 1
    return ('z', u)
ax = all(S(a) != zero for a in dom)
ax &= all((S(a) != S(b)) or a == b for a in dom for b in dom)
ax &= all(plus(a, zero) == a and times(a, zero) == zero for a in dom)
ax &= all(plus(a, S(n)) == S(plus(a, n)) for a in dom for n in dom)
ax &= all(times(a, S(n)) == plus(times(a, n), a) for a in dom for n in dom)
ax &= all(le(a, zero) == (a == zero) for a in dom)
ax &= all(le(a, S(b)) == (le(a, b) or a == S(b)) for a in dom for b in dom)
out(ax and plus(zero, ('z', 0)) != ('z', 0),
    "model of the nine equations (window) in which 0+n=n is false: induction is a further premise")

# J06 cuts: below u, and the irrational cut m*m<2n*n; (3), (4) with witness, inclusion iff <= (C2-C4) on samples
G = fr(12)
cuts = {u: (lambda x, u=u: less(x, u)) for u in fr(4)}
cuts['r2'] = lambda x: x[0] * x[0] < 2 * x[1] * x[1]
bad = 0
for k, c in cuts.items():
    inside = [x for x in G if c(x)]
    bad += not inside or len(inside) == len(G)
    for x in inside:
        bad += any(less(y, x) and not c(y) for y in G)
        if k == 'r2':
            y = (3 * x[0] + 4 * x[1], 2 * x[0] + 3 * x[1])
        else:
            y = (x[0] + k[0], x[1] + k[1])
        bad += not (c(y) and less(x, y))
    for d in cuts.values():
        a = {x for x in G if c(x)}; b = {x for x in G if d(x)}
        bad += not (a <= b or b <= a)
for u in fr(4):
    for v in fr(4):
        bad += (less(u, v) or same(u, v)) != all(cuts[v](x) for x in G if cuts[u](x))
out(bad == 0, f"cuts below u and below root 2, C2-C4 on fractions 1..12: {bad} failures")

# J07 C6: each of four sets misses exactly one property (members 1..8, witnesses for (4) may be larger)
def props(c, wit):
    ins = [x for x in G8 if c(x)]
    p1 = bool(ins)
    p2 = len(ins) < len(G8)
    p3 = not any(less(y, x) and not c(y) for x in ins for y in G8)
    p4 = all(c(wit(x)) and less(x, wit(x)) for x in ins)
    return [p1, p2, p3, p4]
G8 = fr(8)
ex = [props(lambda x: False, lambda x: x),
      props(lambda x: True, lambda x: (2 * x[0], x[1])),
      props(lambda x: less((1, 1), x) and less(x, (2, 1)), lambda x: (x[0] + 2, x[1] + 1)),
      props(lambda x: not less((1, 1), x), lambda x: (x[0] + 1, x[1] + 1))]
out(all(ex[i] == [j != i for j in range(4)] for i in range(4)),
    "C6: empty, all, between 1 and 2, up to 1 each miss exactly one property")
