"""Diagnostic only. Permit an exact 2:1 or 1:2 match in the excerpt alignment."""

import json
import re

from score59 import PAGES, apply, key, machine, pieces, rendered, sites, words

COMPOUNDS = {"cut", "system", "natural"}


def clear_pairs(line):
    """Allowed boundaries as the zero-based index of the second reading word."""
    previous = False
    count = 0
    links = set()
    for chunk in re.sub(r"\[([^\[\]]+?)\?\]", r"\1", line).split():
        current = words(chunk)
        if current and previous and chunk[0].isalpha():
            links.add(count)
        previous = bool(current and chunk[-1].isalpha())
        count += len(current)
    assert count == len(words(line))
    return links


def cost(ref, hyp, joins=(), splits=False, cuts=2, gap=15):
    """Free overhangs and up to two interior skips as in score1927.pieces.

    Allowed joins name positions in hyp. Splits, if enabled, can match any two
    consecutive words in ref. There are no cascades or fuzzy character matches.
    """
    n, m = len(ref), len(hyp)
    inf = m + n + 1
    prev = [[0] * (m + 1)] + [[inf] * (m + 1) for _ in range(cuts)]
    older = None
    pairs = [None] + [hyp[j - 1] + hyp[j] if j in joins else None for j in range(1, m)]
    for i, token in enumerate(ref, 1):
        cur = [[inf] * (m + 1) for _ in range(cuts + 1)]
        both = ref[i - 2] + token if splits and i >= 2 else None
        for k, row in enumerate(cur):
            past = prev[k]
            row[0] = i if k == 0 else inf
            for j, word in enumerate(hyp, 1):
                value = min(past[j] + 1, past[j - 1] + (word != token))
                if pairs[j - 1] == token:
                    value = min(value, past[j - 2])
                if both == word:
                    value = min(value, older[k][j - 1])
                row[j] = value
            low = inf
            for j in range(1, m + 1):
                if k and i < n and j >= gap:
                    low = min(low, cur[k - 1][j - gap])
                row[j] = min(row[j], low, row[j - 1] + 1)
        older, prev = prev, cur
    return min(map(min, prev))


def report():
    refs = key()
    bypage = {}
    for p in PAGES:
        ref = refs[p]
        hyp = machine(p)
        loc = sites(p, hyp)
        edits = [(i, j, c[0]) for k, (i, j, c) in loc.items() if k in COMPOUNDS]
        merged = apply(hyp, edits)
        assert "".join(hyp) == "".join(merged)
        strict = cost(ref, hyp)
        assert strict == pieces(ref, hyp, 2, 15)[0]
        clear = clear_pairs(rendered(p))
        bypage[p] = {
            "strict": strict,
            "three_predictions": cost(ref, merged),
            "clear_joins": cost(ref, hyp, clear),
            "all_joins": cost(ref, hyp, range(1, len(hyp))),
            "all_splits": cost(ref, hyp, splits=True),
            "either": cost(ref, hyp, range(1, len(hyp)), True),
            "either_after_three": cost(ref, merged, range(1, len(merged)), True),
        }
    return {
        "pages": bypage,
        "total": {k: sum(row[k] for row in bypage.values()) for k in bypage[2]},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
