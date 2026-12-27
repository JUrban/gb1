"""Referee's own checks for item 7 (R067, R070, R071). Uses no code of the first reader."""
from itertools import product, permutations, combinations, combinations_with_replacement
from math import gcd

N = [0]
def out(ok, text):
    N[0] += 1
    print('J%02d %s %s' % (N[0], 'PASS' if ok else 'FAIL', text))

# ---- parallels: a line is an index with a set of points (bit mask); two lines may have the same points,
# and a line may be empty, so nothing beyond the named premises is built in.
def par(L, i, j): return i == j or not (L[i] & L[j])
def strict(L, i, j): return not (L[i] & L[j])
def axiom(L, pts):     # through a point not on g at most one line that misses g
    n = range(len(L))
    return all(sum(1 for a in n if L[a] >> P & 1 and not L[a] & L[g]) <= 1
               for g in n for P in range(pts) if not L[g] >> P & 1)
def trans(r, L):
    n = range(len(L))
    return all(r(L, i, k) for i in n for j in n if r(L, i, j) for k in n if r(L, j, k))
def sym(r, L):
    n = range(len(L)); return all(r(L, i, j) == r(L, j, i) for i in n for j in n)

good = bad = lost = 0
for pts in range(1, 5):
    for k in range(1, 6 if pts < 4 else 5):
        for L in combinations_with_replacement(range(2 ** pts), k):
            t = trans(par, L)
            if axiom(L, pts):
                good += 1
                if not (t and sym(par, L)): bad += 1
            elif not t: lost += 1
out(good > 0 and bad == 0, 'parallel transitive and symmetric in all %d systems of lines on 1-4 points with the axiom' % good)
out(lost > 0, 'without the axiom transitivity fails in %d of the other systems' % lost)

def plane(p):
    idx = lambda x, y: 1 << (x * p + y)
    L = [sum(idx(x, (m * x + b) % p) for x in range(p)) for m in range(p) for b in range(p)]
    return L + [sum(idx(c, y) for y in range(p)) for c in range(p)]
ok = True
for p in (2, 3, 5):
    L = plane(p); n = range(len(L))
    kinds = {frozenset(x for x in n if par(L, x, c)) for c in n}
    ok &= len(kinds) == p + 1 and sum(map(len, kinds)) == len(L)
out(ok, 'planes over 2, 3, 5: the predicates "parallel to c" split the lines into p+1 kinds')

ok = True
for p in (2, 3, 5):    # least transitive relation containing "no common point": adds the pairs (a,a) and no other
    L = plane(p); n = range(len(L))
    base = {(i, j) for i in n for j in n if strict(L, i, j)}; R = set(base)
    while True:
        new = {(a, d) for a, b in R for c, d in R if b == c} - R
        if not new: break
        R |= new
    ok &= R - base == {(a, a) for a in n}
out(ok, 'planes over 2, 3, 5: self-parallelism is exactly the least addition that makes strict parallelism transitive')
one = [0b0011, 0b1100, 0b0101]      # third line has no parallel: not forced to be parallel to itself
out(strict(one, 0, 1) and not any(strict(one, 2, j) for j in range(3)),
    'a line without a parallel is not forced: the remark "smallest addition" needs that every line has a parallel')

