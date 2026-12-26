# Checks for item 1 of section (b): completeness of the predicate calculus (pp. 90, 92, 103, 120).
# Each line confirms one computable step of the supplied proof in answer.md; none of them decides the question.
import itertools as it
import numpy as np


def out(k, ok, text):
    print(f"{k} {'PASS' if ok else 'FAIL'} {text}")


# ---------- numbering of the r-tuples as on p. 98: by the highest number, then lexicographically ----------
def tuples(r, n):
    res, m = [], 1
    while len(res) < n:
        res += [t for t in it.product(range(1, m + 1), repeat=r) if max(t) == m]
        m += 1
    return res[:n]


def stage(r, s, n):
    """n-th tuple (n from 1) is tuples[n-1]; its new numbers are (n-1)s+2 .. ns+1"""
    return [(t, tuple(range(i * s + 2, (i + 1) * s + 2))) for i, t in enumerate(tuples(r, n))]


# K01
ok = True
for r in (1, 2, 3):
    for s in (1, 2, 3):
        seen = {1}
        st = stage(r, s, 400)
        ok &= len({t for t, _ in st}) == 400
        for t, new in st:
            ok &= set(t) <= seen and not (set(new) & seen)
            seen |= set(new)
out("K01", ok, "numbering: old entries already named, new numbers fresh, no tuple twice (r, s <= 3, first 400)")

# ---------- K02: the derivation of (Ex..)(y..)A from the disjunction D_n, every rule checked on syntax trees ----------
# formulas: ('M', args) ; ('all', v, F) ; ('ex', v, F).  Free variables are integers, bound ones strings.


def sub(f, old, new):
    if f[0] == 'M':
        return ('M', tuple(new if a == old else a for a in f[1]))
    return (f[0], f[1], f[2] if f[1] == old else sub(f[2], old, new))


def free(f):
    if f[0] == 'M':
        return {a for a in f[1] if isinstance(a, int)}
    return free(f[2])


def derive(r, s, n):
    xs = [f"x{i}" for i in range(r)]
    ys = [f"y{i}" for i in range(s)]
    goal = ('M', tuple(xs + ys))
    for y in reversed(ys):
        goal = ('all', y, goal)
    for x in reversed(xs):
        goal = ('ex', x, goal)
    st = stage(r, s, n)
    side = [('M', t + new) for t, new in st]          # D_n, the propositional identity we start from
    for t, new in reversed(st):
        F = side.pop() if side[-1] != goal else None
        if F is None:                                 # the goal, already derived, stands last
            g = side.pop(); F = side.pop(); side.append(g)
        for y, a in zip(reversed(ys), reversed(new)):  # schema of the all-sign
            G = ('all', y, sub(F, a, y))
            if any(a in free(H) for H in side) or a in free(G) or sub(G[2], y, a) != F:
                return False
            F = G
        # being-signs: from B(t) to (Ex)B(x), taken from the inside; only instances are needed (p. 67)
        chain = [goal]
        for x, a in zip(xs, t):
            chain.append(sub(chain[-1][2], chain[-1][1], a))
        if chain[-1] != F:
            return False
        for up, down in zip(reversed(chain[:-1]), reversed(chain[1:])):
            if up[0] != 'ex' or sub(up[2], up[1], a := t[chain.index(up)]) != down:
                return False
        side = [H for H in side if H != goal] + [goal]  # contraction
    return side == [goal]


out("K02", all(derive(r, s, n) for r in (1, 2, 3) for s in (1, 2) for n in (1, 2, 5, 12)),
    "from D_n to (Ex..)(y..)A: conditions on variables met at every step (r <= 3, s <= 2, n up to 12)")

# ---------- K03: prefix (Ex)(y), one two-place letter, all 65536 matrices ----------
# type of a pair (x,y): bits A(x,x),A(x,y),A(y,x),A(y,y); matrix = set of the types that make it true
M = np.arange(65536, dtype=np.uint32)


def typ(p, b, c, q):
    return 8 * p + 4 * b + 2 * c + q


edge = {}
for p, q in it.product((0, 1), repeat=2):
    e = np.zeros(65536, bool)
    for b, c in it.product((0, 1), repeat=2):
        e |= ((M >> typ(p, b, c, q)) & 1) == 0
    edge[p, q] = e


def falsifiable(n):         # D_n false for some valuation: chain 1,2,...,n+1 with falsified links
    cur = {0: np.ones(65536, bool), 1: np.ones(65536, bool)}
    for _ in range(n):
        cur = {q: (cur[0] & edge[0, q]) | (cur[1] & edge[1, q]) for q in (0, 1)}
    return cur[0] | cur[1]


identity = {n: ~falsifiable(n) for n in range(1, 9)}
# straight from the definition, for a sample: D_2 and D_3 over their prime formulas


def brute(m, n):
    prim = sorted({p for i in range(1, n + 1) for p in ((i, i), (i, i + 1), (i + 1, i), (i + 1, i + 1))})
    for v in it.product((0, 1), repeat=len(prim)):
        A = dict(zip(prim, v))
        if all(not (m >> typ(A[i, i], A[i, i + 1], A[i + 1, i], A[i + 1, i + 1])) & 1 for i in range(1, n + 1)):
            return False
    return True


rng = np.random.default_rng(1)
sample = [int(x) for x in rng.integers(0, 65536, 300)] + [int(x) for x in np.flatnonzero(identity[2])[:300]]
def_ok = all(brute(m, n) == bool(identity[n][m]) for m in sample for n in (1, 2, 3))


