"""Checks for item (b) 4: classes of group III, consistency of I-IV.  Pairs are Python 2-tuples."""
import itertools, random

random.seed(7)
N = 0


def check(ok, text):
    global N
    N += 1
    print(f"K{N:02d} {'PASS' if ok else 'FAIL'} {text}")


# ---- the operations of group III, nothing else -------------------------------------------------
def prod(m, n): return frozenset((x, y) for x in m for y in n)                      # 6)
def dom(r): return frozenset(p[0] for p in r)                                       # 5)
def conv(r): return frozenset((y, x) for x, y in r)                                 # 5)
def p13(r): return frozenset((t[0], z) for t, z in r)                               # 7) first
def p23(r): return frozenset((t[1], z) for t, z in r)                               # 7) second
def r13(r, m): return frozenset((t, z) for t, z in r if (t[0], z) in m)             # 8) first
def r23(r, m): return frozenset((t, z) for t, z in r if (t[1], z) in m)             # 8) second


# ---- derived: projections, composition (S11, S12); no converse and no p23 used -------------------
def first(X, Y, I): return r13(prod(prod(X, Y), X), I)
def second(X, Y, I): return r23(prod(prod(X, Y), Y), I)
def comp(R, Q, Z): return p13(r23(prod(R, Z), Q))


def direct_comp(R, Q): return frozenset((x, z) for x, y in R for u, z in Q if u == y)


things = list(range(4))
I0 = frozenset((x, x) for x in things)
X, Y = frozenset([0, 1, 2]), frozenset([1, 2, 3])
ok = first(X, Y, I0) == {((x, y), x) for x in X for y in Y} and second(X, Y, I0) == {((x, y), y) for x in X for y in Y}
check(ok, "the relations pair-to-first and pair-to-second member come from 3), 6), 8)")

T3 = frozenset(range(3))
pairs3 = sorted(prod(T3, T3))
rel = [frozenset(p for i, p in enumerate(pairs3) if k >> i & 1) for k in range(512)]
ok = all(comp(R, Q, T3) == direct_comp(R, Q) for R in rel[::5] for Q in rel[::3])
check(ok, f"composition of relations comes from 6), 7), 8): {len(rel[::5]) * len(rel[::3])} pairs of relations on 3 things")

I3 = frozenset((x, x) for x in T3)
ok = True
for R in rel:
    f, s = first(T3, T3, I3), second(T3, T3, I3)
    ok &= dom(comp(s, R, T3) & f) == conv(R)
check(ok, "the converse in 5) comes from 3), 6), 7), 8) and the domain: all 512 relations on 3 things")

T2 = frozenset(range(2))
tr = sorted(prod(prod(T2, T2), T2))
I2 = frozenset((x, x) for x in T2)
ok = True
for k in range(256):
    R = frozenset(p for i, p in enumerate(tr) if k >> i & 1)
    ok &= comp(conv(second(T2, T2, I2)), R, T2) == p23(R)
check(ok, "the second half of 7) comes from the rest: all 256 classes of triples on 2 things")


# ---- the class theorem (S13): formula -> class, by group III only ----------------------------------
class Compiler:
    """All variables run over the class D; x1..xn is coded as ((..(x1,x2)..),xn)."""
    def __init__(self, D, E, M):
        self.D, self.M = D, M
        self.I = frozenset((x, x) for x in D)                  # 3), cut down to D
        self.E = E                                             # 4), cut down to D
        self.tup = {1: D}
        self.P = {(1, 1): self.I}
        DD = prod(D, D)                                        # which members of D are pairs of members of D
        self.F = first(D, D, self.I) & prod(D, D)              # z -> first member, z in D
        self.S = second(D, D, self.I) & prod(D, D)

    def level(self, n):
        if n not in self.tup:
            self.level(n - 1)
            a = self.tup[n - 1]
            self.tup[n] = prod(a, self.D)
            f = first(a, self.D, frozenset((x, x) for x in a | self.D))
            self.P[n, n] = second(a, self.D, self.I)
            for i in range(1, n):
                self.P[n, i] = comp(f, self.P[n - 1, i], self.D)
        return self.tup[n]

    def atom(self, n, R, i, j):
        self.level(n)
        return dom(comp(self.P[n, i], R, self.D) & self.P[n, j])

    def cls(self, f, n):
        T = self.level(n)
        k = f[0]
        if k == "E": return self.atom(n, self.E, f[1], f[2])
        if k == "=": return self.atom(n, self.I, f[1], f[2])
        if k == "M": return dom(self.P[n, f[1]] & prod(T, self.M))
        if k == "Phi": return self.atom(n, self.F, f[3], f[1]) & self.atom(n, self.S, f[3], f[2])
        if k == "not": return T - self.cls(f[1], n)
        if k == "and": return self.cls(f[1], n) & self.cls(f[2], n)
        if k == "ex":
            self.level(n + 1)
            return dom(self.cls(f[1], n + 1))


def truth(f, v, D, E, M):
    k = f[0]
    if k == "E": return (v[f[1] - 1], v[f[2] - 1]) in E
    if k == "=": return v[f[1] - 1] == v[f[2] - 1]
    if k == "M": return v[f[1] - 1] in M
    if k == "Phi": return v[f[3] - 1] == (v[f[1] - 1], v[f[2] - 1])
    if k == "not": return not truth(f[1], v, D, E, M)
    if k == "and": return truth(f[1], v, D, E, M) and truth(f[2], v, D, E, M)
    return any(truth(f[1], v + (d,), D, E, M) for d in D)


def code(v):
    t = v[0]
    for x in v[1:]: t = (t, x)
    return t


