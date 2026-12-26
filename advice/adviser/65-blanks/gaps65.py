"""Can discarded words locate open spaces? Development counts only."""

import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from ceiling65 import probe

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "62-neighbours"))
from audit62 import costs, load, trace, words


def gaps(hyp, other):
    """All optimal deletions from other into each boundary of hyp.

    With the reference as other, precisely the words that improve an isolated
    insertion. With an earlier reading as other, possible requests for review.
    """
    prefix = costs(hyp, other)
    suffix = costs(hyp[::-1], other[::-1])
    return [
        {
            w
            for j, w in enumerate(other)
            if prefix[i][j] + 1 + suffix[-1 - i][-2 - j] == prefix[-1][-1]
        }
        for i in range(len(hyp) + 1)
    ]


def anchored(hyp, other):
    """Only a single surplus earlier word between fixed matches or row ends."""
    fixed = trace(hyp, other).fixed
    fixed[-1] = -1
    fixed[len(hyp)] = len(other)
    return [
        {other[fixed[i] - 1]}
        if i in fixed and i - 1 in fixed and fixed[i] - fixed[i - 1] == 2
        else set()
        for i in range(len(hyp) + 1)
    ]


def combine(a, b):
    return [u | v for u, v in zip(a, b, strict=True)]


def proposals(hyp, first, text):
    a = gaps(hyp, first)
    b = gaps(hyp, text)
    return {
        "optical": a,
        "text": b,
        "union": combine(a, b),
        "same word in both": [u & v for u, v in zip(a, b, strict=True)],
        "fixed union": combine(anchored(hyp, first), anchored(hyp, text)),
    }


def optional_cost(ref, hyp, offers):
    """Global Levenshtein minimum over at most one offer per gap."""

    def step(before, allowed):
        out = [before[0] + 1]
        for j, word in enumerate(ref, 1):
            out.append(
                min(before[j] + 1, out[-1] + 1, before[j - 1] + (word not in allowed))
            )
        return out

    assert len(offers) == len(hyp) + 1
    prev = list(range(len(ref) + 1))
    for i, candidates in enumerate(offers):
        if candidates:
            col = step(prev, candidates)
            prev = [min(a, b) for a, b in zip(prev, col, strict=True)]
        if i < len(hyp):
            prev = step(prev, {hyp[i]})
    return prev[-1]


def score(ref, hyp, offers, truth, base):
    marked = [i for i, p in enumerate(offers) if p]
    m = len(offers)
    hits = sum(bool(truth[i]) for i in marked)
    actual = sum(bool(offers[i] & truth[i]) for i in marked)
    rotated_locations = Fraction(len(marked) * sum(map(bool, truth)), m)
    rotated_hits = Fraction(sum(bool(s & t) for s in offers for t in truth), m)
    any_word = base - optional_cost(
        ref, hyp, [set(ref) if p else set() for p in offers]
    )
    bounded = base - optional_cost(ref, hyp, offers)
    assert 0 <= bounded <= any_word
    rollout = []
    count = 0
    alone = Counter(benefit=0, neutral=0, harm=0)
    for i, options in enumerate(offers):
        if len(options) == 1:
            count += 1
            w = next(iter(options))
            rollout.append(w)
            d = base - costs(hyp[:i] + [w] + hyp[i:], ref)[-1][-1]
            assert (d == 1) == (w in truth[i])
            alone[{-1: "harm", 0: "neutral", 1: "benefit"}[d]] += 1
        if i < len(hyp):
            rollout.append(hyp[i])
    return Counter(
        locations=len(marked),
        opportunities=hits,
        spelling_hits=actual,
        rotated_locations=rotated_locations,
        rotated_spellings=rotated_hits,
        joint_any=any_word,
        joint_offers=bounded,
        unambiguous=count,
        net_unique=base - costs(rollout, ref)[-1][-1],
        **alone,
    )


def row_review(strata):
    """Review every gap on a selected row. Control for fold and row length."""
    out = Counter()
    for counts in strata.values():
        n, picked = counts["n"], counts["picked"]
        out.update(
            selected=picked,
            all_with_opportunity=counts["useful"],
            selected_with_opportunity=counts["hit"],
            expected_rows=Fraction(picked * counts["useful"], n),
            gaps=counts["gaps"],
            all_sites=counts["sites"],
            expected_sites=Fraction(picked * counts["total"], n),
            gain=counts["gain"],
            expected_gain=Fraction(picked * counts["maximum"], n),
        )
    return out


def report():
    totals = Counter()
    by = {}
    folds = {}
    strata = {}
    for row in load():
        hyp = words(row.final)
        choices = proposals(hyp, words(row.initial), words(row.strict))
        ref = words(row.ref)
        base, required, _ = probe(ref, hyp)
        truth = gaps(hyp, ref)
        assert all(
            u <= v
            for u, v in zip(choices["fixed union"], choices["union"], strict=True)
        )
        max_gain = base - optional_cost(ref, hyp, [set(ref)] * len(truth))
        picked = any(choices["union"])
        targets = sum(map(bool, truth))
        strata.setdefault((row.fold, len(hyp)), Counter()).update(
            n=1,
            picked=picked,
            useful=targets > 0,
            hit=picked and targets > 0,
            gaps=picked * len(truth),
            sites=picked * targets,
            total=targets,
            gain=picked * max_gain,
            maximum=max_gain,
        )
        totals.update(
            rows=1,
            boundaries=len(truth),
            errors=base,
            opportunities=sum(map(bool, truth)),
            joint_any=max_gain,
        )
        for i in range(1, len(hyp)):
            fixed = (required >> (i - 1)) & 3 == 3
            eligible = max(len(hyp[i - 1]), len(hyp[i])) >= 3
            totals.update(
                internal=1,
                internal_improvable=bool(truth[i]),
                fixed_both=fixed,
                fixed_both_improvable=fixed and bool(truth[i]),
                fixed_eligible_improvable=fixed and eligible and bool(truth[i]),
            )
        for label, offers in choices.items():
            counts = score(ref, hyp, offers, truth, base)
            by.setdefault(label, Counter()).update(counts)
            if label == "union":
                folds.setdefault(row.fold, Counter()).update(counts)

    def rounded(d):
        return {
            k: {
                m: round(float(x), 3) if isinstance(x, Fraction) else x
                for m, x in v.items()
            }
            for k, v in d.items()
        }

    return {
        "panel": totals,
        "rules": rounded(by),
        "union_by_fold": rounded(folds),
        "row_review": rounded(
            {
                "all": row_review(strata),
                **{
                    str(f): row_review({k: v for k, v in strata.items() if k[0] == f})
                    for f in folds
                },
            }
        ),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
