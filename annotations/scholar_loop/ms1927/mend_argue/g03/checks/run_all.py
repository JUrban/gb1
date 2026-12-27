"""Checks for answer_v2.md (K01-K10 as in the first answer, K11-K13 new).  Finite instances only: none of them is the proof."""
import sys, os, re, random, itertools as it
from fractions import Fraction as F
from math import isqrt
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools"))
import logic
random.seed(1927)


def out(k, ok, s):
    print(k, "PASS" if ok else "FAIL", s)


# K01 the form of V: two free number variables, one bound relation variable
row = [l for l in open(HERE + "/units/n08/page050/text.md") if l.startswith("r20")][0]
out("K01", r"(ER)(P(R) \& S(R) \& R(x,y))" in row and "(Ex)" not in row and "(x)(" not in row,
    "r20 as read: V(x,y) binds the relation variable R; x, y are free")

# K02 Cantor's diagonal: ~D(x,x) is no row of D, all D on 1..4 things
ok = True
for n in range(1, 5):
    for m in range(1 << (n * n)):
        rows = [(m >> (n * i)) & ((1 << n) - 1) for i in range(n)]
        diag = sum(1 << i for i in range(n) if not rows[i] >> i & 1)
        ok &= diag not in rows
out("K02", ok, "no table D on 1-4 things has its negated diagonal among its rows")

# K03 the same as a formula, and reducibility for A := ~D(x,x) refuted
ok = logic.valid_upto("~(all x. (~D(x,x) <-> D(e,x)))", 3) is None
out("K03", ok, "~D(x,x) equivalent to the row D(e,.) is contradictory (no model up to 3; one instance x=e proves it)")


# partial satisfaction in a finite arithmetic (numbers mod m)
def atoms(nv):
    return [(o, i, j, k) for o in "+*" for i in range(nv) for j in range(nv) for k in range(nv)]


def direct(f, s, m):
    o = f[0]
    if o == "+": return (s[f[1]] + s[f[2]]) % m == s[f[3]]
    if o == "*": return (s[f[1]] * s[f[2]]) % m == s[f[3]]
    if o == "~": return not direct(f[1], s, m)
    if o == "&": return direct(f[1], s, m) and direct(f[2], s, m)
    vals = [direct(f[2], s[:f[1]] + (z,) + s[f[1] + 1:], m) for z in range(m)]
    return all(vals) if o == "A" else any(vals)


def clause(f, s, m, X):
    """right side of the clause for f; looks up X only for the parts of f"""
    o = f[0]
    if o in "+*": return direct(f, s, m)
    if o == "~": return not X[f[1], s]
    if o == "&": return X[f[1], s] and X[f[2], s]
    vals = [X[f[2], s[:f[1]] + (z,) + s[f[1] + 1:]] for z in range(m)]
    return all(vals) if o == "A" else any(vals)


m = 3; S3 = list(it.product(range(m), repeat=2))
levels = [atoms(2)]; X = {(f, s): clause(f, s, m, {}) for f in levels[0] for s in S3}; ok = True; cnt = len(levels[0])
for r in range(3):
    prev = [f for l in levels for f in l]; new = []
    for _ in range(400):
        o = random.choice("~&AE"); g = random.choice(levels[-1])
        new.append(("~", g) if o == "~" else ("&", g, random.choice(prev)) if o == "&" else (o, random.randrange(2), g))
    step = {(f, s): clause(f, s, m, X) for f in new for s in S3}       # explicit from the level before
    ok &= all(v == direct(f, s, m) for (f, s), v in step.items())
    X.update(step); levels.append(new); cnt += len(new)
out("K04", ok, f"satisfaction of rank n+1 is explicit in that of rank n: {cnt} formulas mod 3, rank up to 3")

