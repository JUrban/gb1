"""Check every selected link by intersecting all shortest paths."""

import json
import unittest
from collections import Counter, defaultdict
from itertools import product

import audit93 as a


def common_edges(x, y):
    # Save the common diagonal edges for the set of paths ending at each cell.
    paths = {(i, 0): (i, set()) for i in range(len(x) + 1)}
    paths.update({(0, j): (j, set()) for j in range(len(y) + 1)})
    for i, u in enumerate(x, 1):
        for j, v in enumerate(y, 1):
            cost, edges = paths[i - 1, j - 1]
            options = [(cost + (u != v), edges | {(i - 1, j - 1)})]
            for k in [(i - 1, j), (i, j - 1)]:
                cost, edges = paths[k]
                options.append((cost + 1, edges))
            best = min(d for d, _ in options)
            paths[i, j] = best, set.intersection(*(e for d, e in options if d == best))
    return paths[len(x), len(y)]


class TestEnding(unittest.TestCase):
    def test_filters(self):
        self.assertEqual(list(a.select(["wort", "wort"], ["worte"])), [])
        self.assertEqual(list(a.select(["wort."], ["worte"])), [])
        self.assertEqual(
            list(a.select(["mit", "andere"], ["mit", "anderen"]))[0],
            a.Site(1, 1, "add", "n", True, False),
        )
        self.assertEqual(list(a.select(["jede."], ["jeder."]))[0].panel, True)
        self.assertEqual(list(a.select(["dingen"], ["dinge"]))[0].direction, "drop")
        self.assertEqual(list(a.select(["du"], ["dur"])), [])
        self.assertEqual(list(a.select(["dingen"], ["dinger"])), [])

    def test_span(self):
        for context, want in [
            ("bei", True),
            ("zwischen", False),
            ("von a b", True),
            ("von a b c", False),
            ("mit a,", False),
        ]:
            x = context.split()
            self.assertEqual(a.shared_cue(x, x, len(x), len(x)), want)
        self.assertFalse(a.shared_cue(["aus", "diesen"], ["aus", "den"], 2, 2))

    def test_short(self):
        seq = [w for n in range(4) for w in product("xy", repeat=n)]
        for x, y in product(seq, repeat=2):
            self.compare(x, y)

    def compare(self, x, y):
        cost, edges = common_edges(x, y)
        self.assertEqual(cost, a.distance(x, y))
        self.assertEqual(
            edges,
            {(i, j) for i in range(len(x)) if (j := a.forced(x, y, i)) is not None},
        )

    def test_all(self):
        totals = Counter()
        details = a.audit()
        self.assertEqual(
            json.loads(json.dumps(details)),
            json.loads((a.HERE / "results.json").read_text()),
        )
        for _, _, _, text, x, y, sites, ref in a.decisions():
            self.compare(x, y)
            self.compare(y, text)
            original = common_edges(ref, y)[0]
            per_row = defaultdict(dict)
            for site in sites:
                for policy in a.policies(site):
                    group = "study_families" if site.panel else "other"
                    per_row[f"{group}/{policy}"][site.j] = x[site.i]
            for name, changes in per_row.items():
                new = [changes.get(i, w) for i, w in enumerate(y)]
                totals[name] += original - common_edges(ref, new)[0]
        for name, r in details["scores"].items():
            self.assertEqual(totals[name], r["net_saved"])
            self.assertEqual(sum(r["fold_net"]), r["net_saved"])
        self.assertEqual(details["baseline"]["final"], 466)
        self.assertEqual(details["scores"]["other/add_n_cue"]["sites"], 8)


if __name__ == "__main__":
    unittest.main()
