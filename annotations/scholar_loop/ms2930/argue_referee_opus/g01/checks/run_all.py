# The referee's own checks for the account of completeness (pp. 90, 92, 103, 120).  No code of the first reader is used.
from itertools import product


def out(k, ok, text):
    print(k, 'PASS' if ok else 'FAIL', text)


def order(r, n):
    """first n r-tuples: by highest entry, then by first differing place (p. 98)"""
    top = 1
    while top ** r < n:
        top += 1
    return sorted(product(range(1, top + 1), repeat=r), key=lambda t: (max(t), t))[:n]


def steps(r, s, n):
    return [(t, tuple((i - 1) * s + 1 + j for j in range(1, s + 1))) for i, t in enumerate(order(r, n), 1)]


# J01: p. 98's own examples, and freshness against ALL variables of the earlier members (also r = 4)
o3 = order(3, 200)
ok = o3.index((1, 1, 4)) > o3.index((1, 3, 1)) > o3.index((1, 2, 3))
for r, s in product((1, 2, 3, 4), (1, 2, 3)):
    used = {1}
    for t, new in steps(r, s, 300):
        ok &= set(t) <= used and used.isdisjoint(new)
        used |= set(t) | set(new)
out('J01', ok, "order gives p. 98's three examples; the y-numbers are fresh, the x-numbers old (r <= 4, s <= 3)")


# J02: whole theorem, one one-place letter, prefix (Ex..r)(y..s), every matrix over the r+s prime formulas:
# valid on 2 things (enough: 2^1 kinds of things) iff some D_n is an identity
def some_identity(r, s, bad, nmax):
    """is D_n an identity for some n <= nmax; keep all falsifying valuations of 1..ns+1"""
    vals = [(0,), (1,)]
    for t, new in steps(r, s, nmax):
        nxt = []
        for v in vals:
            head = tuple(v[a - 1] for a in t)
            nxt += [v + w for w in product((0, 1), repeat=s) if head + w in bad]
        if not nxt:
            return True
        vals = nxt
    return False


ok, count = True, {}
for r, s, nmax in ((1, 1, 5), (2, 1, 10), (1, 2, 5), (3, 1, 9)):
    rows = list(product((0, 1), repeat=r + s))
    for m in range(1 << len(rows)):
        if r == 3 and m % 7:
            continue
        true = {w for i, w in enumerate(rows) if m >> i & 1}
        bad = set(rows) - true
        valid = all(any(all(x + y in true for y in product(D, repeat=s)) for x in product(D, repeat=r))
                    for D in ((0,), (1,), (0, 1)))
        ident = some_identity(r, s, bad, nmax)
        ok &= ident == valid
        count[r, s] = count.get((r, s), 0) + valid
out('J02', ok, f"one one-place letter, prefixes (r,s) = (1,1), (2,1), (1,2) all matrices, (3,1) every 7th: "
               f"valid iff some D_n with n <= 5, 10, 5, 9 is an identity; valid: {count}")


# J03: (Ex)(y), one two-place letter, ALL 65536 matrices: either D_4 is an identity, or a function on 1..30 falsifies
# every A_n there, evaluated from the matrix itself (the first reader takes a sample here)
def refuter(m):
    # a link p->q is falsified by b=A(x,y), c=A(y,x) when bit (p,b,c,q) of m is 0
    link = {}
    for p, b, c, q in product((0, 1), repeat=4):
        if not m >> (8 * p + 4 * b + 2 * c + q) & 1:
            link[p, q] = b, c
    alive = {0, 1}
    while True:
        new = {p for p in alive if any((p, q) in link for q in alive)}
        if new == alive:
            break
        alive = new
    if not alive:
        return None, link
    path = [min(alive)]
    while len(path) < 31:
        path.append(next(q for q in (0, 1) if q in alive and (path[-1], q) in link))
    return path, link


def longest(link):
    ends, n = {0, 1}, 0
    while ends and n < 6:
        ends = {q for p in ends for q in (0, 1) if (p, q) in link}
        n += bool(ends)
    return n                    # largest n (up to 6) with D_n not an identity


