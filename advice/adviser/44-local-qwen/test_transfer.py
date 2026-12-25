"""Artificial page and row fixtures only."""
import copy
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest

import transfer as t


class Transfer(unittest.TestCase):
    def test_inventory(self):
        keys = t.order()
        self.assertEqual(keys[:4], ["A018", "B001", "A001", "B002"])
        self.assertEqual(len(keys), 173)
        self.assertEqual(len(set(keys)), 173)
        self.assertEqual(keys[-1], "A117")
        self.assertFalse({"A103", "A049"} & set(keys))

    def test_packet(self):
        rows = [dict(line=0, bbox=[1, 2, 3, 4])]
        expected = dict(rows=1, image_sha256=t.sha(b"x"),
                        geometry_sha256=t.sha(json.dumps(rows).encode()))
        t.check_page(b"x", rows, expected)
        with self.assertRaises(ValueError):
            t.check_page(b"y", rows, expected)
        with self.assertRaises(ValueError):
            t.check_page(b"x", rows * 2, expected)
        rows[0]["bbox"][0] += 1
        with self.assertRaises(ValueError):
            t.check_page(b"x", rows, expected)

    def test_changed_input(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            raw = b"\x89PNG\r\n\x1a\n" + bytes(8) + struct.pack(">II", 20, 96)
            p = t.strip(folder, "A001", 7)
            p.parent.mkdir()
            p.write_bytes(raw)
            r = dict(rows=1, lines=[dict(line=7, w=20, sha256=t.sha(raw))])
            self.assertEqual(t.images(folder, "A001", r), [dict(w=20, line=7, img=str(p))])
            p.write_bytes(raw + b"!")
            with self.assertRaises(ValueError):
                t.images(folder, "A001", r)
            with self.assertRaises(ValueError):
                t.check_png(raw, 21)
            t.bind(folder / "seal.json", r)
            t.bind(folder / "seal.json", r)
            with self.assertRaises(ValueError):
                t.bind(folder / "seal.json", {})

    def test_projection(self):
        rows = [dict(line=1, w=25)]
        row = dict(**rows[0], spec=None, text=None, greedy="abc", lm_text="a",
                   nbest=[dict(text="a", score=3)], comments="hidden")
        page = dict(page="A018", blind=True, lm_with_1927=False, vocab_with_1927=False,
                    lm_part_1927=None, vocab_part_1927=None, lines=[row])
        def project(p):
            return t.project("A018", rows, p)
        self.assertEqual(project(page), dict(page="A018", lines=[
            dict(line=1, greedy="abc", lm_text="a", nbest=[dict(text="a")])]))
        for changes in (dict(blind=False), dict(lm_with_1927=True), dict(vocab_part_1927="path"),
                        dict(lines=[]), dict(lines=[row, row]), dict(page="B001")):
            with self.assertRaises(ValueError):
                project({**page, **changes})
        for changes in (dict(line=2), dict(text="answer"), dict(lm_text="b"), dict(spec="T")):
            with self.assertRaises(ValueError):
                project(dict(page, lines=[dict(row, **changes)]))
        empty = copy.deepcopy(page)
        empty["lines"][0].update(nbest=[], lm_text="", greedy="")
        self.assertEqual(project(empty)["lines"][0]["nbest"], [])


if __name__ == "__main__":
    unittest.main()
