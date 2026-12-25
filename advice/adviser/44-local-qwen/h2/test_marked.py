"""Synthetic isolation and cache checks for the supplied-position task."""
from pathlib import Path
import tempfile
import unittest

import marked as r
import marked_packet as p
from PIL import Image
from test_primer import Fake, png


class MarkedTest(unittest.TestCase):
    def test_selects_singleton_blocks_only(self):
        rows = [dict(pages=[page], tokens=[]) for page in p.TARGETS]
        # The non-target has a malformed value nested beside a quoted brace.
        def pack(objects):
            return b'[{"pages":[3],"name":"}","tokens":unknown},' + r.encoded(objects)[1:]

        self.assertEqual(p.selected(pack(rows)), {k: [] for k in p.TARGETS})
        for bad in (rows[1:], rows + rows[:1], rows[1:] + [dict(pages=[65, 98], tokens=[])]):
            with self.assertRaises(ValueError):
                p.selected(pack(bad))

    def test_no_math_or_editorial_hints(self):
        tokens = [dict(k="w", t="bei"), dict(k="m", t=r"\secret"), dict(k="m", t=","),
                  dict(k="m", t="added", ed=True), dict(k="note", t="comment"),
                  dict(k="m", t=r"\rightarrow q"), dict(k="w", t=".")]
        words, keys = p.mask(tokens, {"secret": r"\mathfrak A"})
        self.assertEqual(words, "bei ¤1 ¤2.")
        self.assertEqual(keys, [r"\mathfrak{A}", r"\to q"])
        with self.assertRaises(ValueError):
            p.mask([dict(k="w", t="¤1")], {})

    def test_frame_threshold(self):
        page = Image.new("L", (1000, 100))
        self.assertEqual(len(list(p.crops(page, [0, 0, 759, 100]))), 1)
        self.assertEqual(len(list(p.crops(page, [0, 0, 760, 100]))), 2)

    def test_labels_and_slots(self):
        examples = "answer examples", [b"a", b"b"]
        for target in [[b"left", b"right"], [b"solo"]]:
            a, b = [r.present(dict(words="¤1 und ¤2", n=2), target, arm, examples) for arm in r.ARMS]
            self.assertEqual(a[1], target)
            self.assertEqual(b[1], examples[1] + target)
            self.assertNotIn(examples[0], a[0])
            self.assertIn(examples[0], b[0])
            self.assertIn("@mathfrak", a[0])
            self.assertIn("¤1 und ¤2", b[0])
        with self.assertRaises(ValueError):
            r.present(dict(words="¤2", n=1), target, "brief", examples)
        for answers in (["x"], ["x", "y", "z"], [0, "x"]):
            with self.assertRaises(ValueError):
                r.parse(dict(expressions=answers), 2)
        self.assertEqual(r.parse(dict(expressions=["?", "@Phi"]), 2), ["?", r"\Phi"])
        self.assertEqual(r.schema(2)["properties"]["expressions"]["maxItems"], 2)

    def test_replay_and_abstention(self):
        for fail in (True, False):
            with tempfile.TemporaryDirectory() as tmp:
                client = Fake(fail)
                client.reasoning_budget = 512
                job = (dict(n=1, arm="sheet", page=23, row=0), "test", [png("gray")])
                record = r.one(Path(tmp), client, job)
                self.assertEqual(record["expressions"], ["?" if fail else r"\Phi"])
                self.assertEqual([x["max_tokens"] for x in client.requests],
                                 [1536, 2560] if fail else [1536])
                offline = r.VerifyCache(r.PORT, r.ALIAS, reasoning_budget=512)
                self.assertEqual(record, r.one(Path(tmp), offline, job))
                with self.assertRaises(FileNotFoundError):
                    r.one(Path(tmp), offline, (job[0], "changed", job[2]))


if __name__ == "__main__":
    unittest.main()
