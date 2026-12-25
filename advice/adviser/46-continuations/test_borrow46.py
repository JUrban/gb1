"""Independent checks for the edit oracle and the source restrictions."""

import json
import unittest
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import borrow46 as b
from ink46 import strongest


def all_outputs(hyp, max_extra):
    # A free edit can replace a slot or put an arm in any gap, never drop a slot.
    # More than len(ref) inserted arms cannot all match different reference slots.
    for replaced in product(*[{t, "arm"} for t in hyp]):
        for n in range(len(hyp), len(hyp) + max_extra + 1):
            for slots in combinations(range(n), len(hyp)):
                out = ["arm"] * n
                for i, t in zip(slots, replaced, strict=True):
                    out[i] = t
                yield " ".join(out)


class TestBorrow(unittest.TestCase):
    def test_exhaustive(self):
        samples = [s for n in range(4) for s in product(["arm", "bein"], repeat=n)]
        for hyp in samples:
            outputs = set(all_outputs(hyp, 3))
            for seq in samples:
                ref = " ".join(seq)
                best = min(b.distance(ref, out) for out in outputs)
                self.assertEqual(b.cost(ref, " ".join(hyp), {"arm"}), best, (seq, hyp))

    def test_scope(self):
        self.assertEqual(b.words("Da, STRAẞE. a-b, äußere ¤"), {"strasse", "äussere"})
        self.assertEqual(b.cost("„Straße“ Straße!", "Tal", {"strasse"}), 0)
        self.assertEqual(b.cost("Arm-Bein ¤", "", {"arm", "bein"}), 2)
        self.assertEqual(b.cost("Arm", "Bein Bein", {"arm"}), 1)
        self.assertEqual(b.gains([b.Row(3, 1, "arm", "arm arm")], [{"arm"}])[0], 0)

    def test_one_letter(self):
        self.assertTrue(b.one_apart("lösen", "löstn"))
        self.assertTrue(b.one_apart("fällen", "fälle"))
        self.assertFalse(b.one_apart("fällen", "falle"))
        self.assertFalse(b.one_apart("fällen", "fällen"))
        for bank in ({"grundlage", "grundlagen"}, {"grundlagen", "grundlag"}):
            self.assertFalse(b.edits("grundlage", bank))
        self.assertEqual(
            b.edits("„grundlage,“ oder", {"grundlagen", "order"}), {0: "„grundlagen,“"}
        )

    def test_cut(self):
        rr = [b.Row(3, 7, "erstes", ""), b.Row(3, 8, "zweites", "")]
        self.assertEqual(b.public({3: rr})[3], {"erstes"})
        self.assertEqual(b.public({3: rr}, False)[3], {"erstes", "zweites"})
        self.assertEqual(b.join(["", "eine  zeile"] * 9), "\n".join(["eine zeile"] * 8))
        self.assertEqual(len(b.join(["a" * 961])), 960)

    def test_swap_unit(self):
        b.check_design()
        z = [0] * 16
        near = z.copy()
        near[0] = near[8] = 1
        self.assertEqual(b.swap(near, z)["at_least"], 128)
        near[1] = 1
        self.assertEqual(b.swap(near, z)["at_least"], 64)

    def test_exclusions(self):
        t = [b.Row(3, 1, "falsch", "richtig")]
        own = {3: {"richtig"}}
        blocks = {p: {"richtig"} for p in b.SOURCES}
        result = b.evaluate(t, blocks, own)
        self.assertEqual(result["near"]["row_new"]["total"], 1)
        self.assertEqual(result["near"]["page_new"]["total"], 0)
        result = b.evaluate(t, blocks, {3: set()})
        self.assertEqual(result["near"]["page_new_exclusive"]["total"], 0)

    def test_projection(self):
        raw = []
        clean = {}
        for p in b.SOURCES:
            lines = [
                {"line": i, "lm_text": "erste", "text": "label", "approx": True}
                for i in range(8)
            ]
            lines.append({"line": 8, "lm_text": "letzte", "text": "wahr"})
            clean[p] = [b.Row(p, 8, "letzte", "wahr")]
            raw.append((p, lines, str(p)))
        with patch.object(b, "records", return_value=raw), TemporaryDirectory() as d:
            root = Path(d)
            path = root / "sources.json"
            path.write_text(json.dumps({str(p): str(p) for p in b.SOURCES}))
            blocks, pages = b.private(clean, root, root)
            self.assertEqual(blocks[3], {"erste"})
            self.assertEqual(pages[3], {"erste", "letzte"})
            path.write_text("{}")
            with self.assertRaisesRegex(ValueError, "hashes"):
                b.private(clean, root, root)
            raw[0][1][-1]["lm_text"] = "andere"
            with self.assertRaisesRegex(ValueError, "strings"):
                b.private(clean, root)
            raw[0][1][0]["approx"] = False
            with self.assertRaisesRegex(ValueError, "population"):
                b.private(clean, root)

    def test_distinct_pages(self):
        scores = [
            (0.9, (1, 0)),
            (0.95, (1, 1)),
            (0.8, (2, 1)),
            (0.8, (3, 1)),
            (0.8, (2, 0)),
        ]
        self.assertEqual(strongest(scores), [scores[1], scores[4], scores[3]])
        with self.assertRaises(ValueError):
            strongest(scores[:3])


if __name__ == "__main__":
    unittest.main()