# K05 the clauses have exactly one solution (all 2^12 candidate relations, 3 formulas, mod 2)
f0 = ("*", 0, 0, 1); f1 = ("~", f0); f2 = ("E", 0, f1)
S2 = list(it.product(range(2), repeat=2)); keys = [(f, s) for f in (f0, f1, f2) for s in S2]; sol = []
for bits in it.product((False, True), repeat=12):
    Y = dict(zip(keys, bits))
    if all(Y[f, s] == clause(f, s, 2, Y) for f, s in keys): sol.append(Y)
out("K05", len(sol) == 1 and all(v == direct(f, s, 2) for (f, s), v in sol[0].items()),
    "of 4096 relations exactly one fulfils the clauses, and it is satisfaction")

# K06 the set is recovered from the real c = sum of 3^-p
N = 8; ok = True; T = [F(1, 3 ** p) for p in range(N + 1)]
sig = {p: [sum((T[j] for j in range(1, p) if w >> (j - 1) & 1), F(0)) for w in range(1 << (p - 1))] for p in range(1, N + 1)}
for b in range(1 << N):
    c = sum((T[p] for p in range(1, N + 1) if b >> (p - 1) & 1), F(0))
    for p in range(1, N + 1):
        has = any(q + T[p] <= c <= q + T[p] * F(3, 2) for q in sig[p])
        ok &= has == bool(b >> (p - 1) & 1)
out("K06", ok, "p in X iff (Ew)(sigma(w)+3^-p <= c <= sigma(w)+(3/2)3^-p), all 256 subsets of 1..8")


# K07 the cuts are reals in the sense of S, and the union of an increasing chain is the cut of the union
def cut(c, n=30): return {(x, y) for x in range(1, n + 1) for y in range(1, n + 1) if F(x, y) < c}


ok = True
for _ in range(60):
    chain = []; cur = {random.randint(1, 4)}
    for _ in range(4):
        chain.append(set(cur)); cur |= {random.randint(1, 9)}
    cs = [sum(T0 for T0 in (F(1, 3 ** p) for p in A)) for A in chain]
    cuts = [cut(c, 90) for c in cs]
    ok &= set().union(*cuts) == cut(sum(F(1, 3 ** p) for p in set().union(*chain)), 90)
    for c, K in zip(cs, cuts):
        ok &= bool(K) and (1, 1) not in K                       # conditions 1, 2
        for (x, y) in random.sample(sorted(K), 5):
            mid = (F(x, y) + c) / 2; ok &= F(x, y) < mid < c    # condition 4
            ok &= all((u, v) in K for u in range(1, 12) for v in range(1, 91) if u * y < v * x)   # condition 3
out("K07", ok, "cuts of the c_n fulfil the four conditions; union of the cuts = cut of the union (60 chains)")

# K08 a narrow boundary: with only the rational cuts admitted the union may leave the class
approx = [F(isqrt(2 * 10 ** (2 * k)), 10 ** k) for k in range(12)]
ok = all(a * a < 2 for a in approx) and all(isqrt(2 * y * y) ** 2 != 2 * y * y for y in range(1, 20000))
for x in range(1, 60):
    for y in range(1, 60):
        ok &= (x * x < 2 * y * y) == any(F(x, y) < a for a in approx)
out("K08", ok, "rational cuts below sqrt 2: the union is x*x<2*y*y, no fraction with denominator < 20000 gives it")


# K09 reducibility for all expressible A without the full range: only '=' as basic relation, K = {empty, all}
def closure_ok(n):
    D = range(n); K = [frozenset(), frozenset(D)]
    V = [(x, y, U) for x in D for y in D for U in range(2)]; ix = {v: i for i, v in enumerate(V)}; full = (1 << len(V)) - 1
    ms = lambda p: sum(1 << ix[v] for v in V if p(*v))
    have = {ms(lambda x, y, U: x == y), ms(lambda x, y, U: x in K[U]), ms(lambda x, y, U: y in K[U])}
    def ex(a, k):
        return ms(lambda *v: any(a >> ix[v[:k] + (z,) + v[k + 1:]] & 1 for z in (range(2) if k == 2 else D)))
    while True:
        new = {full ^ a for a in have} | {ex(a, k) for a in have for k in range(3)} | {a & b for a in have for b in have}
        if new <= have: break
        have |= new
    preds = set()
    for a in have:
        if all(ex(a, k) == a for k in (1, 2)):
            preds.add(frozenset(x for x in D if a >> ix[(x, 0, 0)] & 1))
    return preds == set(K), len(have)


