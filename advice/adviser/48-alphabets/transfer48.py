"""How far can one confirmed alphabet choice travel in the H6 task?"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from letters48 import LENGTHS, STYLES, load

GROUPS = {
    "page": lambda a: a.page,
    "page_letter": lambda a: (a.page, a.base),
    "row": lambda a: (a.page, a.row),
    "row_letter": lambda a: (a.page, a.row, a.base),
    "packet_page_letter": lambda a: (a.half, a.page, a.base),
}


def prior(guide):
    by_base = defaultdict(Counter)
    for x in guide:
        by_base[x.base][x.style] += 1
    winners = {}
    for base, votes in by_base.items():
        top = [s for s, n in votes.items() if n == max(votes.values())]
        winners[base] = top[0] if len(top) == 1 else "plain"
    return winners


def groups(xs, key):
    grouped = defaultdict(list)
    for a in xs:
        grouped[key(a)].append(a)
    return list(grouped.values())


def inventory(xs):
    return {
        "capitals": len(xs),
        "bases": len({x.base for x in xs}),
        "styles": dict(Counter(x.style for x in xs)),
        "rows": len({(x.page, x.row) for x in xs}),
        "expressions": len({x.expr for x in xs}),
    }


def context(xs, guide):
    def count(g):
        styles = {a.style for a in g}
        letters = defaultdict(set)
        for a in g:
            letters[a.base].add(a.style)
        return (
            int(len(styles) > 1),
            len(g) if len(styles) > 1 else 0,
            sum(len(letters[a.base]) > 1 for a in g),
        )

    report = {}
    for name, key in {
        **GROUPS,
        "packet": lambda a: a.half,
        "packet_page": lambda a: (a.half, a.page),
        "expression": lambda a: a.expr,
    }.items():
        batches = groups(xs, key)
        cols = list(zip(*(count(g) for g in batches), strict=True))
        report[name] = {
            "groups": len(batches),
            "mixed_groups": sum(cols[0]),
            "capitals_in_mixed_groups": sum(cols[1]),
            "same_letter_contrast": sum(cols[2]),
        }
    examples = {(a.base, a.style) for a in guide}
    report["sheet"] = {
        "seen_in_style": sum((x.base, x.style) in examples for x in xs),
        "unseen_base": sum(all(b != x.base for b, s in examples) for x in xs),
        "same_letter_contrast": sum(
            any(b == x.base and s != x.style for b, s in examples) for x in xs
        ),
        "both_forms_on_sheet": sum(
            (x.base, x.style) in examples
            and any(b == x.base and s != x.style for b, s in examples)
            for x in xs
        ),
    }
    return report


def mistakes(pairs):
    wrong = [a for a, style in pairs if a.style != style]
    return {"errors": len(wrong), "expressions_wrong": len({a.expr for a in wrong})}


def compare(pairs, guess):
    return {
        "n": len(pairs),
        "expressions": len({a.expr for a, _ in pairs}),
        "copied": mistakes(pairs),
        "guide": mistakes([(a, guess.get(a.base, "plain")) for a, _ in pairs]),
    }


def assess(xs, guess, key):
    queries = groups(xs, key)
    others = []
    across = []
    expected = 0.0
    best = worst = largest = 0
    for g in queries:
        first = g[0]
        counts = Counter(a.style for a in g)
        expected += sum(n * (len(g) - n) for n in counts.values()) / len(g)
        best += len(g) - max(counts.values())
        for a in g[1:]:
            others.append((a, first.style))
            if a.expr != first.expr:
                across.append((a, first.style))
        # If a reviewer confuses a plain letter with Fraktur or conversely,
        # how many *additional unasked* errors follow? Test every other style
        # represented in this corpus. Never count the reviewer slip itself.
        rivals = [
            s for s in STYLES if s != first.style and any(a.style == s for a in xs)
        ]
        worst = max(
            worst, max([counts[first.style] - 1 - counts[s] for s in rivals], default=0)
        )
        largest = max(largest, len(g) - 1)
    return {
        "checks": len(queries),
        "unasked": compare(others, guess),
        "outside_first_expression": compare(across, guess),
        "fully_supplied_capital_expressions": len({a.expr for a in xs})
        - len({a.expr for a, _ in others}),
        "expected_errors_uniform_first": round(expected, 4),
        "constant_oracle_errors": best,
        "largest_number_of_copies": largest,
        "worst_extra_unasked_errors": worst,
    }


def counts(xs, guess):
    r = assess(xs, guess, GROUPS["page_letter"])
    return {
        "caps": len(xs),
        "checks": r["checks"],
        "transfer_errors": r["unasked"]["copied"]["errors"],
        "guide_errors_on_same": r["unasked"]["guide"]["errors"],
        "other_expression_n": r["outside_first_expression"]["n"],
        "other_expression_errors": r["outside_first_expression"]["copied"]["errors"],
        "other_expression_guide_errors": r["outside_first_expression"]["guide"][
            "errors"
        ],
    }


def evaluate(xs, guide):
    guess = prior(guide)
    baseline = {style: mistakes([(a, style) for a in xs]) for style in STYLES[:2]}
    baseline["guide"] = mistakes([(a, guess.get(a.base, "plain")) for a in xs])
    return {
        "target": inventory(xs),
        "no_capital_expressions": 76 - len({a.expr for a in xs}),
        "guide": inventory(guide),
        "contrast": context(xs, guide),
        "baseline": baseline,
        "review": {name: assess(xs, guess, key) for name, key in GROUPS.items()},
        "page_letter_per_page": {
            str(p): counts([a for a in xs if a.page == p], guess) for p in LENGTHS
        },
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--data",
        type=Path,
        help="Also verify against kit 44 projection of an existing private data directory",
    )
    print(json.dumps(evaluate(*load(ap.parse_args().data)), indent=2))
