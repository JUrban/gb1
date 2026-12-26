"""Exploratory tests of the three cases where a unique nearest answer failed."""

import json
import sys
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "66-repairs"))
from inverse66 import logic

from compare67 import PLANT, analyze, galleries, index, predictions, read
from controls67 import token_body


def unlift(tree):
    """Recover X -> Y from (Y -> Z) -> (X -> Z), exactly as written."""
    match tree:
        case ("imp", ("imp", y, z1), ("imp", x, z2)) if z1 == z2:
            return ("imp", x, y)
    return None


def same_row(candidates, following):
    example = token_body(following).split("=")[0].strip()
    tree = analyze(example)[0]
    assert tree
    return {t for t in candidates if logic.instance_of(tree, t) is not None}


def group_one(tex):
    body = tex.split(r"\begin{array}{lr}")[1].split(r"\end{array}")[0]
    trees = {analyze(t.strip())[0] for t in body.split(r"\\")}
    assert None not in trees and len(trees) == 4
    return trees


def look_ahead(candidates, second, later):
    """Match two distinct projections to the pair of consequences, order free."""
    pair = tuple(map(unlift, later))
    assert all(pair)
    return {t for t in candidates if (t, second) in set(permutations(pair))}


def apply_roles(options, context):
    """Context omits every intervention address. Choice of links is retrospective."""
    a, b, c = (24, 28, 2), (28, 4, 6), (28, 8, 1)
    assert set(options) == {a, b, c}
    group = group_one(context[22, 5, 1])
    right = analyze(context[28, 9, 1])[0]
    late = [analyze(context[28, row, 1])[0] for row in (11, 12)]
    # Before assigning the second consequence to the intact second projection.
    possible = options[c] & set(map(unlift, late))
    matched = look_ahead(options[c], right, late)
    # Separate reading forward from the substitution at r07.
    _, x, y = analyze(context[28, 7, 3])[0]
    z = analyze(context[28, 7, 5])[0]
    projected = {("imp", x, z), ("imp", y, z)}
    assert projected == set(map(unlift, late))
    return {
        a: {"next token is an instance": same_row(options[a], context[24, 28, 3])},
        b: {"one of group I": options[b] & group},
        c: {
            "later rows without pairing": possible,
            "paired with 28.09": matched,
            "paired with the other projection instead": look_ahead(
                options[c], ("imp", x, z), late
            ),
        },
    }


def check():
    text, _, items, _ = read()
    omit = {x.address for x in items}
    examples = galleries(text, index(PLANT), omit)
    options = {}
    mistakes = {}
    for x in items:
        candidates, choices = predictions(x.damage, examples)
        local = choices[x.unit]
        gold = analyze(x.original)[0]
        if len(local) == 1 and gold not in local:
            options[x.address] = candidates
            mistakes[x.address] = (x, gold, next(iter(local)))
    tests = apply_roles(options, {k: t for k, t in text.items() if k not in omit})
    out = {}
    for addr, criteria in tests.items():
        x, gold, predicted = mistakes[addr]
        out[x.label] = {
            "source": logic.show(gold),
            "damaged": logic.show(analyze(x.damage)[0]),
            "local choice": logic.show(predicted),
            "verbatim tree locations in unit": [
                list(a)
                for a, t in text.items()
                if a not in omit
                and a[0] in index(PLANT)[x.unit]
                and analyze(t)[0] == predicted
            ],
            "candidates": sorted(map(logic.show, options[addr])),
            "survivors": {
                label: sorted(map(logic.show, keep)) for label, keep in criteria.items()
            },
        }
    return out


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