r = [closure_ok(n) for n in (2, 3, 4)]
out("K09", all(a for a, _ in r), f"on 2, 3, 4 things every expressible A(x), also with a bound P, is equivalent to a P in K, and K is not full (formulas up to equivalence: {[b for _, b in r]})")

# K10 the escape by the axiom: an admitted relation equivalent to the diagonal form would be a row
ok = logic.taut("~((A <-> ~D) & (A <-> P) & (P <-> D))")
out("K10", ok, "A <-> ~D(e,e), A <-> P(e), P(e) <-> D(e,e) are together contradictory")


# K11 step S16: a small Tr with one coding of the pairs (e,s) without gaps and one with gaps
# e = 1, 2, 3: an atomic formula (true of s=1 only), its negation, the negation of that; e > 3 is no formula; s = 1, 2
def tr(X, n, pairs):
    """X: set of pairs (e,s); rank of e is e-1"""
    for e, s in pairs:
        if e > 3 or s > 2 or e - 1 > n: want = False
        elif e == 1: want = s == 1
        else: want = (e - 1, s) not in X
        if ((e, s) in X) != want: return False
    return True


gapless = {(e + s - 2) * (e + s - 1) // 2 + s: (e, s) for e in range(1, 60) for s in range(1, 60) if e + s <= 60}
ok = sorted(gapless) == list(range(1, len(gapless) + 1))
def solutions(code, N):
    dom = set(code[p] for p in range(1, N + 1) if p in code); found = []
    for b in range(1 << N):
        X = {p for p in range(1, N + 1) if b >> (p - 1) & 1}
        pairs = {code[p] for p in X if p in code}          # all that Tr can see of X
        if any(tr(pairs, n, dom) for n in range(3)): found.append(X)
    return found


a = solutions(gapless, 10)
gaps = {2 ** (e - 1) * 3 ** (s - 1): (e, s) for e in range(1, 4) for s in range(1, 3)}     # 1,2,3,4,6,12: 5, 7, ... code nothing
b = solutions(gaps, 12)
ok &= len(a) == 3 and len(b) == 3 * 2 ** 6
out("K11", ok, f"pairs numbered without gaps: exactly the {len(a)} sets T_0,T_1,T_2 of 1024 fulfil P's first half; with gaps {len(b)} sets do")

# K12 step S8: finite analogues of its three parts
subs = range(8); ok = True; missed = 0
def union(fam):
    u = 0
    for s in fam: u |= s
    return u
for m in range(1, 1 << 8):
    K = [s for s in subs if m >> s & 1]
    ok &= all(union([r]) in K for r in K)                        # P true of one admitted relation only
    missed += any(union(f) not in K for k in range(1, len(K) + 1) for f in it.combinations(K, k))
ok &= all(union([s for s in subs if f >> s & 1]) in subs for f in range(1, 1 << 8))      # K = all relations
out("K12", ok and missed > 0, f"P true of one member: V in K for all 255 classes on 3 things; K = all: V in K for every P; an arbitrary P leaves {missed} classes, so 'P written in the language' is needed")

# K13 steps S2, S3: the means of formation as read against the expression V as read
txt = [l for l in open(HERE + "/units/n08/page050/text.md")]
means = [l for l in txt if "(page 55, r29)" in l][0]
names = re.findall(r"\(E?([A-Za-z])\)", means); bound = re.findall(r"\(E([A-Za-z])\)", row)
out("K13", names and all(v.islower() for v in names) and bound == ["R"],
    f"listed quantifiers bind {sorted(set(names))} only, V binds {bound}: a test of the rows as read, not of the ink")
