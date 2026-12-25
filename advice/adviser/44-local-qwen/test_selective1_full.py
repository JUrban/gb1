"""Only synthetic packets. Charge each retry and retain first on a bad group."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import selective1_full as f
import selective1 as s
from test_selective1 import packet
from qwen_local import encoded


class Stub(f.Client):
    def __init__(self, kind):
        super().__init__()
        self.kind = kind
        self.limits = []

    def check(self):
        pass

    def request(self, route, body):
        n = f.decode(body)["max_tokens"]
        self.limits.append(n)
        usage = dict(prompt_tokens=5, completion_tokens=n)
        if n == 4648 or self.kind == "length":
            raise f.Failed("length", usage)
        reply = {} if self.kind == "validation" else {
            "01": dict(strict="zwei ¤.", best="", changes=[])}
        return dict(choices=[dict(finish_reason="stop", message=dict(content=encoded(reply).decode()))],
                    usage=usage)


class Full(unittest.TestCase):
    def test_strict_and_replay(self):
        for kind in ("read", "validation", "length"):
            with TemporaryDirectory() as d, redirect_stdout(StringIO()), patch.object(s, "PAGES", (8, 10)), \
                    patch.object(f, "PAGES", (8, 10)):
                root = Path(d)
                packet(root)
                server = Stub(kind)
                out = root/"test"
                f.run(root, out, server)
                self.assertEqual(server.limits, [4648, 6144])
                path = out/"pages/p008.json"
                r = f.decode(path.read_bytes())
                self.assertEqual(r["calls"][0]["status"], kind)
                self.assertEqual(sum(a["usage"]["completion_tokens"] for a in r["calls"][0]["attempts"]), 10792)
                self.assertEqual(bool(r["rows"]), kind == "read")
                if r["rows"]:
                    self.assertEqual(r["rows"]["01"]["strict"], "zwei ¤ .")
                self.assertEqual(f.decode((out/"pages/p010.json").read_bytes())["calls"], [])
                f.run(root, out, f.Client(True))
                path.write_bytes(b"{}")
                with self.assertRaises(ValueError):
                    f.run(root, out, f.Client(True))

    def test_limit(self):
        with TemporaryDirectory() as d, patch.object(s, "PAGES", (8,)), patch.object(f, "PAGES", (8,)):
            root = Path(d)
            packet(root)
            with patch.object(f.Ask, "text_size", return_value=("id", 10241, 6144)):
                with self.assertRaises(ValueError):
                    f.preflight(root, f.Client(True))
