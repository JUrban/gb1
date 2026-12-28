"""Script votes using the published H92 reader displays only."""

import json
import re
from collections import Counter

import predict111 as p

from formulas import plain_letters  # isort: skip

LETTER = re.compile(r"(FR|SC)?[A-Za-z]")


def alignment(pair):
    a, b = pair
    if len(a) != len(b):
        return ()
    diffs = []
    for x, y in zip(a, b, strict=True):
        if x == y:
            continue
        if not LETTER.fullmatch(x) or not LETTER.fullmatch(y) or x[-1] != y[-1]:
            return ()
        diffs.append((x, y))
    return tuple(diffs)


def vote(pair, context):
    """Three choices in order: letter-specific, all-or-none, pooled by script."""
    changes = alignment(pair)
    if not changes:
        return ("-", "-", "-")
    counts = Counter(s for eq in context for s in eq if LETTER.fullmatch(s))
    pooled = Counter()
    for token, count in counts.items():
        pooled[token[:-1]] += count
    xs, ys = zip(*changes, strict=True)

    def direction(x, y):
        return "A" if x > y else "B" if y > x else "-"

    exact = direction(sum(counts[t] for t in xs), sum(counts[t] for t in ys))
    uniform = direction(
        all(counts[t] for t in xs) and not any(counts[t] for t in ys),
        all(counts[t] for t in ys) and not any(counts[t] for t in xs),
    )
    style = direction(sum(pooled[t[:-1]] for t in xs), sum(pooled[t[:-1]] for t in ys))
    return exact, uniform, style


def predict(pages):
    for page in pages:
        for k, at in page.gaps.items():
            pair = page.pairs[k]
            x, y = map(plain_letters, pair)
            if x != y:
                continue
            unique = [eq for eq in page.context if plain_letters(eq) != x]
            yield dict(
                number=k,
                aligned=bool(alignment(pair)),
                earlier=vote(pair, page.context[:at]),
                later=vote(pair, page.context[at:]),
                both=vote(pair, page.context),
                excluded=vote(pair, unique),
                distant=[
                    vote(pair, o.context) for o in pages if abs(o.page - page.page) > 2
                ],
            )


def audit():
    return sorted(
        [
            x
            for i in (1, 2)
            for x in predict(p.parse((p.H92 / f"opus_{i}/pages.md").read_text()))
        ],
        key=lambda t: t["number"],
    )


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, separators=(",", ":")))
