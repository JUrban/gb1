"""Private attribution tests using artificial outputs only."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
from unittest import TestCase
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import reader_ledger as ledger

raises = TestCase().assertRaises
reader = {"model": "reader-a", "pipeline": "diplomatic", "revision": "v1", "run": "trial"}


def setup(root):
    root = Path(root)
    (root / "image").write_bytes(b"synthetic-image")
    (root / "answer").write_text("private wording")
    return root, root / "receipts"


def test_replay_never_rebinds_a_frozen_unit_or_reader():
    with tempfile.TemporaryDirectory() as temp:
        root, book = setup(temp)
        def save(profile=reader):
            return ledger.record(root, book, profile, "A", ["image"], ["answer"])
        h = save()
        assert save() == h
        assert ledger.verify(root, book, "trial", "A") == 1
        assert all("private wording" not in p.read_text() for p in book.rglob("*.json"))
        with raises(ValueError):
            save(dict(reader, model="reader-b"))
        for name in ("answer", "image"):
            path = root / name
            original = path.read_bytes()
            path.write_bytes(b"changed")
            with raises(ValueError):
                save()
            with raises(ValueError):
                ledger.verify(root, book, "trial", "A")
            path.write_bytes(original)
        assert save() == h


def test_linked_inputs_and_unsafe_names_fail_closed():
    with tempfile.TemporaryDirectory() as temp:
        root, book = setup(temp)
        (root / "link").symlink_to(root)
        for unit, names in [("../A", ["image"]), ("A", ["../image"]), ("A", [root / "image"]),
                            ("A", ["link/image"]), ("A", []), ("A", ["answer"]), ("A", ["image"] * 2)]:
            with raises(ValueError):
                ledger.record(root, book, reader, unit, names, ["answer"])
        assert not book.exists()


def test_revisions_bind_to_exact_parent_receipt():
    with tempfile.TemporaryDirectory() as temp:
        root, book = setup(temp)
        child = dict(reader, run="trial-2", pipeline="review")
        (root / "new").write_text("revised")
        def revise():
            ledger.record(root, book, child, "A", ["answer"], ["new"], ["trial/A"])
        with raises(FileNotFoundError):
            revise()
        ledger.record(root, book, reader, "A", ["image"], ["answer"])
        revise()
        assert ledger.verify(root, book, "trial-2", "A") == 1
        with (book / ledger.receipt("trial", "A")).open("a") as f:
            f.write(" ")
        with raises(ValueError):
            ledger.verify(root, book, "trial-2", "A")


def test_reverse_lookup_keeps_identical_answers_from_different_models():
    with tempfile.TemporaryDirectory() as temp:
        root, book = setup(temp)
        for model in ["reader-a", "reader-b"]:
            ledger.record(root, book, dict(reader, model=model, run=model), "A", ["image"], ["answer"])
        for query in ["answer", ledger.digest(root / "answer")]:
            out = StringIO()
            args = ["ledger", "--root", str(root), "--ledger", str(book), "find", query]
            with redirect_stdout(out), patch.object(sys, "argv", args):
                ledger.main()
            assert [json.loads(s)["identity"]["model"] for s in out.getvalue().splitlines()] == [
                "reader-a", "reader-b"]
