"""A count of 61 alone cannot detect a page swap."""
import unittest
from notebook_stages import BASE, report, example


class Stages(unittest.TestCase):
    def setUp(self):
        self.manifest = [dict(name=f"demo-{i}") for i in range(1, 64)]
        self.pages = [dict(row, stages=list(BASE)+([] if i in (24, 42) else ["text"]))
                      for i, row in enumerate(self.manifest, 1)]

    def check(self):
        return report(self.manifest, dict(pages=self.pages[::-1]))

    def test_positions(self):
        self.assertEqual(self.check()["text"], dict(present=61, extra=0, absent=0))
        self.pages[23]["stages"].append("text")
        self.pages[24]["stages"].remove("text")
        self.assertEqual(self.check()["text"], dict(present=61, extra=1, absent=1))
        self.assertEqual(self.check()["image"], dict(present=0, extra=0, absent=61))
        self.assertEqual(self.check()["layout"], dict(present=63, extra=0, absent=0))

    def test_duplicate(self):
        self.pages[0]["stages"].append("layout")
        with self.assertRaises(ValueError):
            self.check()
        self.pages[0] = self.pages[1]
        with self.assertRaises(ValueError):
            self.check()

    def test_explicit_stops(self):
        old = example(with_stops=False)
        revised = example()
        for stage in ("text", "image"):
            self.assertEqual(old[stage], dict(present=63, extra=2, absent=0))
            self.assertEqual(revised[stage], dict(present=61, extra=0, absent=0))
        for stage in (*BASE, "editor", "collation"):
            self.assertEqual(old[stage], revised[stage])
