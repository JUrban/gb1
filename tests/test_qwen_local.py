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


def test_all_three_prepared_passes_apply_to_a_private_fixture():
    """Exercise routing, image review, carry, and the final provisional mark."""
    from PIL import Image
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import pipeline
    from edition import machine

    class Reader(Fake):
        def request(self, route, body):
            fields = local.decode(body)["response_format"]["json_schema"]["schema"]["properties"]
            if "marks" in fields:
                answer = dict(page=1, page_number=None, rows=[], marks=[], continues_at=None,
                              order=[1, 0], remarks="")
            elif "page" not in fields:
                assert list(fields) == ["01", "00"]
                answer = retain(fields)
                answer["00"].update(strict="eine aussage", changes=[
                    {"from": "aussagen", "to": "aussage", "kind": "raw", "why": "raw", "sure": 91}
                ])
            else:
                answer = dict(page=1, rows={"00": dict(final="eine aussage", checks=[]),
                                            "01": dict(final="zweiter satz", checks=[
                                                dict(word="satz", verdict="confirmed", to="", seen="loop", sure=99)])})
            return dict(choices=[dict(finish_reason="stop", message=dict(content=json.dumps(answer)))])

    with tempfile.TemporaryDirectory() as root:
        d = Path(root)
        for folder in ("pages", "lines", "readings"):
            (d / folder).mkdir()
        Image.new("RGB", (380, 450), "white").save(d / "pages/A.png")
        man = [dict(name="A", photo="photo.png", image="pages/A.png", side="S")]
        (d / "pages.json").write_text(json.dumps(man))
        boxes = [dict(line=i, bbox=[60, y, 350, y + 60]) for i, y in enumerate((120, 240))]
        (d / "lines/A.json").write_text(json.dumps(dict(lines=boxes)))
        rows = [dict(line=i, greedy=t, lm_text=t, nbest=[{"text": t}])
                for i, t in enumerate(("eine aussagen", "zweiter satz"))]
        rows[0]["greedy"] = "eine aussage"
        (d / "readings/A.json").write_text(json.dumps(dict(page="A", blind=True, lines=rows)))
        server = Reader()
        for stage, prepare in [("layout", pipeline.stage_passes_layout), ("text", pipeline.stage_passes_text),
                               ("look", pipeline.stage_passes_look)]:
            prepare(man, root)
            local.run(stage, d / "passes" / stage, server)
        with patch.dict(machine._CACHE, {"tc": {}}):
            pipeline.stage_passes_apply(man, root)
        result = json.loads((d / "readings_corrected/A.json").read_text())
        assert result["local_reader"] == {"passes": ["layout", "text", "look"], "calibration": "unvalidated"}
        assert result["lines"][0]["corrected"]["text"] == "eine aussage"
        assert result["lines"][0]["corrected"]["looked"]
        assert result["lines"][1]["corrected"]["words"][1]["cat"].endswith("| unchecked")
        saved = json.loads((d / "passes/look/answers/p001.json").read_text())
        assert saved["rows"]["01"]["checks"][0]["verdict"] == "confirmed"
        # Ordinary image readers keep their existing calibration behaviour.
        import look_again
        table = json.loads((Path(pipeline.HERE) / "config/look_again_calibration.json").read_text())
        manual = look_again.corrected_line2(rows[1], None, saved["rows"]["01"], table)
        assert manual["words"][1]["cat"].endswith("| confirmed 85+")
        assert "Experimental local Qwen reading" in (d / "A.md").read_text()
        assert "corrected" not in json.loads((d / "readings/A.json").read_text())["lines"][0]


