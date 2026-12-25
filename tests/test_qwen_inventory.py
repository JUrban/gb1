"""Offline lookups for synthetic pass folders, including a moved and later edited row."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
from unittest import TestCase
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/"scripts")]
import pipeline
from scripts import qwen_local
from scripts.qwen_inventory import inventory
from scripts.qwen_sources import packet


class Writer:
    model = "example"

    def check(self):
        pass

    def request(self, route, body):
        return {"choices": [dict(finish_reason="stop", message=dict(content=json.dumps(
            {"p011.02": dict(strict="new-answer", best="", changes=[])})))]}


def submit(root, profile=True):
    stage = root/"passes/text"
    (stage/"pages").mkdir(parents=True)
    (stage/"INSTRUCTIONS.md").write_text("private instruction")
    (stage/"pages/p012.txt").write_text("PAGE 012\n\nrow p011.02\n  first : old-answer")
    profile = dict(run="trial-7", model="model-1", alias="example", weights_sha256="b"*64) if profile else None
    with redirect_stdout(io.StringIO()):
        qwen_local.run("text", stage, Writer(), pages=[12], profile=profile)
    return stage


def applied_record(root):
    origin = packet(root/"passes", "text", "012")
    (root/"readings_corrected").mkdir()
    (root/"readings_corrected/a.json").write_text(json.dumps(dict(
        lines=["private line"], local_sources=[dict(origin, routed_rows=[2])])))


def test_inventory_read_only_cli():
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        submit(root)
        applied_record(root)
        def tree():
            return {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
        before = tree()
        out = io.StringIO()
        with (patch.object(sys, "argv", ["pipeline.py", "readers", "--out", name]),
              patch.object(qwen_local.Server, "request", side_effect=AssertionError), redirect_stdout(out)):
            pipeline.main()
        assert tree() == before
        payload = out.getvalue()
        assert all(w not in payload for w in ("new-answer", "old-answer", "private line", "private instruction"))
        report = json.loads(payload)
        assert report["readers"]["text"]["profile"]["run"] == "trial-7"
        assert report["counts"]["identities"] == {"profile": 1}
        assert report["counts"]["states"] == {"matches": 1}
        src, = report["corrected"][0]["sources"]
        assert src["link"] == "current" and src["routed_rows"] == [2] and src["packet"] == 12
        assert src["reader_sha256"] == report["readers"]["text"]["reader_sha256"]


def test_changed_answer_and_replaced_binding():
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        stage = submit(root, profile=False)
        answer = stage/"answers/p012.json"
        answer.write_text('{"page":12,"rows":{}}')
        applied_record(root)
        report = inventory(root)
        assert report["counts"]["identities"] == {"alias_only": 1}
        assert report["packets"][0]["state"] == "edited"
        src, = report["corrected"][0]["sources"]
        assert src["edited_at_apply"] and src["link"] == "current"
        answer.write_text('{"page":12,"rows":{"01":{}}}')
        assert inventory(root)["counts"]["applied_links"] == {"changed_since_apply": 1}
        binding = stage/"local/reader.json"
        binding.write_bytes(binding.read_bytes()+b"\n")
        report = inventory(root)
        assert report["packets"][0]["identity"] == "binding_mismatch"
        assert report["counts"]["applied_links"] == {"different_reader_or_record": 1}
        binding.unlink()
        assert inventory(root)["packets"][0]["identity"] == "binding_mismatch"
        answer.unlink()
        report = inventory(root)
        assert report["counts"]["states"] == {"missing_answer": 1}
        assert report["counts"]["applied_links"] == {"unavailable": 1}


def test_legacy_and_unlabelled_packets():
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        with TestCase().assertRaises(ValueError):
            inventory(root)
        stage = submit(root)
        path = stage/"local/pages/p012.json"
        item = json.loads(path.read_bytes())
        del item["reader_sha256"]
        path.write_text(json.dumps(item))
        assert inventory(root)["packets"][0]["identity"] == "legacy"
        path.unlink()
        assert inventory(root)["counts"]["states"] == {"no_local_record": 1}
        assert "identity" not in inventory(root)["packets"][0]
