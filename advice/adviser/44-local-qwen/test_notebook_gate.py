"""One artificial packet, with the full graph and independent files per stage."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import notebook_gate as g
from reader_ledger import record
import test_paired_adapter as fake
from test_paired_adapter import encoded, digest

K = "B001"


class Gate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.base = Path(tmp.name), Path("run")
        self.ledger = self.root/"ledger"
        self.profiles = g.nr.expected()
        self.names = g.nr.stages(1934)
        fixture = fake.Adapter()
        fixture.setUp()
        raw = fixture.blobs()
        paths = g.inputs(self.base, K)
        def put(p, data):
            f = self.root/p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
            return p
        def add(name, key, inputs, outputs, parent=None):
            record(self.root, self.ledger, self.profiles[name], key, inputs, outputs, [parent] if parent else [])
        for k, p in paths.items():
            put(p, raw[k])
        a = self.base/"astra-reader"
        o = self.base/"transfer-optical"
        q = self.base/"transfer-qwen"
        rec = dict(image_sha256=digest(raw["image"]), geometry_sha256=digest(raw["geometry"]), rows=2)
        index = put(a/"inputs.json", encoded({K: rec}))
        strips = put(self.base/"transfer-input/pages.json", encoded({K: dict(rec, lines=[{}, {}])}))
        seed = put(self.base/"seed", b"fixture")
        add("packet-prep", "batch", [seed], [index])
        calls = put(q/"B/calls/B001.json", b"calls")
        best = put(q/"B/best/B001.json", b"best")
        def batch(folder, data):
            p = put(folder/"sealed.json", encoded({K: data}))
            put(folder/"answers.sha256", digest((self.root/p).read_bytes()).encode())
            return p
        seal = batch(o, digest(raw["optical"]))
        batch(q, dict(strict=digest(raw["strict"]), best=digest(b"best"), calls=digest(b"calls")))
        for y in (1927,1934):
            names = g.nr.stages(y)
            for run in names.values():
                (self.ledger/run/"units").mkdir(exist_ok=True, parents=True)
            add(names["optical"], "settings", [strips], [seal])
        n = self.names
        add(n["first"], K, [paths["image"], paths["geometry"]], [paths["diplomatic"]], "packet-prep/batch")
        revision = put(a/"revisions/B001.json", b"private revision never used in counters")
        add(n["context"], K, [paths["diplomatic"]], [revision], n["first"]+"/"+K)
        add(n["optical"], K, [seed], [paths["optical"]], n["optical"]+"/settings")
        add(n["replies"], K, [paths["optical"]], [calls], n["optical"]+"/"+K)
        for stage, saved in [("strict", paths["strict"]), ("best", best)]:
            add(n[stage], K, [paths["optical"], calls], [saved], n["replies"]+"/"+K)
        self.strict = self.root/paths["strict"]
        self.revision = self.root/revision

    def execute(self):
        with patch.object(g, "order", return_value=[K]), patch.object(g, "pool", side_effect=lambda d:d):
            return g.evaluate(self.root, self.base, self.ledger)

    def test_partial(self):
        (self.ledger/g.receipt(self.names["context"], K)).unlink()
        with patch.object(g, "verify") as verify, patch.object(g, "sealed") as seal, \
                patch.object(g, "page_counts") as count, self.assertRaisesRegex(ValueError, "all six"):
            self.execute()
        for f in (verify, seal, count):
            f.assert_not_called()

    def test_unused_layer(self):
        self.revision.write_bytes(b"changed")
        with patch.object(g, "page_counts") as count, self.assertRaises(ValueError):
            self.execute()
        count.assert_not_called()

    def test_replay_before_counting(self):
        with patch.object(g.transfer_qwen, "run", side_effect=ValueError("replay")), \
                patch.object(g, "page_counts") as count, self.assertRaisesRegex(ValueError, "replay"):
            self.execute()
        count.assert_not_called()
        with patch.object(g.transfer_qwen, "run") as replay:
            d = self.execute()
            self.assertEqual(replay.call_args.args[-1], "replay")
            self.assertEqual(d[K]["all"]["strict_exact"], 1)
            self.assertNotIn("private", str(d))

    def test_edited_after_replay(self):
        with patch.object(g.transfer_qwen, "run", side_effect=lambda *a:self.strict.write_bytes(b"changed")), \
                self.assertRaisesRegex(ValueError, "changed page input"):
            self.execute()