def test_budget_is_opt_in_bound_to_request_and_caches_only_final_output():
    for value in (True, -1, 4097):
        with raises(ValueError):
            local.Server(local.PORT, local.ALIAS, reasoning_budget=value)
    server = local.Server(local.PORT, local.ALIAS)
    sent = []

    def send(route, body):
        sent.append(local.decode(body))
        return {"choices": [dict(finish_reason="stop",
                                 message=dict(content='{"value":7}', reasoning_content="discard-this-field"))]}

    server.request = send
    with tempfile.TemporaryDirectory() as root:
        cache = Path(root)
        for budget in (0, 512, 2048, 512):
            server.reasoning_budget = budget
            answer = local.Ask(server, cache)(system="test", prompt="test", images=[],
                                               schema=text.fields({"value": {"type": "integer"}}),
                                               max_tokens=2600, tag="test")
            assert answer == {"value": 7}
        assert len(sent) == 3
        assert sent[0]["chat_template_kwargs"]["enable_thinking"] is False
        assert "reasoning_effort" not in sent[0]
        for body, budget in zip(sent[1:], (512, 2048)):
            assert body["chat_template_kwargs"]["enable_thinking"] is True
            assert body["reasoning_effort"] == "low"
            assert body["reasoning_budget_tokens"] == budget
            assert body["max_tokens"] == 2600 + budget
        assert len(list(cache.glob("*.json"))) == 3
        assert all("discard-this-field" not in f.read_text() for f in cache.glob("*.json"))


def test_spacing_repair_is_explicit_and_ordinal():
    assert text.restore_spacing("¤ . ¤, wort", "¤. ¤, ding") == "¤ . ¤, ding"
    assert text.restore_spacing("¤ . ¤ ,", "¤. ¤.") == "¤ . ¤."
    assert text.restore_spacing("¤ . ¤ ,", "¤.") == "¤."
    assert text.restore_spacing("¤ .", "¤,") == "¤,"
    assert text.restore_spacing("¤ .", "wort¤.") == "wort¤."
    item = {"03": dict(strict="dann ¤.", best="und ¤.", changes=[])}
    first = {"03": "dann ¤ ."}
    assert text.checked(item, first)["03"]["strict"] == "dann ¤."
    cleaned = text.checked(item, first, preserve_spacing=True)["03"]
    assert cleaned == dict(strict="dann ¤ .", best="und ¤ .", changes=[])


def test_verify_cache_never_connects_or_recovers_missing_files():
    with tempfile.TemporaryDirectory() as root:
        folder = fixture(root)
        server = Fake()
        offline = local.VerifyCache(local.PORT, server.model)
        live = local.run("text", folder, server)

        def snapshot():
            return {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in folder.rglob("*") if p.is_file()}

        with patch.object(local.http.client, "HTTPConnection") as ctor:
            before = snapshot()
            assert local.run("text", folder, offline) == live
            assert snapshot() == before
            with raises(FileNotFoundError):
                local.run("text", folder, offline, context="group")
            assert snapshot() == before
            (folder / "answers/p007.json").unlink()
            missing = snapshot()
            with raises(FileNotFoundError):
                local.run("text", folder, offline)
            assert snapshot() == missing
            ctor.assert_not_called()


def test_reader_profile_prevents_alias_reuse_and_excludes_secrets():
    with tempfile.TemporaryDirectory() as root:
        folder = fixture(root)
        server = Fake()
        profile = dict(run="trial-1", model="model-a", alias=server.model, weights_sha256="1"*64)
        with raises(ValueError):
            local.run("text", folder, server, profile=dict(profile, unknown="discard"))
        assert not list(folder.rglob("*.json"))
        first = local.run("text", folder, server, profile=profile)
        bound = folder / "local/reader.json"
        assert first[0]["reader_sha256"] == local.hashlib.sha256(bound.read_bytes()).hexdigest()
        assert local.decode(bound.read_bytes())["profile"] == profile
        assert local.run("text", folder, server, profile=profile) == first
        offline = local.VerifyCache(local.PORT, server.model)
        assert local.run("text", folder, offline) == first
        for other in (None, dict(profile, weights_sha256="2"*64), dict(profile, run="trial-2")):
            with raises(ValueError):
                local.run("text", folder, server, profile=other)
        with raises(ValueError):
            local.run("text", folder, server, profile=profile, preserve_spacing=True)
        assert len(server.sent) == 2


