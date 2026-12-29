"""Exploratory tests with two manually supplied cross-page relationships."""

import json
from collections import Counter
from itertools import permutations, product

import numpy as np

from joint133 import compile_proofs, encode, joint, terms
from reader133 import HERE, inputs, logic132, oof
from score133 import metrics


def equivalent(left, right):
    return logic132.valid((left,), right) and logic132.valid((right,), left)


def interpretations(proof, skeleton, scores):
    """Both follow-ups concern three binary premises/conclusions in vertical order."""
    if len(proof.nodes) != 3 or len(proof.idx) != 6:
        raise ValueError(proof.nodes)
    for option in proof.options:
        readings = tuple(
            encode(skeleton[k], option[2 * i : 2 * i + 2])
            for i, k in enumerate(proof.nodes)
        )
        yield readings, int(option @ scores[proof.idx]), option


def mood(statement, pair):
    a, b = pair
    candidates = {
        "A": a + ">" + b,
        "E": "-" + pair,
        "I": "+" + pair,
        "O": "+" + a + b.lower(),
    }
    return next(
        (m for m, form in candidates.items() if equivalent(statement, form)), None
    )


def diagram_choices(coords, skeleton, scores, proofs):
    eligible = []
    skipped = []
    for proof in proofs:
        if not all(k.startswith("49.") and int(k[3:5]) >= 23 for k in proof.nodes):
            continue
        choices = []
        for readings, total, bits in interpretations(proof, skeleton, scores):
            letters = [
                mood(s, role)
                for s, role in zip(readings, ("MP", "MS", "SP"), strict=True)
            ]
            if None not in letters:
                choices.append(("".join(letters), total, bits))
        if choices:
            eligible.append((proof, choices))
        else:
            skipped.append(proof.nodes)
    eligible.sort(key=lambda pair: coords[pair[0].nodes[-1]][1])
    if len(eligible) != 4:
        raise ValueError("check diagram correspondence")
    return eligible, skipped


def vowel_scores():
    # Only raw shape scores of the next-page table, never its decoded readings.
    path = HERE.parent / "25-figures" / "visual.json"
    s = json.loads(path.read_text())["scores"]["3"]
    return [s[i : i + 3] for i in range(0, 12, 3)]


def assign(initial, diagrams, distinct=False, table=None):
    def value(assignment):
        vowel = 0
        if table is not None:
            for row, (word, _, _) in zip(table, assignment, strict=True):
                vowel += sum(round(d[k] * 1e6) for d, k in zip(row, word, strict=True))
        return vowel, sum(item[1] for item in assignment)

    options = product(*(choices for _, choices in diagrams))
    if distinct:
        options = (a for a in options if len({v[0] for v in a}) == len(a))
    best = max(options, key=value)
    result = initial.copy()
    for (proof, _), (_, _, bits) in zip(diagrams, best, strict=True):
        result[proof.idx] = bits
    return result, " ".join(word for word, _, _ in best)


def paired(initial, proofs, skeleton, scores, only_last):
    a, b = [
        next(p for p in proofs if label in p.nodes) for label in ("51.04a", "51.04b")
    ]
    pairs = product(
        interpretations(a, skeleton, scores), interpretations(b, skeleton, scores)
    )

    def allowed(pair):
        steps = list(zip(pair[0][0], pair[1][0], strict=True))
        return all(equivalent(*step) for step in (steps[-1:] if only_last else steps))

    options = list(filter(allowed, pairs))
    left, right = max(options, key=lambda pair: pair[0][1] + pair[1][1])
    result = initial.copy()
    result[a.idx], result[b.idx] = left[2], right[2]
    return result, len(options)


def evaluate():
    coords, labels, _ = logic132.read()
    skeleton = {k: v.upper() for k, v in labels.items()}
    slots, x, photos, graph = inputs(coords, skeleton)
    proofs = compile_proofs(skeleton, graph, slots)
    y = np.array([int(terms(labels[k])[side].islower()) for k, side in slots])
    scores = oof(x, y, photos)
    initial = joint(scores, proofs)
    diagrams, skipped = diagram_choices(coords, skeleton, scores, proofs)
    table = vowel_scores()
    idx = np.concatenate([p.idx for p, _ in diagrams])

    def correct(pred):
        return int((pred[idx] == y[idx]).sum())

    result = {
        "excluded": skipped,
        "base_terms": correct(initial),
        "eligible": [[p.nodes, [v[0] for v in group]] for p, group in diagrams],
    }
    for name, require, rows in [
        ("canonical", False, None),
        ("distinct", True, None),
        ("ordered_repeats_allowed", False, table),
        ("ordered", True, table),
    ]:
        pred, words = assign(initial, diagrams, require, rows)
        result[name] = (words, correct(pred))
    result["terms_by_permutation"] = dict(
        Counter(
            correct(assign(initial, diagrams, True, order)[0])
            for order in permutations(table)
        )
    )
    for label, last in (("same_conclusions", True), ("equivalent_steps", False)):
        after, n = paired(initial, proofs, skeleton, scores, last)
        result[label] = {
            "options": n,
            "changed": [
                [slots[i], int(after[i] == y[i])]
                for i in np.flatnonzero(initial != after)
            ],
        }
    combined = paired(
        assign(initial, diagrams, True, table)[0], proofs, skeleton, scores, False
    )[0]
    result["combined"] = metrics(combined, y, proofs, np.ones(len(y), dtype=bool))
    result["still_wrong"] = [slots[i] for i in np.flatnonzero(combined != y)]
    return result


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
