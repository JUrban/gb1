"""Extension of the page reading to remaining auxiliary pairs. Reader mode has no key."""

import argparse
import json
from collections import Counter
from pathlib import Path

from foils61 import candidates
from panel61 import HERE, Card, Pair, archive, lines, panel, private, select
from score61 import distance


def extra(rows, cards):
    groups, _ = select(rows, "a1")
    index = {f: candidates(rows, groups["dispute"], f, 1, True) for f in range(3)}
    seen = {(card.site.row, card.site.i) for card in cards}
    duplicate = {(q.row, q.i) for q in groups["same"]}
    out = []
    for k in sorted(rows):
        for i, w in enumerate(rows[k]["chain"]):
            if (k, i) in seen or w not in index[k[0]]:
                continue
            options = tuple(sorted([w, *index[k[0]][w]]))
            assert len(options) == 2
            # Only the chain index is used for this extension.
            out.append(Card(options, Pair(k, i, -1), (k, i) not in duplicate))
    assert len(out) == len({v.site.row for v in out}) == 27
    return out


def report():
    rows, ref = archive(scoring=True)
    cards = panel(rows)
    seen = {c.site.row[1] for c in cards}
    out = extra(rows, cards)
    replies = json.loads((HERE / "extra.json").read_text())
    tally = {
        k: Counter(sites=0, changes=0, abstain=0, save=0, harm=0, possible=0)
        for k in ("all", "seen_page", "further_page", "agreement", "not_agreement")
    }
    for c, y in zip(out, replies, strict=True):
        q = c.site
        k = q.row
        a = rows[k]["chain"]
        old = a[q.i]
        if y is not None and y not in c.pair:
            raise ValueError("outside choices")

        def cost(word, k=k, a=a, q=q):
            return distance(ref[k], a[: q.i] + (word,) + a[q.i + 1 :])

        base = cost(old)
        d = cost(y or old) - base
        for tag in (
            "all",
            "seen_page" if k[1] in seen else "further_page",
            "not_agreement" if c.disputed else "agreement",
        ):
            tally[tag].update(
                sites=1,
                changes=int(y is not None and y != old),
                abstain=int(y is None),
                save=int(d < 0),
                harm=int(d > 0),
                possible=base - min(map(cost, c.pair)),
            )
    return tally


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", type=Path)
    opts = ap.parse_args()
    if opts.sheet:
        rows, _ = archive()
        with private(opts.sheet).open("x", encoding="utf-8") as f:
            for s in lines(rows, extra(rows, panel(rows)), True):
                print(s, file=f)
    else:
        print(json.dumps(report(), sort_keys=True, indent=2))