ok, ids = True, 0
for m in range(65536):
    path, link = refuter(m)
    if path is None:
        ids += 1
        ok &= longest(link) <= 1        # so already D_2 is an identity
    else:
        A = {}
        for i in range(30):
            A[i, i] = path[i]
            A[i, i + 1], A[i + 1, i] = link[path[i], path[i + 1]]
        A[30, 30] = path[30]
        ok &= not any(m >> (8 * A[i, i] + 4 * A[i, i + 1] + 2 * A[i + 1, i] + A[i + 1, i + 1]) & 1 for i in range(30))
out('J03', ok and ids == 31, f"(Ex)(y), all 65536 matrices without sampling: D_2 an identity ({ids}) or one function falsifies all links")

# J04: freshness in S9/S10 cannot be dropped: (Ex)(y)(R(x,y) -> R(y,x)); A(1,2) v A(2,1) is an identity, a 3-cycle refutes the formula
rep = all((not a or b) or (not b or a) for a, b in product((0, 1), repeat=2))
cyc = {(0, 1), (1, 2), (2, 0)}
out('J04', rep and not any(all((x, y) not in cyc or (y, x) in cyc for y in range(3)) for x in range(3)),
    "with a y-number used twice a disjunction can be an identity though the formula is not valid")

# J05: S11 needs the look at infinitely many n: matrix with links 0->0, 0->1 only: a valuation falsifying D_1 (0,1) has no continuation
E = {(0, 0), (0, 1)}
fals = lambda n: [v for v in product((0, 1), repeat=n + 1) if all((v[i], v[i + 1]) in E for i in range(n))]
out('J05', (0, 1) in fals(1) and not any(v[:2] == (0, 1) for v in fals(2)) and all(fals(n) for n in range(1, 12)),
    "no D_n is an identity, yet a falsifying valuation of D_1 need not extend to D_2")

# J06: S7/S8 (p. 96), (x)(Ey)B against (Ex)(Ey)(u)[(B(x,y) & ~A(x)) v A(u)] on 3 things, all B: same validity;
# and B from the new formula by A(c) := (Ey)B(c,y)
ok, D = True, range(3)
for v in range(512):
    B = lambda x, y: v >> (3 * x + y) & 1
    F = all(any(B(x, y) for y in D) for x in D)
    new = lambda A: any((B(x, y) and not A[x]) or all(A) for x in D for y in D)
    ok &= F == all(new(A) for A in product((0, 1), repeat=3))
    ok &= new([int(any(B(c, y) for y in D)) for c in D]) == F
out('J06', ok, "Skolem's step on 3 things, all 512 relations; the substitution A(c) := (Ey)B(c,y) gives the old formula back")

# J07: S13, identity: matrices over P(x), P(y), x=y, four prefixes: valid on 1..3 things iff conditions(I) -> F(I) is
ok = True


def ev(pre, m, k, P, I):
    f = lambda x, y: m >> (4 * P[x] + 2 * P[y] + I[x][y]) & 1
    q = {'E': any, 'A': all}
    return q[pre[0]](q[pre[1]](f(x, y) for y in range(k)) for x in range(k))


def worlds():
    for k in (1, 2, 3):
        for part in product(range(k), repeat=k):
            I = [[int(part[a] == part[b]) for b in range(k)] for a in range(k)]
            for P in product((0, 1), repeat=k):
                if all(P[a] == P[b] for a in range(k) for b in range(k) if I[a][b]):
                    yield k, P, I, len(set(part)) == k


W = list(worlds())
for pre in ('EE', 'EA', 'AE', 'AA'):
    for m in range(256):
        real = all(ev(pre, m, k, P, I) for k, P, I, ident in W if ident)
        ok &= real == all(ev(pre, m, k, P, I) for k, P, I, _ in W)
out('J07', ok, "identity against a variable I with the conditions of p. 102: same validity (1024 formulas, up to 3 things)")

# J08: K08's 'safe' half cannot fail: for a set Z in the family, (X)B(X) -> B(Z) holds for every property B of sets
ok = all(any(not (b >> i & 1) for i in range(8)) or b >> z & 1 for b in range(256) for z in range(8))
out('J08', ok, "all 256 properties of the 8 sets of three things: instance follows whatever B is (a tautology, not a test of a rule)")
