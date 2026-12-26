"""Registered common-decision comparison on the remaining 81 development locations."""
from collections import Counter

from h19_agreement import agreement
from h19_score import section
from h19_packet import require

CLASSES = {"different": 51, "part": 30}


def qualifies(common, total):
    """Use integer margins, before rounding any fraction to decimal."""
    (a, b), (c, d) = common["table"]
    n = a+b+c+d
    require(n == common["common"] and 0 <= n <= total and total > 0, "Inconsistent coverage")
    expected = (a+b)*(a+c)+(c+d)*(b+d)
    return 2*n >= total and 10*(n*(a+d)-expected) >= n*n


def summarize(rows):
    names = dict(primary="chain", secondary="transcription", undecided="undecided")
    pairs = [(names[r["opus"]], names[r["sol"]]) for r in rows]
    return dict(agreement=agreement(pairs), **section(rows))


def report(rows):
    require(Counter(r["kind"] for r in rows) == CLASSES and
            {r["fold"] for r in rows} == {0, 1, 2}, "Different sample")
    subsets = {kind: summarize([r for r in rows if r["kind"] == kind]) for kind in CLASSES}
    folds = {str(f): summarize([r for r in rows if r["fold"] == f]) for f in range(3)}
    main = subsets["different"]
    matched = main["agreement"]["common_decisions"]
    a, b, _ = main["sides"]["sol"]
    _, _, up = subsets["part"]["sides"]["sol"]
    _, _, ud = main["sides"]["sol"]
    predictions = dict(chain_sixty=a+b > 0 and 5*a >= 3*(a+b), less_coverage_part=51*up > 30*ud)
    return dict(primary_pass=qualifies(matched, main["n"]), predictions=predictions,
                groups=subsets, folds=folds, all=summarize(rows))
