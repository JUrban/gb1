"""Independent controls and checks of the public replay at f74672d4."""

import unittest
from itertools import product
from random import Random

import decisions74 as a
import drafts74 as d
import gaps74 as g


def slot(page, index, left=(), right=(), struck=True):
    return d.Window((page, 1, index + 1), 0, index, tuple(left), tuple(right), struck)


def brute(q, donors, method):
    """Direct exhaustive comparison, no search index."""
    pool = []
    for donor in donors:
        if abs(d.POS[q.page] - d.POS[donor.page]) > 6:
            continue
        if (q.page, q.segment) == (donor.page, donor.segment) and abs(
            q.offset - donor.offset
        ) <= 6:
            continue
        widths = []
        for x, y in product(range(4), repeat=2):
            if not any(x >= l and y >= r for l, r in d.METHODS[method]):
                continue
            if (method == "left" and y) or (method == "right" and x):
                continue
            if (
                len(q.left) >= x
                and len(q.right) >= y
                and q.left[:x] == donor.left[:x]
                and q.right[:y] == donor.right[:y]
            ):
                widths.append(x + y)
        if widths:
            pool.append((max(widths), donors[donor]))
    if pool:
        best = max(w for w, _ in pool)
        words = {word for score, word in pool if score == best}
        if len(words) == 1:
            return next(iter(words))
    return None


class Checks(unittest.TestCase):
    def test_parser(self):
        lines = [
            "r01\t1:die 2:~~große~~ 3:~~form,~~ 4:¤ 5:~~alt~~\tignored\txyz",
            "r02\t(nothing read)",
            "r03\t1:~~neu~~ 2:ist 3:klein.",
        ]
        groups = list(d.segments(lines, 40))
        self.assertEqual(
            [(s, [w for _, w in r]) for s, r in groups],
            [
                (False, ["die"]),
                (True, ["grosse", "form"]),
                (True, ["alt"]),
                (True, ["neu"]),
                (False, ["ist", "klein"]),
            ],
        )
        self.assertEqual(groups[1][1][0][0], (40, 1, 2))

    def test_index(self):
        rng = Random(74)

        def flank():
            return tuple(rng.choices("ab", k=rng.randrange(4)))

        for method in d.METHODS:
            for _ in range(250):
                q = slot(41, 0, flank(), flank(), False)
                donors = {
                    slot(rng.choice([40, 41, 42, 53]), i, flank(), flank()): rng.choice(
                        ["first", "second"]
                    )
                    for i in range(12)
                }
                got = d.predict(d.local(d.candidates([q], donors, method)), donors)
                self.assertEqual(got.get(q), brute(q, donors, method))

    def test_no_visible_centre_or_overlap(self):
        q = slot(41, 0, "abc", "abc", False)
        near = slot(41, 6, "abc", "abc", False)
        far = slot(41, 7, "abc", "abc", False)
        for middle in ("correct", "wrong"):
            live = {q: middle, near: "wrong", far: "other"}
            self.assertEqual(
                d.predict(d.local(d.candidates([q], live, "both3")), live), {q: "other"}
            )

    def test_rotation_enumeration(self):
        q, r = slot(43, 0), slot(43, 1)
        seq = [[slot(n, i) for i in range(4)] for n in (40, 41)]
        words = {s: w for row in seq for s, w in zip(row, "abaa", strict=True)}
        link = {q: [seq[0][0], seq[0][1], seq[1][0]], r: [seq[1][2]]}
        truth = {q: "a", r: "b"}
        total = 0
        for pair in product(range(1, 4), repeat=2):
            shifted = {
                s: words[row[(i + k) % 4]]
                for row, k in zip(seq, pair, strict=True)
                for i, s in enumerate(row)
            }
            total += len(d.exact(d.predict(link, shifted), truth))
        self.assertEqual(d.rotation(link, words, truth), round(total / 9, 3))

    def test_gap_guard(self):
        run = [((41, 1, i + 1), word) for i, word in enumerate("abzcd")]
        words = {
            slot(41, 0, "ba", "cd"): "wrong",
            slot(40, 0, "ba", "cd"): "z",
            slot(39, 0, "ba", "cd"): "x",
        }
        trials, groups = g.search([run], words, 2, 2)
        self.assertEqual(trials, {"empty": 2, "one": 1})
        self.assertEqual(list(d.predict(groups, words).values()), ["x"])
        self.assertFalse(g.without_transfers(groups, {(39, 41)}))

    def test_replay(self):
        summary = d.run()
        self.assertEqual(
            (summary["pages"], summary["targets"], summary["donors"]), (44, 7717, 891)
        )
        main = summary["methods"]["both3"]
        self.assertEqual(main["exact_per_page"], {40: 5, 41: 8, 65: 3})
        self.assertEqual(main["when_live_abstains"]["exact"], 12)
        judged = a.run()["proposals"]["both3"]
        self.assertEqual(judged["differs"], {"unjudged": 8})
        self.assertEqual(judged["agrees"], {"keep": 1, "unjudged": 15})

    def test_anchors(self):
        study = g.run()["tests"]
        self.assertEqual(
            study["3+2"]["draft"]["locations"],
            [
                {
                    "before": "41.12.6",
                    "after": "41.12.8",
                    "donors": ["38.11.2"],
                    "also_struck": ["41.11.1"],
                }
            ],
        )
        self.assertEqual(study["3+3"]["live"]["proposals"], 1)
        self.assertEqual(study["3+3"]["after_excluding_transfer_pairs"]["live"], 0)
        later = a.decisions()
        self.assertEqual(later[41, 11, 1], [("valid", "")])
        self.assertEqual(later[110, 16, 1], [("delete", "")])
        _live, drafts = d.split(d.read())
        self.assertEqual(
            [w for s, w in drafts.items() if s.addr in {(41, 11, 1), (38, 11, 2)}],
            ["bilden", "bilden"],
        )


if __name__ == "__main__":
    unittest.main()
