"""Synthetic border, queue and original-photo regression checks."""

import sys
from unittest import TestCase

import numpy as np

import audit88 as audit
import margins88 as m

sys.path.insert(0, str(m.HERE.parent / "14-reread"))
from geometry import from_original  # noqa: E402


class TestEdges(TestCase):
    def test_components(self):
        mask = np.zeros((1000, 600), np.uint8)
        valid = np.ones(mask.shape, bool)
        dark = np.ones(mask.shape, float)
        mask[100:115, 55:69] = 1  # only in top extension
        mask[120:137, 100:111] = 1  # crosses old top
        mask[858:879, 202:212] = 1  # crosses old bottom
        mask[862:873, 221:269] = 1  # too shallow
        mask[40:50, 150:160] = 1
        dark[40:50, 150:160] = 0.2  # low contrast
        mask[80:90, 200:210] = 1
        valid[85, 205] = False  # outside camera support
        mask[3:31, 10:28] = 1  # too close to left
        mask[896:912, 100:500] = 1  # too wide
        mask[980:, 65:80] = 1  # touches outside border
        got = m.components(mask, dark, valid)
        self.assertEqual(
            sorted(got["top"]), [(110, 100, -10, 11, 17), (210, 55, -30, 14, 15)]
        )
        self.assertEqual(got["bottom"], [(90, 202, 728, 10, 21)])

    def test_existing_image(self):
        pages = m.inventory()
        for p in (1, 2, 3, 28, 58):
            rgb, valid = m.extend(pages[p])
            np.testing.assert_array_equal(rgb[m.PAD : -m.PAD], from_original(pages[p]))
            self.assertEqual(valid.shape, rgb.shape[:2])
            for edge in m.EDGES:
                self.assertEqual(
                    m.strip(rgb, valid, edge).size, (pages[p]["size"][0], m.PAD + m.OLD)
                )
        with self.assertRaises(ValueError):
            m.camera({"page": 64})

    def test_queues(self):
        def row(p, gap, pixels, edge):
            return dict(page=p, gap=gap, pixels=pixels, edge=edge)

        c, b, a = [row(4, 1, 4, "bottom"), row(4, 1, 4, "top"), row(2, 6, 8, "bottom")]
        self.assertEqual(
            audit.queues([c, b, a]), {"row": [b, c, a], "extra": [a, b, c]}
        )
        with self.assertRaises(ValueError):
            audit.queues([row(28, 1, 2, "bottom")])

    def test_mapping(self):
        self.assertEqual(set(m.ids().values()), set(range(1, 239)))
        self.assertTrue(all(p not in m.RESERVED for p, _ in m.ids()))

    def test_crossing(self):
        # One stroke is wholly outside, one touches from inside by four
        # pixels, and one reaches five. Only the last qualifies.
        self.assertEqual(
            m.crossing_score(
                [(68, 40, -10, 15, 6), (91, 50, -3, 30, 7), (85, 110, -5, 10, 10)],
                "top",
                200,
            ),
            85,
        )
        self.assertEqual(
            m.crossing_score(
                [(47, 53, 211, 30, 9), (90, 130, 196, 20, 10), (100, 139, 195, 18, 35)],
                "bottom",
                200,
            ),
            100,
        )

    def test_survey(self):
        rows = audit.load()
        self.assertEqual(len(rows), 238)
        self.assertEqual({(x["page"], x["edge"]): x["id"] for x in rows}, m.ids())
        for r in rows:
            self.assertLessEqual(r["valid"], r["possible"])
            self.assertGreaterEqual(r["pixels"], r["pieces"] * 40)
            self.assertEqual(bool(r["pieces"]), r["largest_xywh"] != "-")
