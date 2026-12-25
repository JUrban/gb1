"""One fictional page per notebook. No answers, input images or models."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import notebook_receipts as nr
from reader_ledger import publish


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pages = ["A018", "B001"]
        self.plans = nr.expected()
        self.hashes = {}
        edges, feeds = nr.graph(self.pages)
        for key in reversed(edges):
            run, unit = key.split("/")
            tag = publish(self.root/run/"reader.json", {"identity": self.plans[run], "format": 1})
            parent = edges[key]
            links = {parent: self.hashes[parent]} if parent else {}
            inputs = {"private.bin": "a"*64}
            for upstream, folder in feeds.get(key, []):
                inputs[f"{upstream}/{folder}/{unit}.json"] = "b"*64
            outputs = {f"{key}/{folder}/{unit}.json": "b"*64 for folder in ("calls", "readings", "strict")}
            self.hashes[key] = publish(self.path(key), dict(format=1, reader_sha256=tag,
                unit=unit, run=run, inputs=inputs, outputs=outputs, parents=links))

    def path(self, key):
        return self.root/nr.receipt(*key.split("/"))

    def check(self):
        with patch.object(nr, "order", return_value=self.pages):
            return nr.report(self.root)

    def test_complete_then_partial(self):
        self.assertTrue(self.check()["all_receipts_present"])
        self.path("astra-1927-v1-context/A018").unlink()
        result = self.check()
        self.assertFalse(result["all_receipts_present"])
        self.assertEqual(result["volumes"]["1927"]["first"], 1)
        self.assertEqual(result["volumes"]["1934"]["all_six"], 1)

    def test_crossed_page(self):
        self.path("q4-1934-v1-best/B001").rename(self.path("q4-1934-v1-best/A018"))
        with self.assertRaisesRegex(ValueError, "foreign"):
            self.check()

    def test_orphan(self):
        self.path("q4-1927-v1/A018").unlink()
        with self.assertRaisesRegex(ValueError, "missing parent"):
            self.check()

    def test_parent_hash(self):
        path = self.path("q4-1927-v1-strict/A018")
        data = json.loads(path.read_bytes())
        data["parents"]["q4-1927-v1/A018"] = "c"*64
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "parent hash"):
            self.check()

    def test_wrong_input_bytes(self):
        path = self.path("astra-1934-v1-context/B001")
        data = json.loads(path.read_bytes())
        data["inputs"]["astra-1934-v1/B001/readings/B001.json"] = "d"*64
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "upstream"):
            self.check()

    def test_wrong_model(self):
        path = self.root/"q4-1934-v1-strict/reader.json"
        data = json.loads(path.read_bytes())
        data["identity"]["model"] = "another"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "identity"):
            self.check()


if __name__ == "__main__":
    unittest.main()
