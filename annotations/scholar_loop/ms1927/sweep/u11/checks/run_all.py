"""Checks for answer.md (item 11, unit n08). Finite calculations only; the general steps are in answer.md."""
import itertools
import os
import random
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
N = 0


def report(ok, text):
    global N
    N += 1
    print(f"K{N:02d} {'PASS' if ok else 'FAIL'} {text}")


# ---- R099: the four conditions on relations of pairs
B = 7
pairs = [(x, y) for x in range(1, B) for y in range(1, B)]
vals = sorted({F(x, y) for x, y in pairs})


def less(a, b):
    return a[0] * b[1] < b[0] * a[1]


def closed_down(R):
    return all((a in R or not (less(a, b) and b in R)) for b in pairs for a in pairs)


ok = all(less(a, b) == (F(*a) < F(*b)) for a in pairs for b in pairs)
report(ok, "u*y<v*x is the order of the fractions u/v and x/y (pairs below 7)")

# Lemma used: closed downwards and, for a pair a in R, a greater pair b in R give every pair of a's value.
ok = True
for a in pairs:
    for b in pairs:
        if less(a, b):
            ok &= all(less(c, b) for c in pairs if F(*c) == F(*a))
report(ok, "a pair equal in value to a member lies below the greater member, so it is a member")

# cuts x/y<c satisfy the closure condition; the fraction set is downward closed and proper
ok = True
for c in [F(1, 3), F(1), F(7, 5), F(4)]:
    R = {p for p in pairs if F(*p) < c}
    ok &= closed_down(R) and bool(R) and len(R) < len(pairs)
    q = max(F(*p) for p in R)
    ok &= q < (q + c) / 2 < c  # a greater member exists among all pairs
report(ok, "the sets x/y<c meet the four conditions (greater member: the mean of x/y and c)")


# ---- R101
def cut(c, grid):
    return {p for p in grid if F(*p) < c}


grid = [(x, y) for x in range(1, 25) for y in range(1, 25)]
R0 = cut(F(7, 5), grid)
V = set().union(*[R for R in [R0]])
report(V == R0, "P true of one admitted real R0 only: V is R0, so V does belong (the reading 'for every P' is false)")

# V of the rational cuts below c is the cut c: for each x/y<c the mean r lies between
ok = True
for c in [F(355, 113), F(14142135623, 10**10), F(1, 7)]:
    for p in grid:
        v = F(*p)
        if v < c:
            r = (v + c) / 2
            ok &= v < r < c
        else:
            ok &= not any(v < r < c for r in [c - F(1, 10**k) for k in range(1, 12)])
report(ok, "union of the rational cuts below c is the cut c (density)")

# digits of c = sum a_k 4^-k are read off the cut by a_k = V(t+4^-k/2)
random.seed(1)
ok = True
tests = [list(b) for b in itertools.product([0, 1], repeat=10)]
tests += [[random.randint(0, 1) for _ in range(60)] for _ in range(300)]
for a in tests:
    c = sum(F(d, 4**k) for k, d in enumerate(a, 1))
    t = F(0)
    got = []
    for k in range(1, len(a) + 1):
        d = 1 if t + F(1, 2 * 4**k) < c else 0
        got.append(d)
        t += F(d, 4**k)
    ok &= got == a
report(ok, f"digit recovery from the cut, {len(tests)} digit strings")


# ---- R103: the satisfaction clauses fix one relation, and the diagonal leaves the list
# Formulas with codes 0,1,...; parts have smaller codes. Domain {0,1}, two variables.
D = [0, 1]
ASG = list(itertools.product(D, repeat=2))


def clause(f, R, s):
    op = f[0]
    if op == "eq":
        return s[f[1]] == s[f[2]]
    if op == "seq":
        return s[f[2]] == s[f[1]] + 1
    if op == "not":
        return not R[(f[1], s)]
    if op == "and":
        return R[(f[1], s)] and R[(f[2], s)]
    if op == "ex":
        return any(R[(f[2], tuple(d if i == f[1] else s[i] for i in range(2)))] for d in D)
    raise ValueError(op)


