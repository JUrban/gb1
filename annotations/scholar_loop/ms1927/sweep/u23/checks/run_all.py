"""Checks for R226 (page 98, r03-r05). Own code, nothing imported from the ledger."""
import itertools


def report(k, ok, what):
    print(f"K{k:02d} {'PASS' if ok else 'FAIL'} {what}")


# K01: uniqueness, a resolution refutation from ground instances of (I)-(III).
# e, f: two values for the same A. Ae: A(e); Lef: e<=f; Ze: e=0; Q: e=f.
def cl(s):
    return frozenset(s.split())


prem = {
    "c1": cl("-Af Ae"),        # (I) for e, b=f
    "c2": cl("-Ae Af"),        # (I) for f, b=e
    "c3": cl("-Af Lef"),       # (II) for e, b=f
    "c4": cl("-Ae Lfe"),       # (II) for f, b=e
    "c5": cl("Ze Ae"),         # (III) for e
    "c6": cl("Zf Af"),         # (III) for f
    "c7": cl("-Lef -Lfe Q"),   # antisymmetry
    "c8": cl("-Ze -Zf Q"),     # equality: e=0, f=0 give e=f
    "c9": cl("-Q"),            # negated goal
}
steps = [  # name, parent with +atom or -atom, other parent, atom, stated result
    ("r1", "c7", "c9", "Q", "-Lef -Lfe"),
    ("r2", "r1", "c3", "Lef", "-Lfe -Af"),
    ("r3", "r2", "c4", "Lfe", "-Af -Ae"),
    ("r4", "r3", "c2", "Af", "-Ae"),
    ("r5", "c1", "r4", "Ae", "-Af"),
    ("r6", "c5", "r4", "Ae", "Ze"),
    ("r7", "c6", "r5", "Af", "Zf"),
    ("r8", "c8", "c9", "Q", "-Ze -Zf"),
    ("r9", "r8", "r6", "Ze", "-Zf"),
    ("r10", "r9", "r7", "Zf", ""),
]


def resolve(x, y, p):
    n = "-" + p
    if p in x and n in y:
        return (x - {p}) | (y - {n})
    if n in x and p in y:
        return (x - {n}) | (y - {p})
    return None


known = dict(prem)
ok = True
for name, a, b, p, res in steps:
    got = resolve(known[a], known[b], p)
    ok &= got is not None and got == cl(res)
    known[name] = cl(res)
report(1, ok and known["r10"] == frozenset(), "resolution refutation of e != f from (I)-(III): 10 steps checked, ends in the empty clause")


# values e < N that satisfy the chosen axioms for a set A of numbers below N
def values(A, N, use):
    out = []
    for e in range(N):
        good = True
        if 1 in use:
            good &= all(e in A for b in A)
        if 2 in use:
            good &= all(e <= b for b in A)
        if 3 in use:
            good &= e == 0 or e in A
        if good:
            out.append(e)
    return out


# K02: the least number with A, else 0, is the only value (sample of the general statement)
N = 12
ok = True
for m in range(2 ** N):
    A = {i for i in range(N) if m >> i & 1}
    ok &= values(A, N, {1, 2, 3}) == [min(A) if A else 0]
report(2, ok, f"all {2 ** N} sets of numbers below {N}: exactly one value, the least with A or 0 (sample)")

report(3, values({1}, 3, {2, 3}) == [0, 1], "without (I): A={1} admits the values 0 and 1")
report(4, values({1, 2}, 3, {1, 3}) == [1, 2], "without (II): A={1,2} admits the values 1 and 2")
report(5, values(set(), 3, {1, 2}) == [0, 1, 2], "without (III): A empty admits 0, 1, 2")
