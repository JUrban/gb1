"""Simulated fragment choices, truncation and offline replay."""
from contextlib import redirect_stdout
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import stretch as s
from test_choice import mock, Stub


class Server(Stub):
    def check(self):
        pass

    def request(self, route, body):
        result = super().request(route, body)
        result["choices"][0]["message"]["content"] = '{"01_1":"2"}'
        return result


class Stretch(TestCase):
    def test_combine(self):
        frame, options, layout = s.line("01", ["und a", "b und", "b und c", "¤ und d"])
        self.assertEqual(frame, "⟦01_1⟧ und ⟦01_2⟧")
        self.assertEqual(options["01_1"], {"1": (), "2": ("b",)})
        out = s.assemble(options, {"01": layout}, {"01_1": "1", "01_2": "3"})
        self.assertEqual(out, {"01": "und c"})
        for bad in ({}, {"01_1": "2", "01_2": 1}, {"01_1": "3", "01_2": "1"}):
            with self.assertRaises(ValueError):
                s.assemble(options, {"01": layout}, bad)
        for token in ("∅", "⟦a", "⟧"):
            with self.assertRaises(ValueError):
                s.line("01", [token])

    def test_replay(self):
        for fail in (True, False):
            with (TemporaryDirectory() as d, redirect_stdout(io.StringIO()), patch.object(s, "PAGES", (1,)),
                  patch.object(s, "EXPECTED", (1, 1))):
                packet, out = Path(d), Path(d)/"out"
                mock(packet)
                f = packet/"pages/p030.txt"
                (packet/"pages/p001.txt").write_text(f.read_text().replace("030", "001"))
                live = Server(fail)
                result = s.run(packet, out, live)
                self.assertEqual(live.limits, [768, 1536])
                self.assertEqual(result[1]["lines"], {"01": ("eins" if fail else "zwei")+" ¤ ."})
                self.assertEqual(s.run(packet, out, s.choice.Client(True)), result)
                page = out/"parts/pages/p001.json"
                page.write_bytes(page.read_bytes()+b"\n")
                with self.assertRaises(ValueError):
                    s.run(packet, out, s.choice.Client(True))
