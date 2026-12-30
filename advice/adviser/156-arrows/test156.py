"""Check the manual inventory, one-to-one scoring and image results."""

import re
import unittest
from collections import Counter

import columns156 as c

a, r = c.a, c.reader


class Checks(unittest.TestCase):
    def test_match(self):
        z = a.Arrow(10, 0, 56, 0.85)
        b = a.Arrow(-20, 0, 56, 0.85)
        points = [(0, 0), (30, 0)]
        # A nearest-first match for point zero would waste the second match.
        self.assertEqual(r.test.pair(points, [z, b]), {0: b, 1: z})
        self.assertEqual(r.test.pair(points, [z]), {0: z})
        self.assertEqual(r.test.pair(points, [z, b], 15, 10), {0: z})
        self.assertFalse(r.test.pair(points, []))

    def test_inventory(self):
        f = a.ink.f
        photos = f.pages()
        self.assertEqual({photos[p] for p in a.NEXT}, {"P3060484.JPG"})
        self.assertNotIn(photos[36], {photos[p] for p in a.DEV})
        with self.assertRaises(ValueError):
            r.gallery({p: {} for p in (*a.DEV, 36)})
        with self.assertRaises(ValueError):
            a.masks([38])
        answers = r.dev.h.material()[2]
        self.assertEqual((len(answers), len(set(answers.values()))), (66, 34))
        self.assertLessEqual({p for p, _ in answers}, set(a.DEV))
        lower = [s for p in a.NEXT for _, _, s, _ in r.test.labels(p) if s.islower()]
        self.assertEqual(
            (len(lower), len(set(lower)), len(set(lower) - set(answers.values()))),
            (52, 18, 9),
        )

    def test_collators(self):
        # Compare multisets. A single edition row can contain several displays.
        f = a.ink.f
        root = f.ROOT / "annotations/gaps2930/answers/wave1"
        for p in a.NEXT:
            key = Counter(s for x, y, s, g in r.test.labels(p))
            for reader in ("c03", "f03"):
                typed = Counter()
                for line in (
                    (root / reader / f"page{p:03}.edits.tsv").read_text().splitlines()
                ):
                    cell = line.split("\t")[3]
                    if "~~" in cell:
                        continue
                    for raw in cell.split("$")[1::2]:
                        shape, s = f.mask(raw)
                        if re.fullmatch(r"□+→□\.?", shape):
                            typed[s] += 1
                        elif shape == "A→B":
                            typed["AB"] += 1
                self.assertEqual(
                    key - typed, Counter(["abcdw", "AB"]) if p == 37 else Counter()
                )
                self.assertEqual(
                    typed - key,
                    Counter(["abcds"]) if (p, reader) == (36, "c03") else Counter(),
                )

    def test_scholar_input(self):
        # The photo total conceals two discrepancies in the T/M row text.
        f = a.ink.f
        rows = f.rows(a.NEXT)
        counts = {k: f.mask(s)[0].count("→") for k, (_, s) in rows.items()}
        self.assertEqual(
            [sum(n for (p, _), n in counts.items() if p == q) for q in a.NEXT],
            [45, 8],
        )
        self.assertEqual([len(r.test.labels(p)) for p in a.NEXT], [44, 9])
        self.assertEqual(counts[36, 39], 3)
        self.assertEqual(f.mask(rows[36, 39][1].split("~~")[1])[0].count("→"), 1)
        self.assertEqual(counts[37, 12], 0)
        self.assertIn("Vorteil", rows[37, 12][1])
        self.assertEqual(counts[37, 23], 1)

    def test_photos(self):
        images = a.masks((*a.DEV, *a.NEXT))
        arrows = {p: a.search(im, images[31]) for p, im in images.items()}
        for mode, expected in [
            ("scaled", (53, 65, 52, 50, 44, 44)),
            ("fixed", (53, 35, 33, 27, 26, 26)),
            ("mirror", (53, 4, 0, 0, 0, 0)),
        ]:
            counts = []
            for p in a.NEXT:
                peaks = (
                    arrows[p]
                    if mode == "scaled"
                    else a.search(images[p], images[31], mode)
                )
                counts.append(r.test.evaluate(p, images[p], peaks))
            self.assertEqual(tuple(sum(counts)), expected)
        for variant, expected in [
            ("raw", (58, 47, 33, 14, 17, 21, 8)),
            ("horizontal", (62, 48, 33, 14, 20, 23, 9)),
        ]:
            hits = {p: r.groups(im, arrows[p], variant) for p, im in images.items()}
            stats, n = r.assess(hits)
            replay = r.dev.score(
                {p: images[p] for p in a.DEV}, {p: hits[p] for p in a.DEV}
            )
            self.assertEqual(
                (
                    n,
                    stats["all"]["length"],
                    stats["all"]["nearest"],
                    stats["new"]["nearest"],
                    replay["center"],
                    replay["distinct"],
                    replay["distinct_block"],
                ),
                expected,
            )
        expected = {
            (False, False): (43, 30, 13),
            (False, True): (46, 32, 15),
            (True, False): (48, 34, 14),
            (True, True): (51, 36, 16),
        }
        for guard, stop, stats, n, replay in c.compare(images, arrows):
            self.assertEqual(
                (n, replay["center"], replay["distinct"], replay["distinct_block"]),
                (63, 22, 25, 10),
            )
            total = stats["all"]
            self.assertEqual(
                (total["n"], total["emitted"], stats["new"]["n"]), (52, 51, 27)
            )
            self.assertEqual(
                (total["length"], total["nearest"], stats["new"]["nearest"]),
                expected.pop((guard, stop)),
            )
            self.assertEqual(stats["mixed"], ("abcdb", "abcdw", "abcdw"))
            self.assertEqual(stats["extra"], {"n": 13, "emitted": 1})
        self.assertFalse(expected)
        padded, n = c.margin(images, arrows)
        self.assertEqual((padded["all"]["length"], padded["all"]["nearest"]), (52, 36))
        self.assertEqual(padded["extra"], {"n": 13, "emitted": 1})


if __name__ == "__main__":
    unittest.main()
