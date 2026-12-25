from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import full2 as f
from test_choice import mock
from test_selective1_full import Stub


class GPU(TestCase):
    def test_strict(self):
        for kind in ("read", "validation", "length"):
            with TemporaryDirectory() as d, patch.object(f, "PAGES", (1,)), redirect_stdout(StringIO()):
                packet = Path(d)
                mock(packet)
                prior = packet/"pages/p030.txt"
                (packet/"pages/p001.txt").write_text(prior.read_text().replace("030", "001"))
                server = Stub(kind)
                out = packet/"out"
                rows = f.run(packet, out, server)
                self.assertEqual(rows[1]["calls"][0]["status"], kind)
                self.assertEqual(server.limits, [4648, 6144])
                self.assertEqual(rows, f.run(packet, out, f.Client(True)))
                self.assertFalse(f.decode((out/"wall.json").read_bytes())["resumed"])
                with self.assertRaisesRegex(ValueError, "Use replay"):
                    f.run(packet, out, server)
                path = next((out/"failed").glob("*.json"))
                path.write_bytes(path.read_bytes()+b" ")
                with self.assertRaisesRegex(ValueError, "Different raw"):
                    f.run(packet, out, f.Client(True))

    def test_runtime(self):
        server = Stub("read")
        server.reasoning_budget = 0
        with self.assertRaisesRegex(ValueError, "Unexpected full reader"):
            f.jobs(None, server)
