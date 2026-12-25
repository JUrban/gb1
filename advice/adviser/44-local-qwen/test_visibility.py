"""Artificial page with punctuation, omitted alternatives and unread formula-only text."""
import unittest
from visibility import classify, totals, visible


class Visibility(unittest.TestCase):
    def setUp(self):
        self.row = dict(lm_text="eins", nbest=[dict(text=v) for v in ("eins", "zwei", "drei")])
        self.block = "row 00\n  raw   : drei\n  first : eins\n  alt 2 : zwei"

    def test_classes(self):
        for text, expected in zip(("eins", "zwei", "drei", "vier"), ("first", "displayed", "hidden", "outside")):
            r = classify(self.block, self.row, dict(strict=text), True)
            self.assertEqual(r["kind"], expected)
            self.assertEqual(r["options"], ["eins", "zwei"])
        with self.assertRaises(ValueError):
            classify(self.block, self.row, dict(strict="zwei"), False)
        with self.assertRaises(ValueError):
            visible(self.block.replace("alt 2", "alt 3"), "eins")

    def test_spacing(self):
        r = classify("row 01\n  first : eins ¤ .", dict(lm_text="eins ¤ ."),
                     dict(strict="eins ¤."), True)
        self.assertEqual(r["kind"], "first")

    def test_bounds(self):
        r = classify(self.block, self.row, dict(strict="vier"), True)
        other = classify("row 02", dict(lm_text="¤", nbest=[dict(text="¤"), dict(text="z")]), {}, False)
        blank = classify("row 03", {}, {}, False)
        result = totals({1:r, 2:other, 3:blank}, {1:"vier", 2:"z"})
        x = result["counts"]
        self.assertEqual((x["first"], x["strict"], x["fallback"], x["shown_9"]), (2, 1, 2, 2))
        self.assertEqual((x["full"], x["union"], x["unrestricted"], x["beyond_savings"]), (2, 1, 1, 1))
        self.assertEqual(result["classes"]["first"]["rows"], 2)
        self.assertEqual(result["classes"]["first"]["scored"], 1)


if __name__ == "__main__":
    unittest.main()
