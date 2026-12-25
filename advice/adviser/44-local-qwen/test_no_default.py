"""Synthetic page, local request bytes, no inference."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import no_default as nd
from test_choice import Stub, mock


class Without(TestCase):
    def test_exact_change(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            mock(root)
            value = (root/"pages/p030.txt").read_text()
            (root/"pages/p001.txt").write_text(value.replace("030", "001"))
            orig = nd.design(root, 1)
            changed, keys = nd.edit(orig, Stub())
            self.assertEqual(orig[:2], changed[:2])
            self.assertEqual(changed[2]["prompt"], orig[2]["prompt"])
            self.assertIn("1 first", changed[2]["prompt"])
            self.assertEqual(set(keys), {768, 1536})
            self.assertNotIn(nd.REMOVE, changed[2]["system"])
            with self.assertRaises(ValueError):
                nd.edit(changed, Stub())
            with self.assertRaises(ValueError):
                nd.edit((*orig[:2], dict(orig[2], prompt=nd.REMOVE)), Stub())

    def test_retry_replay(self):
        for fail in (True, False):
            with TemporaryDirectory() as d, patch.object(nd, "PAGES", (1,)), redirect_stdout(StringIO()):
                root = Path(d)
                mock(root)
                (root/"pages/p001.txt").write_text((root/"pages/p030.txt").read_text().replace("030", "001"))
                client = Stub(fail)
                client.check = lambda: None
                out = root/"out"
                rows = nd.run(root, out, client)
                self.assertEqual(client.limits, [768, 1536])
                self.assertEqual(rows[1]["status"], "length" if fail else "read")
                self.assertEqual(rows, nd.run(root, out, nd.choice.Client(True)))
                f = next((out/nd.ARM/"failures").glob("*.json"))
                f.write_bytes(f.read_bytes()+b" ")
                with self.assertRaisesRegex(ValueError, "Changed cache"):
                    nd.run(root, out, nd.choice.Client(True))
