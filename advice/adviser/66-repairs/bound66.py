"""Lower bounds on ambiguity from Alice's final H41 control margins alone."""

import json
from collections import Counter, defaultdict
from itertools import combinations

from audit66 import sources, trials
from inverse66 import analyze, inverse, symbols

QUOTAS = {
    "T": {"letter": 5, "bar": 1, "sign": 6},
    "M": {"letter": 6, "bar": 3, "sign": 5},
}


def counts():
    pools = defaultdict(set)
    for addr, layer, tex in sources():
        if not all(analyze(tex)):
            continue
        for kind, damage, _, _ in trials(tex):
            options = inverse(damage)
            assert options
            trees = {analyze(e.text)[0] for e in options}
            series = {symbols(e.text) for e in options}
            for key, n in [("tree", len(trees)), ("scoring sequence", len(series))]:
                if n == 1:
                    pools[key, layer, kind].add(addr[:2])
    out = {}
    for key in ("tree", "scoring sequence"):
        rows = {}
        total = 0
        bounds = {}
        for layer, by in QUOTAS.items():
            for kind, n in by.items():
                size = len(pools[key, layer, kind])
                lower = max(0, n - size)
                rows[layer + " " + kind] = {
                    "controls": n,
                    "rows permitting uniqueness": size,
                    "at least ambiguous": lower,
                }
                total += lower
            # For any subset of kinds the controls can only be assigned
            # to distinct rows in the union of their unique-source pools.
            # The page cap is an extra bound if every page has one unit.
            union_bound, page_bound = 0, 0
            for width in range(1, len(by) + 1):
                for subset in combinations(by, width):
                    group = set().union(*(pools[key, layer, k] for k in subset))
                    pages = Counter(p for p, r in group)
                    n = sum(by[k] for k in subset)
                    union_bound = max(union_bound, n - len(group))
                    page_bound = max(
                        page_bound, n - sum(min(3, v) for v in pages.values())
                    )
            bounds[layer] = {
                "distinct rows": union_bound,
                "also max three per page": page_bound,
            }
        assert sum(v["distinct rows"] for v in bounds.values()) >= total
        out[key] = {
            "by group": rows,
            "lower bound by kind": total,
            "joint lower bounds": bounds,
        }
    return out


if __name__ == "__main__":
    print(json.dumps(counts(), sort_keys=True, indent=2))