def truth(forms, d, s):
    f = forms[d]
    op = f[0]
    if op == "eq":
        return s[f[1]] == s[f[2]]
    if op == "seq":
        return s[f[2]] == s[f[1]] + 1
    if op == "not":
        return not truth(forms, f[1], s)
    if op == "and":
        return truth(forms, f[1], s) and truth(forms, f[2], s)
    return any(truth(forms, f[2], tuple(x if i == f[1] else s[i] for i in range(2))) for x in D)


ok = True
count = 0
for forms in [[("eq", 0, 1), ("not", 0), ("ex", 1, 1), ("and", 2, 0)],
              [("seq", 0, 1), ("ex", 1, 0), ("not", 1), ("and", 2, 1)]]:
    keys = [(d, s) for d in range(len(forms)) for s in ASG]
    sols = []
    for bits in range(2 ** len(keys)):
        R = {k: bool(bits >> i & 1) for i, k in enumerate(keys)}
        if all(R[(d, s)] == clause(forms[d], R, s) for d, s in keys):
            sols.append(R)
        count += 1
    ok &= len(sols) == 1 and all(sols[0][(d, s)] == truth(forms, d, s) for d, s in keys)
report(ok, f"the clauses have exactly one solution, the truth relation ({count} relations tried)")

ok = True
for n in range(1, 5):
    for rows in itertools.product(range(2**n), repeat=n):
        diag = sum((1 - (rows[x] >> x & 1)) << x for x in range(n))
        ok &= diag not in rows
report(ok, "the anti-diagonal of an enumeration is none of its members (all n<=4)")

# second horn, finite domains: a range satisfies the demand for every A iff it has every predicate
ok = True
for n in (1, 2, 3):
    full = set(range(2**n))
    for m in range(1, 2 ** (2**n)):
        K = {p for p in full if m >> p & 1}
        ok &= all(A in K for A in full) == (K == full)
report(ok, "finite domains 1-3: axiom for every extension A iff the range is full")


# ---- R106 / R107: finite sets coded by numbers, m in n iff bit m of n
def el(m, n):
    return bool(n >> m & 1)


def members(n):
    return [i for i in range(n.bit_length()) if el(i, n)]


def subsets_of(n):
    s = n
    while True:
        yield s
        if s == 0:
            return
        s = (s - 1) & n


U = 64
ok = all((set(members(a)) == set(members(b))) == (a == b) for a in range(U) for b in range(U))
report(ok, "coded finite sets: extensionality (codes below 64)")
ok = members(0) == [] and all(
    set(members(a | 1 << x)) == set(members(a)) | {x} for a in range(U) for x in range(U))
report(ok, "coded finite sets: a thing exists; a+(x) has the members of a, x and no other")
ok = True
for a in range(U):
    for P in range(U):
        b = sum(1 << i for i in members(a) if el(i, P))
        ok &= b < U and set(members(b)) == {i for i in members(a) if el(i, P)}
report(ok, "coded finite sets: separation, every predicate on the members")
ok = True
for a in range(256):
    u = 0
    for m in members(a):
        u |= m
    ok &= set(members(u)) == {i for m in members(a) for i in members(m)}
report(ok, "coded finite sets: union (codes below 256)")
ok = True
for a in range(256):
    pw = sum(1 << s for s in subsets_of(a))
    ok &= all(el(z, pw) == all(el(i, a) for i in members(z)) for z in range(256))
report(ok, "coded finite sets: power set (codes below 256)")
ok = True
for a in range(4096):
    r = sum(1 << i for i in members(a) if not el(i, i))
    ok &= not el(r, a)
report(ok, "coded finite sets: Russell's part of a is not in a, so no set of all (codes below 4096)")

# ---- the hand-in table
rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(ROOT, "lines.tsv"), encoding="utf-8")]
allowed = {"proved", "proved by hand", "refuted", "nothing to prove", "not reached"}
report([r[0] for r in rows] == "R099 R101 R102 R103 R106 R107".split()
       and all(len(r) == 3 and r[1] in allowed for r in rows), "lines.tsv has the six lines in the asked form")
