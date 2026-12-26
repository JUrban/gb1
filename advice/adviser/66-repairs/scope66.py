"""Exploratory checks on unplanted tokens and the worker's new binding switch."""

import json
from collections import Counter, defaultdict

from audit66 import sources, trials
from inverse66 import analyze, edits, inverse, logic, sl, tables


def links(bernays):
    """Check the functions on both sides of the specific local comparisons."""
    text = {a: t for a, _, t in sources() if a[0] in (7, 10, 14)}

    def read(addr, checker=logic):
        return checker.parse(checker.from_tex(text[addr]))

    def repair(addr):
        (tree,) = {analyze(e.text)[0] for e in inverse(text[addr])}
        return tree

    seven = {}
    for i, base in ((6, (7, 6, 6)), (14, (7, 13, 1)), (15, (7, 13, 1))):
        addr = (7, i, 1)
        seven[str(i)] = {
            "as given": logic.equiv(read(base), read(addr)),
            "forced edit": logic.equiv(read(base), repair(addr)),
        }
    seven["edits agree with each other"] = logic.equiv(
        repair((7, 14, 1)), repair((7, 15, 1))
    )
    out = {"7": seven}
    for name, parser in (("default", logic), ("or first", bernays)):
        ten = read((10, 13, 3), parser)
        fourteen = read((14, 5, 1), parser)
        middle = read((14, 6, 1), parser)
        last = read((14, 8, 1), parser)
        assert fourteen[0] == last[0] == "imp" and fourteen[2] == last[2]
        out[name] = {
            "10.13 same as 10.12 first": logic.equiv(ten, read((10, 12, 1))),
            "14.05 antecedent same as 14.06": logic.equiv(fourteen[1], middle),
            "14.06 same as 14.08 antecedent": logic.equiv(middle, last[1]),
            "14.05 tautology": tables(fourteen),
            "14.05 counterexample": logic.counter(fourteen),
            "14.05 antecedent same as forced 14.06 edit": logic.equiv(
                fourteen[1], repair((14, 6, 1))
            ),
        }
    return out


def check():
    bernays = sl._logic()
    assert bernays.OR_FIRST is False
    bernays.OR_FIRST = True
    cases = defaultdict(Counter)

    def compare(group, tex):
        tree, valid, _ = analyze(tex)
        second = bernays.parse(bernays.from_tex(tex))
        new = tables(second)
        assert new == bernays.taut(second)
        out = cases[group]
        out["total"] += 1
        out["changed parse"] += tree != second
        out["changed function"] += not bernays.equiv(tree, second)
        out["lost tautology"] += valid and not new
        out["became tautology"] += (not valid) and new

    natural = Counter()
    for _, _, tex in sources():
        tree, valid, large = analyze(tex)
        if not tree:
            continue
        compare("parsed", tex)
        if not large:
            continue
        if valid:
            compare("eligible tautologies", tex)
            for k, damage, n, _ in trials(tex):
                for _ in range(n):
                    compare("damaged " + k, damage)
        else:
            # The text has no deliberate intervention. The formula might
            # be an example, a premise or a perfectly correct subformula.
            natural["total"] += 1
            strict = {analyze(e.text)[0] for e in inverse(tex)}
            broader = strict | {
                analyze(e.text)[0]
                for e in edits(tex, True)
                if e.kind == "letter" and analyze(e.text)[1:] == (True, True)
            }
            natural["any"] += bool(strict)
            natural["single"] += len(strict) == 1
            natural["single loses uniqueness"] += len(strict) == 1 and len(broader) > 1
            natural["any broader"] += bool(broader)
            natural["single broader"] += len(broader) == 1
    return {
        "unplanted large nonidentities": natural,
        "binding": cases,
        "local comparisons": links(bernays),
    }


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
