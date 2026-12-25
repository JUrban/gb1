"""Synthetic GPU replies and body checks. No sockets."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import forward2_gpu as g
from test_choice import Stub, mock


class GPU(g.Client):
    def check(self):
        pass

    def request(self, route, body):
        return Stub.request(self, route, body)


class Transport(TestCase):
    def test_read(self):
        with TemporaryDirectory() as d, patch.object(g, "PAGES", (1, 2)), redirect_stdout(StringIO()):
            root = Path(d)
            mock(root)
            value = (root/"pages/p030.txt").read_text()
            for p in g.PAGES:
                (root/f"pages/p{p:03d}.txt").write_text(value.replace("030", f"{p:03d}"))
            out = root/"out"
            client = GPU()
            client.fails = False
            client.limits = []
            g.run(root, out, client)
            self.assertEqual(sorted(client.limits), [768, 768, 1536, 1536])
            g.run(root, out, g.Client(True))
            self.assertFalse(g.decode((out/"wall.json").read_bytes())["resumed"])
            self.assertEqual(len(g.raw_files(out)), 6)
            f = next((out/"forward/requests").glob("*.json"))
            f.write_bytes(f.read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError, "changed response bytes"):
                g.run(root, out, g.Client(True))

    def test_runtime(self):
        with self.assertRaises(ValueError):
            g.fingerprint({}, g.choice.Client(True))
        server = g.Client(True)
        server.reasoning_budget = 1
        with self.assertRaises(ValueError):
            g.fingerprint({}, server)