def valid_on(k):
    fams = set()
    for v in range(1 << (k * k)):
        A = [[(v >> (i * k + j)) & 1 for j in range(k)] for i in range(k)]
        fam = set()
        for x in range(k):
            w = 0
            for y in range(k):
                w |= 1 << typ(A[x][x], A[x][y], A[y][x], A[y][y])
            fam.add(w)
        fams.add(frozenset(fam))
    good = np.ones(65536, bool)
    for fam in fams:
        t = np.zeros(65536, bool)
        for w in fam:
            t |= (M & w) == w
        good &= t
    return good


v4, v3 = valid_on(4), valid_on(3)
same = all((identity[n] == identity[2]).all() for n in range(2, 9))
out("K03", def_ok and same and (identity[2] == v4).all() and (identity[2] != v3).any(),
    f"(Ex)(y), all 65536 matrices: valid on 4 things iff D_2 is an identity ({int(v4.sum())}); on 3 things not so ({int(v3.sum())})")

# K04: where D_n is never an identity, one valuation on the numbers refutes all D_n
bad = np.flatnonzero(~identity[2])
ok = True
for m in bad[:: max(1, len(bad) // 4000)]:
    m = int(m)
    link = {(p, q): next(((b, c) for b, c in it.product((0, 1), repeat=2)
                          if not (m >> typ(p, b, c, q)) & 1), None) for p in (0, 1) for q in (0, 1)}
    path = None
    for cand in ([0] * 60, [1] * 60, [0, 1] * 30, [0] + [1] * 59, [1] + [0] * 59):
        if all(link[cand[i], cand[i + 1]] for i in range(59)):
            path = cand
            break
    ok &= path is not None
out("K04", ok, "sample of the non-valid matrices: one eventually periodic function on 1..60 falsifies all links")

# K05: example (Ex)(y)(~A(x) v A(y)): D_1 no identity, D_2 one; the instance (1) alone is not enough
d = lambda n: all(any((not v[i]) or v[i + 1] for i in range(n)) for v in it.product((0, 1), repeat=n + 1))
out("K05", not d(1) and d(2), "(Ex)(y)(A(x) -> A(y)): D_1 is not an identity, D_2 is")

# K06: the formula of pp. 86-87 in the form (Ex)(Ey)(Ez)(u): A(x,x) v (A(x,y)&A(y,z)&~A(x,z)) v ~A(x,u)


def mat(A, x, y, z, u):
    return A(x, x) or (A(x, y) and A(y, z) and not A(x, z)) or not A(x, u)


less = lambda a, b: a < b
ok = not any(mat(less, *t, new[0]) for t, new in stage(3, 1, 3000))
fin = True
for k in (1, 2, 3):
    for v in range(1 << (k * k)):
        A = lambda a, b: (v >> (a * k + b)) & 1
        R = range(k)
        fin &= any(all(mat(A, x, y, z, u) for u in R) for x in R for y in R for z in R)
out("K06", ok and fin, "formula of p. 86: D_n false for < at every n <= 3000, yet identical on 1, 2, 3 things")

# K07: Skolem's step (pp. 95-96) on two things, all matrices: (Ex)(u)(Ey)B true iff the new formula is true for all A
K = range(2)
ok = True
for v in range(256):
    B = lambda x, u, y: (v >> (4 * x + 2 * u + y)) & 1
    F = any(all(any(B(x, u, y) for y in K) for u in K) for x in K)
    G = all(any(B(x, u, y) and not (w >> (2 * x + u)) & 1 for x in K for u in K for y in K)
            or any(all((w >> (2 * x + u)) & 1 for u in K) for x in K) for w in range(16))
    ok &= F == G
out("K07", ok, "Skolem's step keeps validity in the domain (two things, all 256 matrices)")

# K08: rules of p. 114 with substitution of a formula that itself binds (X): Z(c) = (X)(X(0) & X closed under R -> X(c)).
# (X)B(X) -> B(Z) is safe if X runs over ALL sets; it can fail if X runs over a smaller family.


def closed(S, R):
    return all(b in S for a, b in R if a in S)


D = range(3)
allsets = [frozenset(c) for i in range(4) for c in it.combinations(D, i)]
pairs = list(it.product(D, D))
good_full, fail_small = True, False
small = [S for S in allsets if len(S) != 1]
for w in range(512):
    R = [p for i, p in enumerate(pairs) if (w >> i) & 1]
    for fam, full in ((allsets, True), (small, False)):
        Z = frozenset(c for c in D if all(c in S for S in fam if 0 in S and closed(S, R)))
        # B(X): not(0 in X & X closed & exactly one thing in X), the premise (X)B(X) and the instance B(Z)
        for B in (lambda S: not (0 in S and closed(S, R) and len(S) == 1), lambda S: not (0 in S and len(S) == 1)):
            if all(B(S) for S in fam) and not B(Z):
                if full:
                    good_full = False
                else:
                    fail_small = True
out("K08", good_full and fail_small,
    "impredicative substitution: safe over all sets of 3 things, unsafe over a restricted family")

# K09: axioms of p. 117 (Sq one-to-one, total, 0 without predecessor) have no model with 1-4 things
ok = True
for k in range(1, 5):
    for v in range(1 << (k * k)):
        rows = [(v >> (i * k)) & ((1 << k) - 1) for i in range(k)]
        if all(r and r & (r - 1) == 0 for r in rows) and len(set(rows)) == k and not any(r & 1 for r in rows):
            ok = False
out("K09", ok, "axioms of p. 117 without induction: no model with 1 to 4 things")
