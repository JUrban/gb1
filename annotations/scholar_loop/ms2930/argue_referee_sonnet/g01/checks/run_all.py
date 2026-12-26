# Referee's own checks (independent of proof/checks). One line each.
import itertools as it
import random


def out(k, ok, text):
    print(f"{k} {'PASS' if ok else 'FAIL'} {text}")


# propositional falsifiability by small DPLL-like search on a list of "disjuncts must all be false" constraints
def falsifiable(insts, matrix, prims):
    """insts: list of atom tuples; matrix(vals)->bool. Is there a valuation making every instance false?"""
    val = {}
    order = []
    for a in insts:
        for p in a:
            if p not in order:
                order.append(p)

    def rec(i):
        for a in insts:
            if all(p in val for p in a) and matrix(tuple(val[p] for p in a)):
                return False
        if i == len(order):
            return True
        for v in (False, True):
            val[order[i]] = v
            if rec(i + 1):
                del val[order[i]]
                return True
            del val[order[i]]
        return False

    return rec(0)


def tuples(r, n):
    res, m = [], 1
    while len(res) < n:
        res += sorted(t for t in it.product(range(1, m + 1), repeat=r) if max(t) == m)
        m += 1
    return res[:n]


# J01 the numbering claim of S9, own code, also the bound n <= (n-1)s+1
ok = True
for r in (1, 2, 3, 4):
    for n, t in enumerate(tuples(r, 600), 1):
        ok &= max(t) <= n
        for s in (1, 2, 3):
            ok &= max(t) <= (n - 1) * s + 1
out("J01", ok, "n-th tuple uses only numbers <= n <= (n-1)s+1 (r<=4, first 600)")

# J02 one-place letters P,Q, prefix (Ex)(y): all 65536 matrices; D_n identity (n<=6) iff valid on <=4 things
atoms = 4  # P(x),Q(x),P(y),Q(y) -> index 8Px+4Qx+2Py+Qy
colour = list(range(4))  # a thing is its pair (P,Q)


def valid_mon(M):
    # valid in every domain iff for every nonempty set of colours some x has all y true
    for mask in range(1, 16):
        D = [c for c in range(4) if mask >> c & 1]
        if not any(all(M >> (4 * x + y) & 1 for y in D) for x in D):
            return False
    return True


def Dn_falsifiable(M, n):
    # colours c1..c_{n+1}; every link (c_i,c_{i+1}) falsifies the matrix
    cur = set(range(4))
    for _ in range(n):
        cur = {y for x in cur for y in range(4) if not M >> (4 * x + y) & 1}
    return bool(cur)


bad = [M for M in range(65536) if valid_mon(M) != any(not Dn_falsifiable(M, n) for n in range(1, 7))]
out("J02", not bad, f"monadic (Ex)(y), all 65536 matrices: valid iff some D_n (n<=6) identity; exceptions {len(bad)}")

# J03 r=2, s=1, one two-place letter: D_n identity => true in all models of 1..3 things; and falsifiability is nested
rng = random.Random(7)
slots = [(0, 0), (0, 1), (1, 0), (0, 2), (2, 0), (1, 2), (2, 1), (2, 2), (1, 1)]  # over (x1,x2,y)


def inst(t, y):
    a = (t[0], t[1], y)
    return tuple((a[i], a[j]) for i, j in slots)


def valid_fin(matrix, kmax=3):
    for k in range(1, kmax + 1):
        pairs = list(it.product(range(k), repeat=2))
        for v in range(1 << len(pairs)):
            R = {p for i, p in enumerate(pairs) if v >> i & 1}
            if not any(all(matrix(tuple((((x1, x2, y)[i]), ((x1, x2, y)[j])) in R for i, j in slots))
                           for y in range(k)) for x1 in range(k) for x2 in range(k)):
                return False
    return True


ok, nid, total = True, 0, 0
for trial in range(250):
    # matrix: random disjunction of 2-4 conjunctions of 1-2 literals over the nine atoms
    dnf = [[(rng.randrange(9), rng.random() < .5) for _ in range(rng.choice((1, 1, 2)))] for _ in range(rng.choice((2, 3, 4)))]
    f = lambda v, d=dnf: any(all(v[i] == s for i, s in c) for c in d)
    st = [inst(t, i + 2) for i, t in enumerate(tuples(2, 5))]
    fals = [falsifiable(st[:n], f, None) for n in range(1, 6)]
    ok &= all(fals[i] or not fals[i + 1] for i in range(4))
    total += 1
    if not all(fals):
        nid += 1
        ok &= valid_fin(f)
out("J03", ok and 0 < nid < total,
    f"(Ex1)(Ex2)(y), {total} random matrices: D_n identity (n<=5, {nid} cases) => valid on 1..3; falsifiability nested")


# J04 identity transfer of S13 on two formulas with =, domains 1..3: F(=) valid iff Cond(I)->F(I) valid
def check_eq(F):
    lhs, rhs = True, True
    for k in (1, 2, 3):
        R = range(k)
        for a in range(1 << k):
            A = [a >> i & 1 for i in R]
            lhs &= F(k, A, lambda x, y: x == y)
            for v in range(1 << (k * k)):
                I = lambda x, y, v=v, k=k: bool(v >> (x * k + y) & 1)
                cond = (all(I(x, x) for x in R)
                        and all(I(y, z) for x in R for y in R for z in R if I(x, y) and I(x, z))
                        and all(A[y] for x in R for y in R if A[x] and I(x, y)))
                if cond:
                    rhs &= F(k, A, I)
    return lhs == rhs


Fs = [lambda k, A, E: all(E(x, y) for x in range(k) for y in range(k)) or not all(E(x, y) for x in range(k) for y in range(k)),
      lambda k, A, E: all((not A[x]) or (not E(x, y)) or A[y] for x in range(k) for y in range(k)),
      lambda k, A, E: any(not A[x] for x in range(k)) or all(A[y] for y in range(k)),
      lambda k, A, E: all(E(x, y) for x in range(k) for y in range(k)) or any(not E(x, y) for x in range(k) for y in range(k))]
out("J04", all(check_eq(F) for F in Fs), "equality replaced by a congruence letter: validity agrees on domains 1..3 (4 formulas)")

# J05 K08 of the first reader: its 'safe over all sets' half cannot fail: replace Z by ANY set, it still passes
D = range(3)
allsets = [frozenset(c) for i in range(4) for c in it.combinations(D, i)]
failures = 0
for trial in range(5000):
    B = {S: rng.random() < .8 for S in allsets}
    Z = rng.choice(allsets)          # wrong Z, unrelated to the defining formula
    if all(B[S] for S in allsets) and not B[Z]:
        failures += 1
out("J05", failures == 0, "with an arbitrary Z in place of the defined one the all-sets half of K08 still cannot fail")
