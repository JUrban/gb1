from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import labels_reader as reader
from compact_labels import convert
from test_choice import Stub, mock


class Labels(TestCase):
    def test_roundtrip(self):
        for label in ("  1 first : ¤ .", "  2 :  x", "  literal\n  1 first : →", "  3 : "):
            self.assertEqual(convert(convert(label), True), label)
        for label in ("11: s", "  literal\n  literal", "  1 : a", "0:"):
            with self.assertRaises(ValueError):
                convert(label, True)

    def test_replay_and_clock(self):
        for interrupted in (True, False):
            with TemporaryDirectory() as d, patch('no_default.PAGES', (1,)), redirect_stdout(StringIO()):
                packet = Path(d)
                mock(packet)
                value = (packet/"pages/p030.txt").read_text().replace("030", "001")
                (packet/"pages/p001.txt").write_text(value)
                out = packet/"out"
                if interrupted:
                    out.mkdir()
                    (out/"started.json").write_text('{"arm":"labels"}')
                client = Stub()
                client.check = lambda: None
                original = reader.run(packet, out, client)
                self.assertEqual(original[1]["status"], "read")
                self.assertEqual(client.limits, [768, 1536])
                wall = out/"wall.json"
                self.assertEqual(reader.choice.decode(wall.read_bytes())["resumed"], interrupted)
                offline = reader.choice.Client(True)
                self.assertEqual(reader.run(packet, out, offline), original)
                wall.write_bytes(wall.read_bytes()+b" ")
                with self.assertRaisesRegex(ValueError, "Changed cache"):
                    reader.run(packet, out, offline)
