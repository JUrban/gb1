"""Reproduce the two shuffled rosters at fea0e1f from the public 1929/30 index only."""

import random
from collections import Counter

from follow import GROUP
from packet import GROUPS, index


def renamed(groups, seed):
    rng = random.Random(seed)
    return {
        f"{sheet}{i:02d}": key
        for sheet, ids in groups.items()
        for i, key in enumerate(rng.sample(ids, len(ids)), 1)
    }


def main():
    lookup = index({**GROUPS, "F": GROUP})
    labels = {k: v["norm"] for k, v in lookup.items()}
    roster = {**renamed(GROUPS, 251225), **renamed({"F": GROUP}, 122527)}
    assert len(roster) == 60 and len(set(roster.values())) == 56
    assert roster["F01"] == (22, 16, 0) and roster["F14"] == (118, 1, 2)
    for name in ("D", "F"):
        q = (8, 25, 3) if name == "D" else (22, 16, 0)
        counts = Counter(
            labels[k] for tag, k in roster.items() if tag.startswith(name) and k != q
        )
        assert sum(counts.values()) == 19
        if name == "F":
            assert (
                counts["frage"] == 10 and counts["fragen"] == 1 and counts["frege"] == 2
            )
        else:
            assert sum(v for w, v in counts.items() if w.startswith("disjunktiv")) == 10
            assert counts["disjunktion"] == 2 and counts["distributiven"] == 2
        print(name, "excluding", q, sorted(counts.items()))
    for k in [
        (22, 16, 0),
        (118, 1, 2),
        (22, 20, 10),
        (31, 16, 0),
        (8, 25, 3),
        (8, 26, 3),
        (42, 4, 6),
        (42, 8, 9),
    ]:
        print(k, [tag for tag, key in roster.items() if k == key])


if __name__ == "__main__":
    main()