# rational plane: ax+by=c, disjointness from the linear system, direction = normalised (a,b)
Ls = set()
for a, b, c in product(range(-3, 4), repeat=3):
    if (a, b) != (0, 0):
        g = gcd(gcd(a, b), c); t = (a // g, b // g, c // g)
        Ls.add(max(t, tuple(-u for u in t)))
def meet(l, m):
    (a, b, c), (d, e, f) = l, m
    if a * e - b * d: return True
    return a * f - c * d == 0 and b * f - c * e == 0
def direction(l):
    a, b, _ = l; g = gcd(a, b); return max((a // g, b // g), (-a // g, -b // g))
out(all((l == m or not meet(l, m)) == (direction(l) == direction(m)) for l in Ls for m in Ls),
    'rational plane, %d lines: parallel iff same direction (sample)' % len(Ls))

# ---- equinumerosity, relations as sets of pairs, F, G, H subsets of one stock of 3 things, may overlap
def pairs(R, F, G):
    return (all(any((x, y) in R for y in G) for x in F) and all(any((x, y) in R for x in F) for y in G)
            and all(sum((x, y) in R for y in G) <= 1 for x in F) and all(sum((x, y) in R for x in F) <= 1 for y in G))
rels = [frozenset(c) for k in range(10) for c in combinations(list(product(range(3), repeat=2)), k)]
subs = [frozenset(c) for k in range(4) for c in combinations(range(3), k)]
table = {(F, G): [R for R in rels if pairs(R, F, G)] for F in subs for G in subs}
out(all(bool(table[F, G]) == (len(F) == len(G)) for F in subs for G in subs),
    'all 512 relations on 3 things: some relation pairs F with G iff they have equally many things')
out(all(pairs({(x, x) for x in F}, F, F) for F in subs)
    and all(pairs({(y, x) for x, y in R}, G, F) for (F, G), v in table.items() for R in v),
    'identity pairs F with F, the converse of every pairing pairs back')
def comp(R, S, G): return {(x, z) for x, y in R if y in G for u, z in S if u == y}
import random
random.seed(7); cnt = 0; ok = True
for F, G, H in product(subs, repeat=3):
    A, B = table[F, G], table[G, H]
    if len(A) * len(B) > 400:
        todo = [(random.choice(A), random.choice(B)) for _ in range(400)]
    else: todo = list(product(A, B))
    for R, S in todo:
        cnt += 1; ok &= pairs(comp(R, S, G), F, H)
out(ok, 'the composite of two pairings is a pairing: %d cases (all where at most 400, else a sample), stray pairs allowed' % cnt)

def cl(R, F, G):
    return (all(any((x, y) in R for y in G) for x in F), all(any((x, y) in R for x in F) for y in G),
            all(sum((x, y) in R for y in G) <= 1 for x in F), all(sum((x, y) in R for x in F) <= 1 for y in G))
two = frozenset((0, 1)); r2 = [frozenset(c) for k in range(5) for c in combinations(list(product((0, 1), repeat=2)), k)]
def transfers(i):       # clause i alone, for R and S, gives clause i of the composite
    return all(cl(comp(R, S, G), F, H)[i] for F, G, H in product([frozenset(), frozenset((0,)), two], repeat=3)
               for R in r2 if cl(R, F, G)[i] for S in r2 if cl(S, G, H)[i])
out(all(transfers(i) for i in range(4)), 'each of the four clauses of the composite follows from the same clause of R and S (up to 2 things)')

# the two readings of the two properties, on all relations on 3 things
ok = True; n1 = n2 = 0
for bits in range(512):
    r = lambda x, y: bits >> (3 * x + y) & 1
    T = list(product(range(3), repeat=3))
    refl = all(r(x, x) for x in range(3)); s = all(r(y, x) for x, y, _ in T if r(x, y))
    t = all(r(x, z) for x, y, z in T if r(x, y) and r(y, z))
    p29 = refl and all(r(x, y) for x, y, z in T if r(x, z) and r(y, z))
    n1 += p29; n2 += bool(refl and s and t); ok &= bool(p29) == bool(refl and s and t)
out(ok and n1 == 5, 'the pair of page 29 and the three properties proved are the same thing (%d relations on 3 things)' % n1)

# ---- the aside on finite sets: the exchange of c with n+1
ok = True; cnt = 0
for n in range(0, 5):
    for k in range(0, n + 1):
        for f in permutations(range(1, n + 2), k):
            for c in set(range(1, n + 2)) - set(f):
                g = [c if v == n + 1 else n + 1 if v == c else v for v in f]
                cnt += 1; ok &= len(set(g)) == k and all(1 <= v <= n for v in g)
out(ok, 'exchange step of the aside: the exchanged map is one-one into 1..n (%d cases, also c = n+1)' % cnt)
