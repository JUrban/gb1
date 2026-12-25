import json
import unittest
from pathlib import Path

from vision import FOUR, TABLES, assess, choose


class Reader(unittest.TestCase):
    def setUp(self):
        self.r = json.loads(Path(__file__).with_name("visual.json").read_text())
        self.s = {int(k): v for k, v in self.r["scores"].items()}

    def test_replay(self):
        self.assertEqual(self.r["read"], assess(self.s))
        self.assertEqual(self.r["IV"], assess(self.s, FOUR))
        self.assertEqual(
            [v["letters"] for v in self.r["read"].values()], [29, 28, 36, 36, 36, 34]
        )
        self.assertEqual(
            [v["letters"] for v in self.r["IV"].values()], [8, 7, 9, 7, 9, 9]
        )

    def test_page49(self):
        c = self.s[2][6:9]
        self.assertEqual(choose(c, raw=True), ("AII",))
        self.assertEqual(choose(c), ("AII",))
        self.assertEqual(choose(c, 2), ("AOO",))
        self.assertEqual(choose(self.s[2], distinct=True)[2], "AOO")

    def test_wrong_heading(self):
        pairs = [
            (u, v)
            for f, rows in (TABLES | FOUR).items()
            for u, v in zip(choose(self.s[f], f % 4 + 1), rows)
        ]
        self.assertEqual(sum(u == v for u, v in pairs), 6)
        self.assertEqual(sum(x == y for u, v in pairs for x, y in zip(u, v)), 27)

    def test_ties(self):
        flat = [dict.fromkeys("AEIO", 0)] * 12
        self.assertEqual(choose(flat, raw=True), ("AAA",) * 4)
        self.assertEqual(choose(flat, 2, True), ("AEE", "AOO", "EAE", "EIO"))


if __name__ == "__main__":
    unittest.main()
