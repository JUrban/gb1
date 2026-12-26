"""An exploratory cross-reference. Can two imperfect passages constrain each other?"""

from __future__ import annotations

import argparse
import json
import re
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE),
    str(HERE.parent / "66-repairs"),
    str(HERE.parent / "67-formulas"),
]
from inverse66 import analyze, edits, logic
from roles67 import same_row

from compare76 import (
    catalog,
    fingerprint,
    frozen,
    labels,
    options,
    outside,
    public_rows,
    readers,
    trials,
)

# Post hoc for Bernays's own cross-reference. Omit struck passages.
II3 = re.compile(r"\bII\s*3\b|dritten Formel unter II\b")


def candidates(tex):
    """Keep an intact true reading and any true one-step neighbour in either direction."""
    pool = {tex}
    for backwards in (False, True):
        pool.update(e.text for e in edits(tex, inverse=backwards))
    return {t for z in pool for t, valid, _ in [analyze(z)] if t and valid}


def countercheck(tree):
    """Try all binary tables for &, keeping ordinary -> and or and both projections."""

    def ev(t, a, b, h):
        op = t[0]
        if op == "var":
            return {"A": a, "B": b}[t[1]]
        x, y = (ev(part, a, b, h) for part in t[1:])
        return {"imp": (not x or y), "or": (x or y), "and": h[x, y]}[op]

    bits = [False, True]
    cases = list(product(bits, repeat=2))
    good = []
    bad = []
    for values in product(bits, repeat=4):
        h = dict(zip(cases, values, strict=True))
        if any(h[a, b] and not (a and b) for a, b in cases):
            continue
        if not all(ev(tree, a, b, h) for a, b in cases):
            continue
        table = "".join(str(int(x)) for x in values)
        good.append(table)
        # Negation of the common antecedent rule II.3
        if any(
            (not x or a) and (not x or b) and x and not h[a, b]
            for x, a, b in product(bits, repeat=3)
        ):
            bad.append(table)
    return dict(allowed=good, falsifying_II3=bad)


def independent_agreement(text, planted, book):
    """Investigate all joint wrong unique matches on p.28, selected from the page table."""
    _, lookup = readers(text, planted)
    other = outside(lookup, 28)
    out = []
    for addr, tex in text.items():
        t, valid, eligible = analyze(tex)
        if addr[0] != 28 or not valid or not eligible:
            continue
        for _, damage, _, mass in trials(tex):
            candidates = options(damage)
            direct = {z for z in candidates if fingerprint(z) in book}
            lecture = {z for z in candidates if fingerprint(z) in other}
            if len(direct) != 1 or direct != lecture or t in direct:
                continue
            (wrong,) = direct
            rewrites = set()
            for source_addr, source in text.items():
                if (
                    source_addr[:2] == addr[:2]
                    and source_addr < addr
                    and r"\circ" in source
                ):
                    rewrites.add(analyze(source.replace(r"\circ", r"\lor"))[0])
            out.append(
                dict(
                    address=addr,
                    damage=logic.show(analyze(damage)[0]),
                    weight=str(mass),
                    wrong=logic.show(wrong),
                    pm=labels(book[fingerprint(wrong)]),
                    source=logic.show(t),
                    preceding_rewrite=sorted(
                        logic.show(z) for z in rewrites & candidates
                    ),
                )
            )
    return out


def report(book):
    text, _, planted, _ = frozen()
    # Compute controls before substituting all the interventions into the searchable text.
    stress = independent_agreement(text, planted, book)
    for item in planted:
        text[item.address] = item.damage
    # Retrieve adjacent expressions from the same frozen snapshot.
    anchors = []
    pool = {}
    for n, rows in public_rows():
        # Strip all math before searching for prose references.
        hits = [
            i
            for i, tag, t, _ in rows
            if tag in ("T", "M") and II3.search(re.sub(r"\$[^$]*\$", "", t))
        ]
        anchors.extend([n, i] for i in hits)
        for i, tag, t, _ in rows:
            if (
                tag not in ("T", "M")
                or "~~" in t
                or not any(abs(i - h) <= 3 for h in hits)
            ):
                continue
            for addr, z in text.items():
                if addr[:2] == (n, i) and analyze(z)[0]:
                    pool[addr] = candidates(z)
    # Join exact logical trees. Show all hits rather than choosing a winner by hand.
    links = []
    for a in sorted(pool):
        for b in sorted(pool):
            if a[0] >= b[0]:
                continue
            common = pool[a] & pool[b]
            if not common:
                continue
            links.append(
                dict(
                    a=a,
                    b=b,
                    sizes=[len(pool[a]), len(pool[b])],
                    both={
                        logic.show(t): labels(book.get(fingerprint(t), []))
                        for t in common
                    },
                )
            )
    x = (28, 3, 1)
    y = (41, 7, 1)
    shared = pool[x] & pool[y]
    # Deliberately selected case and control, with different uses of the following line.
    checks = {logic.show(t): countercheck(t) for t in shared}
    damaged = next(item for item in planted if item.address == (24, 28, 2))
    four = options(damaged.damage)
    return dict(
        p28_joint_errors=stress,
        II3_anchors=anchors,
        parseable=len(pool),
        links=links,
        table_checks=checks,
        p24_instance=sorted(logic.show(t) for t in same_row(four, text[24, 28, 3])),
        p24_book=sorted(logic.show(t) for t in four if fingerprint(t) in book),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--books", type=Path, required=True)
    print(json.dumps(report(catalog(cli.parse_args().books)), sort_keys=True, indent=2))