def rnd(depth, n, top=3):
    if depth == 0:
        k = random.choice(["E", "E", "=", "M", "Phi"])
        r = lambda: random.randint(1, n)
        return {"E": ("E", r(), r()), "=": ("=", r(), r()), "M": ("M", r()), "Phi": ("Phi", r(), r(), r())}[k]
    k = random.choice(["not", "and", "ex", "ex"] if n < top else ["not", "and"])
    if k == "and": return ("and", rnd(depth - 1, n, top), rnd(depth - 1, n, top))
    return (k, rnd(depth - 1, n + 1 if k == "ex" else n, top))


D = frozenset([0, 1, (0, 1), (1, (0, 1))])
bad = tried = nontrivial = 0
for _ in range(500):
    n = random.choice([1, 2])
    f = rnd(random.randint(1, 4), n)
    E = frozenset(p for p in prod(D, D) if random.random() < .4)
    M = frozenset(x for x in D if random.random() < .5)
    c = Compiler(D, E, M).cls(f, n)
    want = frozenset(code(v) for v in itertools.product(D, repeat=n) if truth(f, v, D, E, M))
    bad += c != want; tried += 1; nontrivial += 0 < len(want) < len(D) ** n
check(bad == 0 and nontrivial > 100, f"class theorem: {tried} random formulas (eps, =, eta M, Phi, not, &, Ex) give the right class; {nontrivial} neither empty nor full")

# ---- replacement as worded makes pairs of sets into sets (S8) ---------------------------------------
zero = frozenset()
one = frozenset([zero])
unit = lambda x: frozenset([x])                 # 1)
R = prod(unit(zero), prod(unit(zero), unit(zero)))   # {0} x ({0} x {0})
rng = dom(conv(R))
single = all(a == c or b != d for (a, b) in [(p[0], p) for p in R] for (c, d) in [(p[0], p) for p in R])
check(R == {(zero, (zero, zero))} and dom(R) == one and single and rng == {(zero, zero)},
      "R = {0}x({0}x{0}) has as domain the elements of the set (0), one pair for 0, and range {(0,0)}: IV 2) puts the pair (0,0) into a set")

# ---- a model on the natural numbers without infinity: Ackermann's coding (S14) -------------------------
bit = lambda n, m: m >> n & 1
LIM = 256
els = lambda m: [i for i in range(m.bit_length()) if bit(i, m)]
ext = len({tuple(els(m)) for m in range(LIM)}) == LIM
adj = all(set(els(a | 1 << b)) == set(els(a)) | {b} for a in range(LIM) for b in range(12))


def Vg(a):
    r = 0
    for x in els(a): r |= x
    return r


def Pt(a): return sum(1 << s for s in range(a + 1) if s & ~a == 0)


un = all(set(els(Vg(a))) == {z for x in els(a) for z in els(x)} for a in range(LIM))
pw = all(set(els(Pt(a))) == {s for s in range(LIM) if set(els(s)) <= set(els(a))} for a in range(64))
check(els(0) == [] and ext and adj and un and pw, "numbers with 'the n-th binary digit of m is 1' for eps: identity, 0, a+(b), subsets, union")
noinf = all(any((1 << y) >= m.bit_length() or not bit(1 << y, m) for y in els(m)) for m in range(1, 1 << 12))
check(noinf, "in that model no number below 4096 satisfies the axiom of infinity")

# A-things: even 2m codes the set m; B-things: odd, 2 J(u,v)+1, J one-one from pairs of numbers onto numbers
J = lambda u, v: (u + v) * (u + v + 1) // 2 + u
K = 60
vals = [J(u, v) for u in range(K) for v in range(K)]
ok = len(set(vals)) == K * K and all(any(J(u, w - u) == z for u in range(w + 1)) for z in range(400) for w in [max(k for k in range(40) if k * (k + 1) // 2 <= z)])
epsA = lambda a, b: a % 2 == 0 and b % 2 == 0 and bit(a // 2, b // 2)
check(ok, "even numbers as sets, odd numbers as pairs: Phi is one-one from pairs of things onto the odd numbers, sorts disjoint")
least = lambda m: 2 * els(m)[0]
ch = {(2 * m, least(m)) for m in range(1, LIM)}
check(len({p[0] for p in ch}) == LIM - 1 and all(epsA(y, x) for x, y in ch), "choice in that model: least element; each non-empty set once, y eps x")

# IV in that model: finite sets are closed under parts and one-valued images, if the images are sets
def setcode(xs): return 2 * sum(1 << x // 2 for x in xs)


ok = True
for _ in range(400):
    a = 2 * random.randrange(256)
    mem = [2 * i for i in els(a // 2)]
    part = [x for x in mem if random.random() < .5]
    ok &= [x for x in range(0, 40, 2) if epsA(x, setcode(part))] == part
    im = {x: 2 * random.randrange(12) for x in mem}
    ok &= [x for x in range(0, 40, 2) if epsA(x, setcode(set(im.values())))] == sorted(set(im.values()))
z = 2 * J(0, 0) + 1
ok &= not any(epsA(z, b) for b in range(2000))
check(ok, "IV in that model: parts and one-valued images that are sets have codes; the pair (0,0) lies in no set")

# pairs as sets (p. 111 r20): with B among A the literal IV 2) holds for finite sets
P = lambda x, y: 1 << (1 << x) | 1 << (1 | 1 << (1 << y))
m = 5
ok = len({P(x, y) for x in range(m) for y in range(m)}) == m * m and P(0, 0) in els(1 << P(0, 0))
check(ok, "with ((x),(0,(y))) for the pair, pairs are sets, still one-one (0..4), and (0,0) lies in a set")
