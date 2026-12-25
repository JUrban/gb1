"""Artificial page with two options, a retry, an empty page and exact replay."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import forward2 as f
from test_choice import mock, Stub


class Forward(unittest.TestCase):
    def test_orders(self):
        with TemporaryDirectory() as d:
            packet = Path(d)
            mock(packet)
            legacy = f.choice.design(packet, 30, "forward")
            raw = (packet/"pages/p030.txt").read_text()
            (packet/"pages/p001.txt").write_text(raw.replace("030", "001"))
            new = f.design(packet, 1)
            self.assertEqual(legacy[:2], new[:2])
            self.assertEqual(legacy[2]["prompt"].replace("030", "001"), new[2]["prompt"])
            with self.assertRaises(ValueError):
                f.design(packet, 30)
            (packet/"continuations").mkdir()
            with self.assertRaises(ValueError):
                f.design(packet, 1)

    def test_replay(self):
        with TemporaryDirectory() as d, patch.object(f, "PAGES", (1, 2)), redirect_stdout(StringIO()):
            root = Path(d)
            mock(root)
            a = (root/"pages/p030.txt").read_text().replace("030", "001")
            (root/"pages/p001.txt").write_text(a)
            (root/"pages/p002.txt").write_text("PAGE 002\n\nrow 01\n  first : ¤")
            out = root/"test"
            server = Stub()
            server.check = lambda: None
            f.run(root, out, server)
            self.assertEqual(server.limits, [768, 1536])
            f.run(root, out, f.choice.Client(True))
            path = out/"forward/pages/p002.json"
            self.assertEqual(f.decode(path.read_bytes())["status"], "empty")
            path.write_text("{}")
            with self.assertRaises(ValueError):
                f.run(root, out, f.choice.Client(True))
