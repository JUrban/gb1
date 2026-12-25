"""Small, offline checks of the local completion client and text adapter."""
import json
from pathlib import Path
import sys
import tempfile
from unittest import TestCase
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import qwen_local as local
import qwen_text as text

raises = TestCase().assertRaises
SAMPLE = """PAGE 007

row p011.03
  note  : row 03 of page 011, read here
  first : wort ¤ .

row 00
  first : ¤ .

row 01   [not read by the recogniser: no text line]

""" + "".join(f"row {i:02d}\n  first : wort {i}\n\n" for i in range(2, 8))


def fixture(root):
    folder = Path(root)
    (folder / "pages").mkdir()
    (folder / "pages/p007.txt").write_text(SAMPLE)
    (folder / "INSTRUCTIONS.md").write_text(
        "base\n## What to deliver\nold schema\n## The order of the rows\nthese keys")
    return folder


def retain(keys):
    return {k: dict(strict="", best="", changes=[]) for k in keys}


def test_group_control_has_same_targets_and_preserves_writer_keys():
    def read(context):
        calls = []

        def capture(**kw):
            calls.append(kw)
            return retain(kw["schema"]["required"])

        answer = text.read_page(folder, 7, capture, context)
        assert answer == {"page": 7, "rows": {}}
        assert all(not c["images"] for c in calls)
        assert all("old schema" not in c["system"] and "these keys" in c["system"] for c in calls)
        assert [c["schema"]["required"] for c in calls] == [["p011.03", "02", "03", "04", "05"], ["06", "07"]]
        return calls

    with tempfile.TemporaryDirectory() as root:
        folder = fixture(root)
        page, group = read("page"), read("group")
        assert "wort 7" in page[0]["prompt"] and "wort 7" not in group[0]["prompt"]
        assert "wort ¤ ." in page[1]["prompt"] and "wort ¤ ." not in group[1]["prompt"]


def test_bad_row_and_note_detection():
    for s in ("", SAMPLE.replace("PAGE 007", "PAGE 008"), SAMPLE.replace("first", "known"),
              SAMPLE.replace("02", "03"), SAMPLE.replace("p011.03", "p011/03"),
              SAMPLE.replace("wort 7", "wort 7\n  first : repeated")):
        with raises(ValueError):
            text.page_rows(s, 7)
    with raises(ValueError):
        local.decode('{"rows":{},"rows":{}}')
    change = {"from": "wort", "to": "größe", "kind": "raw", "sure": 91, "why": "raw"}
    item = dict(strict="Größe ¤ .", best="", changes=[change])
    target = {"p011.03": "wort ¤ ."}
    assert text.checked({"p011.03": item}, target)["p011.03"]["best"] == "grösse ¤ ."
    for r in ({}, {"03": item}, {"p011.03": dict(item, best="a\nb")},
              {"p011.03": dict(item, changes=[dict(change, sure=True)])}):
        with raises(ValueError):
            text.checked(r, target)


class Fake:
    model = "fake"

    def __init__(self):
        self.sent = []

    def check(self):
        pass

    def request(self, route, body):
        assert route == "/v1/chat/completions"
        request = local.decode(body)
        self.sent.append(request)
        assert not request["chat_template_kwargs"]["enable_thinking"]
        assert request["temperature"] == 0
        outputs = retain(request["response_format"]["json_schema"]["schema"]["required"])
        return dict(choices=[dict(finish_reason="stop", message=dict(content=json.dumps(outputs)))])


def test_resume_after_interruption_and_reject_stale_files():
    with tempfile.TemporaryDirectory() as root:
        folder = fixture(root)
        server = Fake()
        results = local.run("text", folder, server, pages=[7])
        path = folder / "answers/p007.json"
        assert json.loads(path.read_bytes()) == {"page": 7, "rows": {}}
        assert len(server.sent) == 2
        path.unlink()
        assert local.run("text", folder, server) == results
        assert path.is_file() and len(server.sent) == 2
        path.write_text('{"human":true}')
        with raises(ValueError):
            local.run("text", folder, server)
        assert json.loads(path.read_bytes()) == {"human": True}
        (folder / "local/pages/p007.json").unlink()
        with raises(FileExistsError):
            local.run("text", folder, server)
        for pages in ([], [7, 7], [8]):
            with raises(ValueError):
                local.run("text", folder, server, pages)
        assert len(server.sent) == 2


def test_client_refuses_remote_redirect_and_truncated_answer():
    server = local.Server(18123, "dummy")
    with patch.object(local.http.client, "HTTPConnection") as ctor:
        response = ctor.return_value.getresponse.return_value
        response.status = 302
        response.read.return_value = b"private text"
        with raises(RuntimeError) as error:
            server.check()
        assert "private" not in str(error.exception)
        ctor.assert_called_once_with("127.0.0.1", 18123, timeout=600)
        assert ctor.return_value.request.call_count == 1
        response.status = 200
        response.read.return_value = b'{"data":[{"id":"other"}]}'
        with raises(ValueError):
            server.check()
        with tempfile.TemporaryDirectory() as root:
            response.read.return_value = b'{"choices":[{"finish_reason":"length"}]}'
            folder = fixture(root)
            with raises(ValueError):
                local.read_one(folder, "text", 7, server, "page")
            assert not list(folder.rglob("*.json"))
    with raises(ValueError):
        local.image_part(b"invalid")
    encoded = local.image_part(b"\xff\xd8\xff")
    assert encoded["image_url"]["url"].startswith("data:image/jpeg;base64,")
