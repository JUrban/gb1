"""Simulated paired page and CPU transport. No training or evaluation data."""
from contextlib import redirect_stdout
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import choice as c


def mock(packet):
    (packet / "pages").mkdir()
    text = "PAGE 030\n\nrow 01\n  raw   : eins\n  first : eins ¤ .\n  alt 2 : zwei ¤.\n\nrow 02\n  first : ¤"
    (packet / "pages/p030.txt").write_text(text)
    (packet / "INSTRUCTIONS.md").write_bytes((c.ROOT / "config/corrector.md").read_bytes())


class Stub(c.Client):
    def __init__(self, fails=False):
        super().__init__()
        self.limits, self.fails = [], fails

    def request(self, route, body):
        limit = c.decode(body)["max_tokens"]
        self.limits.append(limit)
        if limit == 768 or self.fails:
            raise c.Failed("length", {"completion_tokens": limit, "prompt_tokens": 1})
        return dict(choices=[dict(finish_reason="stop", message=dict(content='{"01":"2"}'))],
                    usage=dict(prompt_tokens=5, completion_tokens=7))


class Choice(unittest.TestCase):
    def test_flip(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            mock(root)
            a, x, fwd = c.design(root, 30, "forward")
            b, y, rev = c.design(root, 30, "reverse")
            self.assertEqual(a, b)
            self.assertEqual(x["01"]["2"], y["01"]["1"])
            self.assertIn("1 first : eins ¤ .", fwd["prompt"])
            self.assertIn("2 first : eins ¤ .", rev["prompt"])
            self.assertIn("row 02", rev["prompt"])
            self.assertNotIn("02", x)
            self.assertEqual(c.chosen(a, x, {"01": "2"}), {"01": "zwei ¤ ."})
            for item in ({}, {"01": 1}, {"01": "3"}, {"01": "2", "02": "2"}):
                with self.assertRaises(ValueError):
                    c.chosen(a, x, item)

    def test_retry(self):
        for fail in (True, False):
            with TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
                packet = Path(d)
                mock(packet)
                server = Stub(fail)
                args = packet, packet / "out", 30, "forward"
                result = c.answer(*args, server)
                self.assertEqual(server.limits, [768, 1536])
                self.assertEqual(result["status"], "length" if fail else "read")
                self.assertEqual(result, c.answer(*args, c.Client(True)))
                self.assertEqual(result["selection"]["01"], "eins ¤ ." if fail else "zwei ¤ .")


if __name__ == "__main__":
    unittest.main()