def test_unbound_historical_cache_cannot_acquire_a_model_claim():
    with tempfile.TemporaryDirectory() as root:
        folder = fixture(root)
        server = Fake()
        local.save_new(folder / "local/requests/old.json", {})
        profile = dict(run="trial-1", model="model-a", alias=server.model, weights_sha256="1"*64)
        with raises(ValueError):
            local.run("text", folder, server, profile=profile)
        assert not server.sent
        assert not (folder / "local/reader.json").exists()


def test_text_context_is_a_no_write_no_inference_preflight():
    class Tokenizer:
        model = local.ALIAS
        reasoning_budget = 512
        window = 3221

        def check(self):
            pass

        def request(self, route, body=None):
            if route == "/props":
                return {"default_generation_settings": {"n_ctx": self.window}}
            if route == "/apply-template":
                assert local.decode(body)["max_tokens"] == 3112
                return dict(prompt="formatted synthetic text")
            if route == "/tokenize":
                assert local.decode(body) == dict(content="formatted synthetic text",
                                                   add_special=True, parse_special=True)
                return dict(tokens=list(range(109)))
            raise AssertionError("unexpected generation request")

    with tempfile.TemporaryDirectory() as d:
        folder = fixture(d)
        before = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        server = Tokenizer()
        plan = local.check_text_context(folder, server)
        assert plan["pages"] == 1 and plan["target_rows"] == 7 and plan["requests"] == 2
        assert plan["prompt_tokens"] == 218 and plan["minimum_spare"] == 0
        assert not plan["oversized_requests"]
        server.window -= 1
        plan = local.check_text_context(folder, server, [7], "group")
        assert plan["minimum_spare"] == -1
        assert plan["oversized_requests"] == ["text/group/p007/0", "text/group/p007/1"]
        assert before == {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        assert not (folder / "local").exists()
        with raises(ValueError):
            local.check_text_context(folder, server, [7, 7])
        with raises(ValueError):
            local.Ask(server, None).text_size(images=["unused"])


def test_recorded_page_never_regenerates_evidence():
    with tempfile.TemporaryDirectory() as root:
        folder = fixture(root)
        server = Fake()
        results = local.run("text", folder, server)
        page = folder / "pages/p007.txt"
        page.write_text(SAMPLE.replace("wort 7", "sechs"))
        requests = folder / "local/requests"
        files = {f: f.read_bytes() for f in requests.glob("*.json")}
        with raises(FileNotFoundError):
            local.run("text", folder, server)
        assert files == {f: f.read_bytes() for f in requests.glob("*.json")}
        page.write_text(SAMPLE)
        deleted = next(iter(files))
        deleted.unlink()
        with raises(FileNotFoundError):
            local.run("text", folder, server)
        assert not deleted.exists() and len(server.sent) == 2
        # Both derived files missing means genuinely unfinished. Reuse the
        # surviving group and send just the other one.
        (folder / "answers/p007.json").unlink()
        (folder / "local/pages/p007.json").unlink()
        assert local.run("text", folder, server)[0]["answer_sha256"] == results[0]["answer_sha256"]
        assert len(server.sent) == 3


def test_reject_stale_cached_model_and_image_counts():
    with tempfile.TemporaryDirectory() as root:
        folder = fixture(root)
        server = Fake()
        local.run("text", folder, server)
        (folder / "answers/p007.json").unlink()
        (folder / "local/pages/p007.json").unlink()
        path = next((folder / "local/requests").glob("*.json"))
        original = local.decode(path.read_bytes())
        for fields in ({"model": "other"}, {"images": 1}, {"images": False}):
            path.write_bytes(local.encoded(dict(original, **fields)))
            with raises(ValueError):
                local.run("text", folder, server)
            assert not (folder / "local/pages/p007.json").exists()
        assert len(server.sent) == 2


def test_timeout_affects_transport_only():
    p = local.argparse.ArgumentParser()
    local.arguments(p)
    base = ["text", "--out", "private"]
    for extra, seconds in (([], 600), (["--timeout", "1800"], 1800)):
        with patch.object(local, "run") as run:
            local.main(p.parse_args(base + extra))
        assert run.call_args.args[2].timeout == seconds
    with raises(ValueError):
        local.main(p.parse_args(base + ["--timeout", "0"]))


def test_layout_preflight_uses_generation_body_and_reasoning_budget():
    from PIL import Image
    import qwen_layout

    class Tokenizer:
        model = "local"
        reasoning_budget = 512
        size = 100

        def check(self):
            pass

        def request(self, route, body=None):
            if route == "/props":
                return {"default_generation_settings": {"n_ctx": 2660}}
            assert route == "/v1/chat/completions/input_tokens"
            self.body = body
            return dict(input_tokens=self.size)

    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        pages = folder / "pages"
        pages.mkdir()
        (pages / "p002.txt").write_text("PAGE 002\n\nrow 00 | (nothing read)\nrow 03 | 1:ein 2:¤\n")
        for suffix, _ in qwen_layout.VIEWS:
            Image.new("L", (48, 40), 220).save(pages / f"p002{suffix}.jpg")
        server = Tokenizer()
        plan = local.check_context("layout", folder, server)
        assert plan["images"] == 4 and plan["target_rows"] == 2 and plan["requests"] == 1
        assert plan["minimum_spare"] == 0 and not plan["oversized_requests"]

        def reply(**request):
            assert local.Ask(server, None).body(**request) == server.body
            return dict(page=2, page_number=None, rows=[], marks=[], continues_at=None, order=None, remarks="")

        qwen_layout.read_page(folder, 2, reply)
        server.size += 1
        assert local.check_context("layout", folder, server)["oversized_requests"] == ["layout/p002"]
        for server.size in (0, True, 3.5, None):
            with raises(ValueError):
                local.check_context("layout", folder, server)
        with raises(ValueError):
            local.check_context("layout", folder, server, context="group")
        assert not (folder / "local").exists()


def test_look_preflight_counts_complete_and_short_batches_and_skips_missing_strips():
    from PIL import Image

    class Tokenizer:
        model = "local"

        def __init__(self):
            self.inputs = []

        def check(self):
            pass

        def request(self, route, body=None):
            if route == "/props":
                return {"default_generation_settings": {"n_ctx": 1800}}
            assert route == "/v1/chat/completions/input_tokens"
            data = local.decode(body)
            parts = data["messages"][1]["content"]
            self.inputs.append((sum(c["type"] == "image_url" for c in parts), data["max_tokens"]))
            return {"input_tokens": 200}

    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        (folder / "pages").mkdir()
        (folder / "rows/p008").mkdir(parents=True)
        page = "PAGE 008\n\n" + "\n\n".join(f"row {i:02}\n  first : wort\n  now   : wort" for i in range(5))
        (folder / "pages/p008.txt").write_text(page+"\n")
        server = Tokenizer()
        assert local.check_context("look", folder, server)["requests"] == 0
        for i in (0, 1, 3, 4):
            Image.new("L", (64, 10), 80).save(folder / f"rows/p008/r{i:02}.jpg")
        before = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        plan = local.check_context("look", folder, server)
        assert server.inputs == [(3, 1664), (1, 896)]
        assert plan["requests"] == 2 and plan["images"] == plan["target_rows"] == 4
        assert plan["minimum_spare"] == -64 and plan["oversized_requests"] == ["look-p008-r00-03"]
        assert before == {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        assert not (folder / "local").exists()
