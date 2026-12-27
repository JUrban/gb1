"""Referee's own checks (independent of proof/checks).  Finite instances only; none of them is the proof."""
import itertools as it, random
from fractions import Fraction as F

random.seed(7)


def out(k, ok, s):
    print(k, "PASS" if ok else "FAIL", s)


# J01  S15 on INFINITE sets (eventually periodic, so the sum is an exact rational)
def pset(pre, per, N):
    c = sum(F(1, 3 ** (i + 1)) for i, b in enumerate(pre) if b)
    block = sum(F(1, 3 ** (i + 1)) for i, b in enumerate(per) if b)
    c += F(1, 3 ** len(pre)) * block / (1 - F(1, 3 ** len(per)))
    bit = [(pre[i] if i < len(pre) else per[(i - len(pre)) % len(per)]) for i in range(N)]
    return c, bit


def recovered(c, p):
    t = F(1, 3 ** p)
    for w in range(1 << (p - 1)):
        s = sum((F(1, 3 ** j) for j in range(1, p) if w >> (j - 1) & 1), F(0))
        if s + t <= c <= s + t * F(3, 2):
            return True
    return False


ok, cnt = True, 0
for lp in range(0, 4):
    for lq in range(1, 4):
        for pre in it.product((0, 1), repeat=lp):
            for per in it.product((0, 1), repeat=lq):
                c, bit = pset(pre, per, 9)
                cnt += 1
                for p in range(1, 10):
                    ok &= recovered(c, p) == bool(bit[p - 1])
out("J01", ok, f"set recovered from the real for {cnt} eventually periodic (mostly infinite) sets, p<=9")


# J02  S14/S17 with a chain whose union is NOT attained: T_n={1..n}, c_n up to 1/2
def cn(n):
    return sum(F(1, 3 ** p) for p in range(1, n + 1))


ok = True
for y in range(1, 41):
    for x in range(1, y + 1):
        q = F(x, y)
        ok &= any(q < cn(n) for n in range(1, 25)) == (q < F(1, 2))
ok &= all(cn(n) < cn(n + 1) < F(1, 2) for n in range(1, 24))
out("J02", ok, "union of the cuts of an infinite increasing chain is the cut of its supremum (denominators <=40)")


# J03  S10/S11: the clauses up to rank n have one solution; atoms Seq,=,+,x mod 3, all of ~ & v -> (x) (Ex)
M = 3
S = list(it.product(range(M), repeat=2))
idx = {s: i for i, s in enumerate(S)}
atoms = [(o, i, j) for o in ("seq", "eq") for i in range(2) for j in range(2)]
atoms += [(o, i, j, k) for o in ("add", "mul") for i in range(2) for j in range(2) for k in range(2)]
levels = [atoms]
for n in range(1, 4):
    new = set()
    prev = [f for l in levels for f in l]
    while len(new) < 250:
        o = random.choice(["not", "and", "or", "imp", "all", "ex"])
        g = random.choice(levels[-1])
        if o == "not":
            new.add((o, g))
        elif o in ("all", "ex"):
            new.add((o, random.randrange(2), g))
        else:
            h = random.choice(prev)
            new.add((o, g, h) if random.random() < .5 else (o, h, g))
    levels.append(sorted(new, key=repr))
forms = [f for l in levels for f in l]


def atom(f, s):
    o = f[0]
    if o == "seq":
        return s[f[2]] == (s[f[1]] + 1) % M
    if o == "eq":
        return s[f[1]] == s[f[2]]
    if o == "add":
        return (s[f[1]] + s[f[2]]) % M == s[f[3]]
    return (s[f[1]] * s[f[2]]) % M == s[f[3]]


def step(X):
    Y = {}
    for f in forms:
        o = f[0]
        for s in S:
            if o in ("seq", "eq", "add", "mul"):
                v = atom(f, s)
            elif o == "not":
                v = not X[f[1], s]
            elif o == "and":
                v = X[f[1], s] and X[f[2], s]
            elif o == "or":
                v = X[f[1], s] or X[f[2], s]
            elif o == "imp":
                v = (not X[f[1], s]) or X[f[2], s]
            else:
                vs = [X[f[2], s[:f[1]] + (z,) + s[f[1] + 1:]] for z in range(M)]
                v = all(vs) if o == "all" else any(vs)
            Y[f, s] = v
    return Y


ends = []
for start in (lambda: False, lambda: True, lambda: random.random() < .5):
    X = {(f, s): start() for f in forms for s in S}
    for _ in range(4):
        X = step(X)
    ends.append(X)
out("J03", ends[0] == ends[1] == ends[2] and step(ends[0]) == ends[0],
    f"{len(forms)} formulas of rank <=3: from three different starts the clauses force the same table, a fixed point")


# J04  S19's premise as worded ('no finite list satisfies the axiom'): basic relation '=' alone.
# Every binary relation of the class and every A is invariant under all permutations, so a definable A(x) is empty or all.
ok = True
for n in (2, 3, 4, 5):
    D = range(n)
    eq = frozenset((x, x) for x in D)
    full = frozenset(it.product(D, D))
    K2 = [frozenset(), eq, full - eq, full]
    perms = list(it.permutations(D))
    ok &= all(frozenset((p[x], p[y]) for x, y in R) == R for R in K2 for p in perms)
    inv = [A for r in range(n + 1) for A in map(frozenset, it.combinations(D, r))
           if all(frozenset(p[x] for x in A) == A for p in perms)]
    ok &= sorted(map(len, inv)) == [0, n]
out("J04", ok, "with '=' alone the invariant predicates are empty and all: a finite list CAN satisfy the axiom")


# J05  S8 (answer.md section 3 'V is always in K'): an extensional P not given by a formula over K leaves a countable K
def union_has(q, cuts):  # q in the union of the admitted cuts below sqrt 2
    return any(q < a for a in cuts)


cuts = [F(a, b) for b in range(1, 150) for a in range(1, 2 * b) if a * a < 2 * b * b]
ok = True
for b in range(1, 30):
    for a in range(1, 2 * b):
        t = F(a, b)  # candidate member cut(t) of the countable class K = rational cuts
        if a * a < 2 * b * b:
            ok &= union_has(t, cuts)               # V has t, cut(t) has not
        else:
            w = max(cuts)
            ok &= w < t and not union_has(w, cuts)  # cut(t) has w, V has not
out("J05", ok, "analogue only: P='lies below an irrational' on a countable class of cuts gives V outside the class")


# J06  S18: binary relations are coded by unary predicates through a pairing on positive integers
def pair(x, y):
    return (x + y - 2) * (x + y - 1) // 2 + x


codes = [pair(x, y) for x in range(1, 60) for y in range(1, 61 - x)]
out("J06", len(set(codes)) == len(codes) and sorted(codes) == list(range(1, len(codes) + 1)),
    "pairing is one-to-one onto an initial segment (needed to reduce (ER) to the unary enumeration D)")
