"""Referee checks for g06.  Own code; finite cases only, except the text look-ups."""
import itertools as it
import os
import re

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def report(name, ok, text):
    print(f"{name} {'PASS' if ok else 'FAIL'} {text}")


# J01 Seq as a RELATION (not assumed to be a function), axioms 1-3 of page 5: no model on 1-4 things
def models(n, use3=True):
    R = range(n)
    count = 0
    for mask in range(1 << (n * n)):
        succ = [[y for y in R if mask >> (x * n + y) & 1] for x in R]
        if any(len(s) != 1 for s in succ):                 # axiom 1
            continue
        f = [s[0] for s in succ]
        if len([y for y in R if y not in f]) != 1:         # axiom 2
            continue
        if use3 and any(f[a] == f[b] for a in R for b in R if a != b):
            continue
        count += 1
    return count


with3 = [models(n) for n in range(1, 5)]
without3 = [models(n, False) for n in range(1, 5)]
report("J01", with3 == [0] * 4 and any(without3), f"relational search 1-4 things: models {with3}, without axiom 3 {without3}")

# J02 the reader's K06 cannot fail: its two predicates exclude each other for ANY tuple, function or not
ok = True
for n in range(1, 6):
    for f in it.product(range(8), repeat=n):               # values outside the domain included
        inj = len(set(f)) == n
        omits = len(set(f)) < n
        ok &= not (inj and omits)
report("J02", ok, "K06's 'not (inj and omits)' holds even for non-maps of the domain: a tautology, no test of S14")

# J03 S16: no nonempty table on 1-4 things is commutative, associative and has x+y != x
found = 0
for n in (1, 2, 3, 4):
    R = range(n)
    cells = [(x, y) for x in R for y in R if x <= y]
    choices = [[v for v in R if v != x and v != y] for x, y in cells]   # x+y differs from x and from y
    for vals in it.product(*choices):
        t = {}
        for (x, y), v in zip(cells, vals):
            t[x, y] = t[y, x] = v
        if all(t[t[x, y], z] == t[x, t[y, z]] for x in R for y in R for z in R):
            found += 1
report("J03", found == 0, "S16: no commutative associative table with x+y != x on 1-4 things")

# J04 S16's map in a model unlike the fractions: pairs of positive integers under componentwise addition
D = list(it.product(range(1, 6), repeat=2))
add = lambda a, b: (a[0] + b[0], a[1] + b[1])
ok = True
for E in D:
    img = [add(m, E) for m in D]
    ok &= len(set(img)) == len(D) and E not in img
report("J04", ok, "S16's map M -> M+E is one-to-one and omits E in (positive integers)^2, where property 3 fails")

# J05 pages 31-32 with arrangements of UNEQUAL length: k things counted, m distinct names (the case S13 leaves out)
ok = True
short = 0
for k in range(1, 7):
    for m in range(1, k + 1):
        for b in it.permutations(range(k), m):
            a = list(range(k))
            for i in range(m):
                j = a.index(b[i])
                a[i], a[j] = a[j], a[i]
            ok &= tuple(a[:m]) == b
            if m < k:
                short += 1
                ok &= a[m] not in b          # a thing with number m+1 that b has not listed
report("J05", ok and short > 0, f"m<k: a thing is left over after m interchanges ({short} cases); the case closes, but must be said")

# J06 where the lecture names the finite induction
txt = open(os.path.join(TOP, "units/n02/whole.md"), encoding="utf-8").read()
pages = dict(zip([int(p) for p in re.findall(r"^## Page (\d+)", txt, re.M)],
                 re.split(r"^## Page \d+", txt, flags=re.M)[1:]))
where = [p for p, t in pages.items() if re.search(r"anschauliche\s+induktion", t)]
report("J06", where == [58], f"'anschauliche Induktion' is on page {where}; answer.md says page 59")

# J07 page 24 has a further argument (the examples lean on the completed number series) that S2-S8 do not report
has = "vorstellung von der fertigen unendlichen zahlenreihe" in pages[24]
ans = open(os.path.join(TOP, "proof/answer.md"), encoding="utf-8").read()
steps = open(os.path.join(TOP, "proof/steps.tsv"), encoding="utf-8").read()
s8 = [l for l in steps.splitlines() if l.startswith("S8\t")][0]
report("J07", has and "r13" not in s8 and "presuppose" not in ans, "p024 r13-r15 is on the page and not in the reader's account")

# J08 page 9 itself says every magnitude has a greater one (part of S16's content is on the page)
report("J08", "grösse eine grössere gibt" in pages[9], "p009: from 1) there is a greater magnitude to each")
