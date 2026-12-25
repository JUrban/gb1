import json
import unittest
from pathlib import Path

import numpy as np

from edges import review, summary


class TestEdges(unittest.TestCase):
    def marks(self):
        a = np.zeros((200, 400), np.uint8)
        for x in range(40, 350, 50):
            a[40:50, x : x + 12] = 1
        return a

    def test_removed_rule(self):
        a = self.marks()
        a[130:133, 280:] = 1
        a[114:130, 350:355] = 1
        d, lab = review(a)
        self.assertEqual(d["scale"], 10)
        self.assertEqual(
            d["flags"], [{"id": 1, "box": [280, 114, 120, 19], "span": 120, "ink": 440}]
        )
        self.assertEqual(np.count_nonzero(lab), 440)
        self.assertEqual(summary({3: d, 4: d})["flags"], 2)
        self.assertEqual(summary({3: d, 4: d})["wide_pages"], 2)

    def test_surviving_or_thin(self):
        a = self.marks()
        a[130:133, 260:380] = 1
        a[114:130, 350:355] = 1
        self.assertEqual(review(a)[0]["deleted"], 0)
        a[150:151, 290:] = 1
        d, _ = review(a)
        self.assertEqual(d["wide"], 1)
        self.assertFalse(d["flags"])

    def test_saved(self):
        src = json.loads(Path(__file__).with_name("edges.json").read_text())
        self.assertEqual(src["counts"]["pages"], 119)
        self.assertEqual(src["counts"]["flags"], 12)
        self.assertEqual(sum(len(d["flags"]) for d in src["candidates"].values()), 12)
        self.assertEqual(
            set(map(int, src["candidates"])),
            {5, 35, 36, 56, 69, 86, 89, 99, 109, 122, 124},
        )


if __name__ == "__main__":
    unittest.main()
