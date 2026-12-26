"""Recalculate row costs jointly. The two passes sometimes offered two slots on one row."""

import json
from collections import Counter, defaultdict
from itertools import product

from foils61 import AUX, candidates
from more61 import extra
from panel61 import HERE, archive, panel, select
from score61 import distance


def lexical(seq):
    return tuple(w for w in seq if any(c.isalpha() for c in w))


def proposed(edited, slots, mode):
    for i, (pair, reply) in slots.items():
        if mode == "reader":
            edited[i] = reply or edited[i]
        elif mode == "flip":
            edited[i] = pair[1 - pair.index(edited[i])]
        elif mode in ("plural", "singular"):
            edited[i] = pair[int(mode == "singular")]
        else:
            raise ValueError(mode)
    return edited


def report():
    rows, ref = archive(scoring=True)
    groups, _ = select(rows, "a1")
    index = {f: candidates(rows, groups["dispute"], f, 1, True) for f in range(3)}
    expected = {
        (k, i)
        for k, v in rows.items()
        for i, w in enumerate(v["chain"])
        if w in index[k[0]]
    }
    cards = panel(rows)
    slots = defaultdict(dict)
    for name, questions in (("page", cards), ("extra", extra(rows, cards))):
        answers = json.loads((HERE / (name + ".json")).read_text())
        for card, y in zip(questions, answers, strict=True):
            if card.pair not in AUX:
                continue
            q = card.site
            assert (y is None or y in card.pair) and q.i not in slots[q.row]
            slots[q.row][q.i] = (card.pair, y)
    assert {(k, i) for k, options in slots.items() for i in options} == expected
    out = {
        "sites": len(expected),
        "rows_with_offers": len(slots),
        "pages_with_offers": len({k[1] for k in slots}),
    }
    for name, transform in (("all", tuple), ("letters", lexical)):
        tally = Counter()
        for k, row in rows.items():
            original = row["chain"]
            r = transform(ref[k])
            options = slots.get(k, {})
            old = distance(r, transform(original))
            tally.update(rows=1, before=old, reference_tokens=len(r))
            # Independent enumeration of all word combinations, retaining defaults elsewhere.
            best = min(
                distance(r, transform(seq))
                for seq in product(
                    *(
                        options[i][0] if i in options else (w,)
                        for i, w in enumerate(original)
                    )
                )
            )
            tally["possible"] += old - best
            for policy in ("reader", "flip", "singular", "plural"):
                new = proposed(list(original), options, policy)
                d = distance(r, transform(new)) - old
                tally[policy + "_changes"] += sum(
                    x != y for x, y in zip(original, new, strict=True)
                )
                tally[policy + "_gains"] += max(-d, 0)
                tally[policy + "_losses"] += max(d, 0)
                tally[policy + "_after"] += old + d
                tally[policy + "_cleaned"] += int(old > 0 and old + d == 0)
                tally[policy + "_spoiled"] += int(old == 0 and d > 0)
        out[name] = tally
    return out


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
