"""Private training outputs are not needed for this fixture."""

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from audit import ROOT, load, review


class Training(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = d = Path(tmp.name)
        s = d / "readings_corrected"
        s.mkdir()
        names = [
            n
            for n, p in load(ROOT / "annotations/ms1927/mapping.json")["pages"].items()
            if p and p <= 11
        ]
        (d / "pages.json").write_text(json.dumps([{"name": n} for n in names]))
        for n in names[1:]:
            (s / f"{n}.json").write_text('{"lines":[]}')
        n = names[0]
        a = d / "lines" / n
        a.mkdir(parents=True)
        for i in [0, 1, 2]:
            Image.new("L", (12, 9), color=105).save(a / f"l{i:02d}.png")
        self.photo = d / "other.png"
        Image.new("L", (12, 9), color=105).save(self.photo)
        one = {
            "text": "vier fünf sechs.",
            "line": 0,
            "page": n,
            "img": str(a / "l00.png"),
            "w": 12,
        }
        two = dict(one, line=1, text="vier fünf sechs?", img=str(a / "l01.png"))
        aligned = dict(one, text="vier fünf sechs", img=str(self.photo), block=1)
        self.gold = d / "aligned.jsonl"
        self.chain = d / "chain.jsonl"
        self.gold.write_text(
            json.dumps(aligned)
            + "\n"
            + json.dumps(dict(aligned, line=2, img=str(a / "l02.png")))
            + "\n"
        )
        self.chain.write_text(json.dumps(one) + "\n" + json.dumps(two) + "\n")
        records = [
            {"line": 0, "corrected": {"text": one["text"], "words": []}},
            {
                "line": 1,
                "corrected": {
                    "text": two["text"],
                    "as_written": "„ „ „",
                    "words": [{"p": 0.1}],
                },
            },
        ]
        (s / f"{n}.json").write_text(json.dumps({"lines": records}))

    def test_counts(self):
        r = review(self.d, self.gold, self.chain)
        self.assertEqual([g["rows"] for g in r.values()], [1] * 3)
        self.assertEqual(r["shared"]["token_edits"], 1)
        self.assertEqual(r["shared"]["word_edits"], 0)
        self.assertEqual(r["chain_only"]["low_probability_rows"], 1)
        self.assertEqual(r["chain_only"]["expanded_ditto_rows"], 1)

    def test_pixel(self):
        Image.new("L", (12, 9), color=107).save(self.photo)
        with self.assertRaisesRegex(ValueError, "pixels"):
            review(self.d, self.gold, self.chain)

    def test_duplicate(self):
        self.chain.write_text(self.chain.read_text() * 2)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            review(self.d, self.gold, self.chain)

    def test_wrong_block(self):
        self.gold.write_text(self.gold.read_text().replace('"block": 1', '"block": 12'))
        with self.assertRaisesRegex(ValueError, "block"):
            review(self.d, self.gold, self.chain)


if __name__ == "__main__":
    unittest.main()
