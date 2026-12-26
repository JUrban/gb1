"""How specific is a row match? Compare H39's helper to forced word links on H51's public proxy."""

import json
import sys
from collections import Counter, defaultdict

from geometry71 import HERE, ROOT

sys.path[:0] = [str(ROOT / "scripts"), str(HERE.parent / "68-witness")]
import h39_upstream as upstream
from panel68 import sites, vote

from score71 import load


def rank(masked, lines, r):
    """Classify the supplied row, keeping positive ties separate."""
    ctx = Counter(upstream.words(masked))
    values = [
        sum((ctx & Counter(upstream.words(line["lm_text"]))).values()) for line in lines
    ]
    if not values[r]:
        return "zero"
    if values[r] < max(values):
        return "below_best"
    return "tie" if values.count(values[r]) > 1 else "unique"


def check():
    rows, refs = load()
    pages = defaultdict(list)
    for row in rows:
        pages[row.page].append({"lm_text": " ".join(row.first)})
    index = Counter()
    out = defaultdict(Counter)
    for row in rows:
        lines = pages[row.page]
        r = index[row.page]
        index[row.page] += 1
        assert lines[r]["lm_text"] == " ".join(row.first)
        for s in sites(row.final, refs[row.address]):
            a, b = s.pair
            ctx = " ".join((*row.final[: s.i], "⟦?⟧", *row.final[s.i + 1 :]))
            which = rank(ctx, lines, r)
            match = upstream.located(ctx, lines, r)
            assert match == (which in ("unique", "tie"))
            present = upstream.upstream({"A": a, "B": b}, lines, r)
            aligned = vote(s, row.first)
            for label in ("all", which, "accepted" if match else "rejected"):
                c = out[label]
                c["pairs"] += 1
                c["both_in_row"] += int(present["A"] == present["B"] == "decoded row")
                for side, name in (("A", "final"), ("B", "reference")):
                    if present[side] == "decoded row":
                        c[name + "_in_row"] += 1
                        c[name + "_located_" + aligned] += 1
                    else:
                        assert aligned != side.lower()
    return out


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
