"""Writer-order answers can move across pages. Check attribution through passes apply."""
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(ROOT / "src")]
import pipeline
import qwen_local


class Writer:
    model = "test-alias"

    def check(self):
        pass

    def request(self, route, body):
        keys = qwen_local.decode(body)["response_format"]["json_schema"]["schema"]["required"]
        assert keys == ["p011.02", "01"]
        answer = {"p011.02": dict(strict="zwei", best="", changes=[]), "01": dict(strict="", best="", changes=[])}
        return {"choices": [dict(finish_reason="stop", message=dict(content=json.dumps(answer)))]}


def submit(root):
    passes = root/"passes"
    for folder in ("readings", "passes/text/pages", "passes/linecrops/p011", "passes/linecrops/p012"):
        (root/folder).mkdir(parents=True, exist_ok=True)
    man = [{"name": "a", "_number": 11}, {"name": "b", "_number": 12}]
    for item, number in zip(man, (2, 1)):
        line = dict(line=number, greedy="eins", lm_text="eins", nbest=[dict(text="eins")])
        page = dict(page=item["name"], blind=True, lines=[line])
        (root/"readings"/(item["name"]+".json")).write_text(json.dumps(page))
    text = passes/"text"
    (text/"INSTRUCTIONS.md").write_text("reader")
    (text/"keys.json").write_text(json.dumps({"011": [], "012": ["p011.02", "01"]}))
    (text/"pages/p012.txt").write_text("PAGE 012\n\nrow p011.02\n  first : eins\n\nrow 01\n  first : eins")
    qwen_local.run("text", text, Writer(), pages=[12])
    return man


def apply(man, root):
    with patch.object(pipeline, "stage_report"):
        pipeline.stage_passes_apply(man, str(root))
    return [json.loads((root/"readings_corrected"/f"{name}.json").read_bytes()) for name in ("a", "b")]


def test_writer_order_local_text_is_traced_to_physical_page():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        a, b = apply(submit(root), root)
        assert a["lines"][0]["corrected"]["text"] == "zwei"
        assert b["lines"][0]["corrected"]["text"] == "eins"
        assert "local_reader" in a, "routed local edit lacks the provisional confidence warning"
        assert a["local_reader"] == b["local_reader"] == {"passes": ["text"], "calibration": "unvalidated"}
        source, = a["local_sources"]
        own, = b["local_sources"]
        assert source == dict(own, routed_rows=[2])
        assert source["alias"] == "test-alias" and source["packet"] == 12
        assert source["matches_local_answer"]
        assert len(source["reader_sha256"]) == 64


def test_revised_local_packet_retains_both_digests():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        man = submit(root)
        file = root/"passes/text/answers/p012.json"
        body = json.loads(file.read_bytes())
        body["rows"]["p011.02"]["strict"] = "drei"
        file.write_text(json.dumps(body))
        a, b = apply(man, root)
        assert a["lines"][0]["corrected"]["text"] == "drei"
        src, = a["local_sources"]
        assert not src["matches_local_answer"]
        assert src["local_answer_sha256"] != src["answer_sha256"]
        assert src["local_answer_sha256"] == b["local_sources"][0]["local_answer_sha256"]


def test_other_reader_and_unused_local_file_do_not_claim_cross_page_credit():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        man = submit(root)
        file = root/"passes/text/answers/p012.json"
        file.write_text(json.dumps(dict(page=12, rows={"p011.99": dict(strict="zwei")})))
        a, b = apply(man, root)
        assert "local_sources" not in a and "local_reader" not in a
        assert "local_reader" in b
        file.write_text(json.dumps(dict(page=12, rows={"p011.02": dict(strict="drei")})))
        (root/"passes/text/local/pages/p012.json").unlink()
        a, b = apply(man, root)
        assert a["lines"][0]["corrected"]["text"] == "drei"
        assert not any("local_sources" in page or "local_reader" in page for page in [a, b])


def test_report_warns_on_the_physical_page_with_the_local_edit():
    from edition import machine
    with tempfile.TemporaryDirectory() as d, patch.dict(machine._CACHE, {"tc": {}}):
        root = Path(d)
        man = submit(root)
        for m in man:
            m.update(photo="source", image="example.png", side="S")
        pipeline.stage_passes_apply(man, d)
        assert "**Experimental local Qwen reading.**" in (root/"a.md").read_text()
        assert "provisional" in (root/"a.md").read_text()
