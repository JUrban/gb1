"""Simulate publication, cutoff, replay and corruption without a server."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_transfer_qwen import fixture, Mock, q
import transfer_status as monitor


class TransferStatus(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.pages = {"A018"}

    def publish(self, fail=False):
        raw = q.encoded(fixture())
        with redirect_stdout(StringIO()):
            return q.process("A018", raw, q.sha(raw), self.folder, Mock(fail))

    def status(self, sealed=True):
        return monitor.progress(self.folder, self.pages, 2, 7, sealed)

    def test_metadata_only(self):
        self.publish()
        original = Path.read_bytes
        def guard(path):
            self.assertEqual(path.parent.name, "decisions")
            return original(path)
        with patch.object(Path, "read_bytes", guard):
            info = self.status()
        self.assertEqual(info["rows"], dict(read=5, validation=0, invalid=0, length=2))
        self.assertEqual(info["retries"], 1)
        self.assertEqual(info["fallback_rows"], 2)
        self.assertEqual(info["pages_written"], 1)
        self.assertEqual(info["targets_pending"], 0)

    def test_interruption(self):
        self.assertEqual(self.status(False)["groups_pending"], 2)
        self.publish()
        for layer in ("best", "strict", "calls"):
            (self.folder / layer / "A018.json").unlink()
            self.assertEqual(self.status(False)["pages_written"], 0)
            with self.assertRaises(ValueError):
                self.status()
        for path in (self.folder / "decisions").glob("*.json"):
            path.unlink()
        self.assertEqual(self.status(False)["unlinked_requests"], 1)

    def test_missing_dependency(self):
        self.publish(True)
        self.assertEqual(self.status()["fallback_rows"], 7)
        self.assertEqual(self.status()["rows"]["validation"], 5)
        path, = (self.folder / "requests").glob("*.json")
        path.unlink()
        with self.assertRaises(ValueError):
            self.status(False)

    def test_invalid_group(self):
        self.publish()
        path = next((self.folder / "decisions").glob("*.json"))
        good = q.load(path)
        for changes in (dict(retry=1), dict(group="0"*64), dict(targets=["00"]*2),
                        dict(call=None, status="length", retry=False), dict(status="unknown")):
            path.write_bytes(q.encoded(dict(good, **changes)))
            with self.assertRaises(ValueError):
                self.status(False)

    def test_bound_report(self):
        root = self.folder
        self.folder = root / "A"
        seal = self.publish()
        info = dict(model=q.ALIAS, input_sha256="b"*64, prompt=q.sha(q.template().encode()),
                    budget=q.BUDGET, spacing=True, context="page", n_alts=8, batch=5,
                    targets=7, calls=2)
        q.bind(root / "inputs.json", info)
        with patch.object(monitor, "order", return_value=["A018"]), patch.object(monitor, "PLAN", {"A": (2, 7)}):
            with self.assertRaises(ValueError):
                monitor.report(root, "a"*64)
            self.assertFalse(monitor.report(root, "b"*64)["seal_present"])
            q.bind(root / "sealed.json", {"A018": seal})
            self.assertTrue(monitor.report(root, "b"*64)["seal_present"])
            (self.folder / "requests" / ("a"*64 + ".json")).touch()
            with self.assertRaises(ValueError):
                monitor.report(root, "b"*64)
