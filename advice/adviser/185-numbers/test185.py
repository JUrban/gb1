"""Check crops, photo exclusions and digit readings by independent enumeration."""

import json
import unittest
from collections import Counter

import cv2
import numpy as np

import numbers185 as n

# isort: split
from test178 import explicit


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.photos, cls.pool, cls.src, cls.data, cls.groups, cls.w = n.setup()
        cls.refs = n.e.s.b.references(cls.pool)
        cls.center, cls.picks, cls.control = n.evaluate(
            cls.data, cls.pool, cls.src, 0, cls.w
        )

    def test_inventory(self):
        self.assertEqual(
            Counter(s.mark.page for s in self.src), {57: 1, 66: 1, 83: 7, 86: 15, 93: 2}
        )
        self.assertEqual(sum(s.number != "22" for s in self.src), 20)
        self.assertEqual(len({s.mark for s in self.src}), 26)
        self.assertEqual([len(self.groups[g]) for g in n.GROUPS], [8, 8, 1, 24])
        for s in self.src:
            self.assertEqual(s.number[s.side], "2")
            self.assertTrue({-2, 0, 2} <= set(s.crops))
            self.assertTrue(all(im.any() for pair in s.crops.values() for im in pair))
        self.assertFalse(set(self.photos) & {25, 45, 64, 85, 91, 113})

    def test_cuts(self):
        # Tie at the two central columns of an odd width.
        image = np.zeros((12, 21), dtype=np.uint8)
        image[1:5, 1:9] = 255
        image[7:11, 12:20] = 255
        image[0, 20] = 255
        cut, crops = n.split(image)
        self.assertEqual(cut, 10)
        self.assertEqual([x.shape for x in crops["parts"]], [(4, 8), (4, 8)])
        image[3, 10:13] = 255
        cut, crops = n.split(image)
        self.assertEqual(cut, 9)
        # 3 pixels are below 10% of 32, four pixels exceed it.
        self.assertIn("parts", crops)
        image[3, 13] = 255
        cut, crops = n.split(image)
        self.assertNotIn("parts", crops)
        for d in (0, -2, 2):
            left, right = crops[d]
            for actual, half in zip(
                (left, right), (image[:, : cut + d], image[:, cut + d :]), strict=True
            ):
                _, labels, stats, _ = cv2.connectedComponentsWithStats(half)
                sizes = stats[1:, cv2.CC_STAT_AREA]
                keep = np.isin(labels, np.flatnonzero(10 * sizes >= sizes.max()) + 1)
                np.testing.assert_array_equal(actual, n.trim(half * keep))

    def test_original_views(self):
        """Check both halves at all three splits on each original page."""
        records = json.loads(
            (n.ink.f.ROOT / "annotations/pages_manifest.json").read_text()
        )
        boxes = {
            (p, x): (x, y, u, v) for p, r, num, (x, y, u, v) in n.inventory(self.photos)
        }
        for page in sorted({s.mark.page for s in self.src}):
            (rec,) = [r for r in records if r["page"] == page]
            self.assertEqual(rec["photo"], self.photos[page])
            mask = n.ink.ink_mask(n.ink.darkness(n.ink.from_original(rec)))
            for s in self.src:
                if s.mark.page != page:
                    continue
                x, y, u, v = boxes[page, int(s.mark.name.split(".")[1])]
                cut = s.mark.box[0 if s.side else 2]
                for d in (-2, 0, 2):
                    for side, b in enumerate([(x, y, cut + d, v), (cut + d, y, u, v)]):
                        mark = s.mark._replace(box=b)
                        original = list(n.c.t.crops([mark], {page: mask}))[n.e.CENTER]
                        np.testing.assert_array_equal(original, s.crops[d][side])

    def test_two_twelves(self):
        """Recount the two cases behind the large change on 83.09."""
        records = json.loads(
            (n.ink.f.ROOT / "annotations/pages_manifest.json").read_text()
        )
        (rec,) = [r for r in records if r["page"] == 83]
        self.assertEqual(rec["photo"], self.photos[83])
        mask = n.ink.ink_mask(n.ink.darkness(n.ink.from_original(rec)))
        totals = []
        for s in self.src:
            if not (
                s.mark.page == 83 and s.mark.name.startswith("09.") and s.number == "12"
            ):
                continue
            x = int(s.mark.name.split(".")[1])
            cut, y, u, v = s.mark.box
            # After small fragments are removed, each 2 is already intact.
            np.testing.assert_array_equal(s.crops[0][1], s.crops["parts"][1])
            self.assertFalse(np.array_equal(s.crops[0][0], s.crops["parts"][0]))
            box = mask[y:v, x:u]
            count, labels = cv2.connectedComponents(box, connectivity=8)
            components = sorted(
                (np.nonzero(labels == k) for k in range(1, count)),
                key=lambda q: q[1].mean(),
            )
            left, right = components[:2]
            totals.append(
                (
                    x,
                    len(left[1]),
                    int((left[1] + x >= cut).sum()),
                    int((right[1] + x < cut).sum()),
                )
            )
            for k, coords in enumerate((left, right)):
                exact = np.zeros_like(box)
                exact[coords] = box[coords]
                np.testing.assert_array_equal(n.trim(exact), s.crops["parts"][k])
        self.assertEqual(totals, [(396, 490, 51, 0), (1771, 531, 36, 0)])

    def test_photo_weights(self):
        for key in (0, "parts"):
            ids = [self.photos[s.mark.page] for s in self.src if key in s.crops]
            w = n.by_photo(ids)
            for photo in set(ids):
                np.testing.assert_allclose(
                    w[np.array(ids) == photo], 1 / len(set(ids)) / ids.count(photo)
                )
        for s, rows in zip(self.src, self.w, strict=True):
            held = self.photos[s.mark.page]
            for name, w in zip(n.GROUPS, rows, strict=True):
                ids = [
                    i
                    for i in self.groups[name]
                    if self.photos[self.data.marks[i].page] != held
                ]
                self.assertEqual(np.flatnonzero(w).tolist(), ids)
                places = [self.photos[self.data.marks[i].page] for i in ids]
                if name == "index":
                    expected = [1 / len(set(places)) / places.count(x) for x in places]
                else:
                    expected = [1 / len(ids)] * len(ids)
                np.testing.assert_allclose(w[ids], expected)
            self.assertEqual(np.count_nonzero(rows[0]), 7 if s.mark.page == 66 else 8)

    def test_contrasts(self):
        pages = np.array([s.mark.page for s in self.src])
        keep = np.array([s.number != "22" for s in self.src])
        with self.assertRaises(ValueError):
            n.paired_effect(pages, self.center, pages > 0)
        diffs = n.paired_effect(pages, self.center, keep)
        for j, page in enumerate(sorted(set(pages))):
            rest = keep & (pages != page)
            w = n.by_photo([self.photos[nn] for nn in pages[rest]])
            match, control = np.average(self.center[rest, 3:, 0, 0], axis=0, weights=w)
            np.testing.assert_allclose(
                100 * (match - control), np.delete(diffs, j).mean()
            )

    def test_picks(self):
        vector = n.c.t.s.r.vector
        refs = np.stack([vector(im) for im in self.refs.values()])
        for key in (0, -2, 2, "parts"):
            keep = [key in s.crops for s in self.src]
            subset = [s for s in self.src if key in s.crops]
            values, own, other = n.evaluate(
                self.data, self.pool, subset, key, self.w[keep]
            )
            for i, s in enumerate(subset):
                for side, weights in [(s.side, own[i]), (1 - s.side, other[i])]:
                    dist = ((refs - vector(s.crops[key][side])) ** 2).sum(1)
                    best = dist <= dist.min() + 2e-10
                    np.testing.assert_allclose(weights, best / best.sum())
                self.assertEqual(bool(np.isnan(values[i, -1]).all()), s.number == "22")
                np.testing.assert_allclose(values[i, :4, :, :3].sum(2), 1)

    def test_replay(self):
        # 178 enumerates every draw using squared distances in each view.
        f = self.pool.names.index("40.p2")

        def read(x):
            return np.mean(
                [
                    explicit(self.data, self.pool, bank, x)[:, f]
                    for bank in self.pool.banks
                ],
                axis=0,
            )

        old = np.stack([read(x) for x in self.refs.values()])
        for i, s in enumerate(self.src):
            expected = [
                old.mean(0),
                old[list(self.refs).index("40.03a")],
                read(s.crops[0][s.side]),
                old[self.picks[i] > 0].mean(0),
            ]
            if s.number != "22":
                expected.append(old[self.control[i] > 0].mean(0))
            for j, name in enumerate(n.GROUPS):
                allowed = [
                    q
                    for q in self.groups[name]
                    if self.photos[self.data.marks[q].page] != self.photos[s.mark.page]
                ]
                calls = np.stack(expected)
                if name == "index":
                    by_page = {}
                    for q in allowed:
                        by_page.setdefault(self.data.marks[q].page, []).append(q)
                    result = np.mean(
                        [calls[:, g].mean(1) for g in by_page.values()], axis=0
                    )
                else:
                    result = calls[:, allowed].mean(1)
                np.testing.assert_allclose(
                    self.center[i, : len(expected), j], result, rtol=0, atol=1e-10
                )


if __name__ == "__main__":
    unittest.main()
