"""The prompt counter can use template and tokenizer routes only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import transfer_size as t
from test_transfer_qwen import fixture
from qwen_local import save_new


class Server:
    model = "test"
    reasoning_budget = 2048

    def request(self, route, body=None):
        if route == "/props":
            return dict(default_generation_settings=dict(n_ctx=5000))
        if route == "/apply-template":
            return {"prompt": t.decode(body)["messages"][0]["content"]}
        if route == "/tokenize":
            return {"tokens": list(range(200))}
        raise AssertionError("unexpected inference")


class Sizing(unittest.TestCase):
    def test_sizes_include_thinking(self):
        reader = t.Ask(Server(), None)
        with TemporaryDirectory() as d, patch.object(t, "order", return_value=["A018", "B018"]):
            root, seal = Path(d), {}
            for k in t.order():
                p = root / "readings" / (k + ".json")
                save_new(p, dict(fixture(), page=k))
                seal[k] = t.sha(p.read_bytes())
            save_new(root / "sealed.json", seal)
            digest = t.sha((root / "sealed.json").read_bytes())
            report = t.measure(reader, root, digest)
            self.assertEqual(report["A"], report["B"])
            self.assertEqual(report["A"]["calls"], 2)
            self.assertEqual(report["A"]["min_spare"], 152)
            self.assertEqual(report["A"]["retry_oversize"], 2)
            self.assertEqual(reader.calls, [])
            with self.assertRaises(ValueError):
                t.measure(reader, root, "wrong")


if __name__ == "__main__":
    unittest.main()
