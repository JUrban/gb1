"""Evaluator only. Preserve the row denominator and unresolved alignments."""

import json
import sys
from collections import Counter

from panel61 import HERE, archive, panel

sys.path.insert(0, str(HERE.parent / "55-neither"))
from cases55 import singles

PASSES = ("row", "page", "ink")


def distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        now = [i]
        for j, y in enumerate(b, 1):
            now.append(min(now[-1] + 1, prev[j] + 1, prev[j - 1] + int(x != y)))
        prev = now
    return prev[-1]


def common(a, b, c, i, j):
    left = singles(a, c).get(i)
    right = singles(b, c).get(j)
    if left is not None and left == right and len(c[left]) >= 2 and c[left].isalpha():
        return c[left]
    return None


def score_one(card, rows, refs, choices):
    q = card.site
    left, right = rows[q.row]["chain"], rows[q.row]["a1"]
    ref = refs[q.row]
    gold = common(left, right, ref, q.i, q.j)
    init = left[q.i]

    def cost(w):
        return distance(left[: q.i] + (w,) + left[q.i + 1 :], ref)

    old = cost(init)
    d = Counter(
        sites=1,
        ref_words=len(ref),
        chain_edits=old,
        possible_gain=old - min(map(cost, card.pair)),
        unresolved=int(gold is None),
        neither=int(gold is not None and gold not in card.pair),
    )
    all_choices = {"keep": init, "first": right[q.j], **choices}
    last = None
    for tag, w in all_choices.items():
        if w is not None and w not in card.pair:
            raise ValueError("outside the candidate list")
        correct = gold is not None and gold == w
        delta = cost(w or init) - old
        assert abs(delta) <= 1
        for measure, hit in (
            ("correct", correct),
            ("wrong", gold is not None and gold != w and w is not None),
            ("open", w is None),
            ("changed", w is not None and w != init),
            ("save", delta < 0),
            ("harm", delta > 0),
        ):
            d[tag + "_" + measure] += int(hit)
        if tag in PASSES:
            if last is not None:
                prev = all_choices[last]
                d[tag + "_revisions"] += int(w != prev)
                d[tag + "_gained"] += int(correct and prev != w)
                d[tag + "_lost"] += int(gold is not None and gold == prev and prev != w)
            last = tag
    return d


def report():
    rows, refs = archive(scoring=True)
    cards = panel(rows)
    results = {
        name: Counter()
        for name in ("all", "dispute", "agreement", "no_25_42", "auxiliary", "numerals")
    }
    preds = {k: json.loads((HERE / (k + ".json")).read_text()) for k in PASSES}
    assert all(len(v) == len(cards) for v in preds.values())
    for j, card in enumerate(cards, 1):
        choices = {k: v[j - 1] for k, v in preds.items()}
        d = score_one(card, rows, refs, choices)
        results["all"].update(d)
        results["dispute" if card.disputed else "agreement"].update(d)
        if j not in (25, 42):
            results["no_25_42"].update(d)
        if card.pair in (("haben", "hat"), ("werden", "wird")):
            results["auxiliary"].update(d)
        if card.pair == ("ii", "iii"):
            results["numerals"].update(d)
    return {"pages": len({c.site.row[1] for c in cards}), "results": results}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
