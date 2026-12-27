"""Referee's own checks for g06. Finite cases and text look-ups only; no code of the first reader is used."""
import itertools as it
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def rep(name, ok, text):
    print(f"{name} {'PASS' if ok else 'FAIL'} {text}")


def maps(n):
    return it.product(range(n), repeat=n)


# J01 page 5, axioms 1, 2 (exactly one non-successor), 3: no model on 1..6 things
found = 0
for n in range(1, 7):
    for f in maps(n):
        if len({x for x in range(n) if x not in f}) == 1 and len(set(f)) == n:
            found += 1
rep("J01", found == 0, "no successor map on 1..6 things has axioms 1, 2, 3 of page 5")

# J02 the lemma S14 leans on: a one-to-one map of a finite system into itself leaves no thing out
ok = all(set(f) == set(range(n)) for n in range(1, 7) for f in maps(n) if len(set(f)) == n)
rep("J02", ok, "one-to-one maps on 1..6 things are onto")


def mag_234(dom, add):
    """axioms 2, 3, 4 of page 9 on a finite domain with a total operation"""
    ac = all(add[a, b] == add[b, a] for a in dom for b in dom) and all(
        add[add[a, b], c] == add[a, add[b, c]] for a in dom for b in dom for c in dom)
    irr = all(add[a, b] != a for a in dom for b in dom)
    tri = all(any(a == add[b, g] for g in dom) or any(b == add[a, g] for g in dom)
              for a in dom for b in dom if a != b)
    return ac and irr and tri


# J03 S16 as cited (axioms 2-4): the empty system satisfies them and is finite
rep("J03", mag_234((), {}), "the empty system meets axioms 2-4 of page 9: S16 needs that a magnitude exists")

# J04 with a magnitude present and axiom 1 there is no finite model up to 3
found = 0
for n in (1, 2, 3):
    pairs = list(it.product(range(n), repeat=2))
    for t in it.product(range(n), repeat=n * n):
        found += mag_234(range(n), dict(zip(pairs, t)))
rep("J04", found == 0, "no non-empty table on 1..3 things meets axioms 1-4")

# J05 S16 without axiom 1 (sum may fall outside): one thing x with x+x = y meets 3 and 4
dom, add = ("x",), {("x", "x"): "y"}
ok = all(add[a, b] != a for a in dom for b in dom) and not [(a, b) for a in dom for b in dom if a != b]
rep("J05", ok, "without closure a one-thing system meets 3 and 4: axiom 1 is used and not cited")

# J06 pages 31-32: two enumerations of one collection, each without repetition and exhaustive; both directions
ok = True
for n in range(1, 7):
    things = range(n)
    for b in it.permutations(things):
        num = list(things)
        for i, x in enumerate(b):
            j = num.index(x)
            num[i], num[j] = num[j], num[i]
        ok &= num == list(b) and len(num) == n
rep("J06", ok, "interchanges turn the first enumeration into any exhaustive second one, 1..6 things")

# J07 first reader's K10: its clause for a fixed domain is true for every domain and predicate (cannot fail)
ok = all(any(z in q for z in d) or all(z not in q for z in d)
         for n in range(0, 4) for d in [range(n)]
         for r in range(n + 1) for q in it.combinations(range(n), r))
rep("J07", ok, "'some or none' on a fixed domain is a tautology")

# J08 text: page 21 speaks of the axioms of number theory without restriction; page 6 names finite systems
txt = open(os.path.join(HERE, "..", "units", "n02", "whole.md"), encoding="utf-8").read()
pages = {int(m.group(1)): m.group(2) for m in re.finditer(r"## Page (\d+)\n(.*?)(?=\n## Page |\Z)", txt, re.S)}
p21 = " ".join(pages[21].split())
p6 = " ".join(pages[6].split())
ok = "die axiome der zahlentheorie uns direkt klar" in p21 and "drei" not in p21 and "wenn 2) weggelassen" in p6
rep("J08", ok, "page 21: 'the axioms of number theory' (not three); page 6: without axiom 2 a finite system")
