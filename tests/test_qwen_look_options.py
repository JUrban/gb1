"""Exercise all visual options through the CLI against an offline model stub."""
import argparse
import base64
import json
from pathlib import Path
import sys
import tempfile
from unittest import TestCase
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from scripts.qwen_inventory import metadata
import qwen_local as local
import qwen_look as look

raises = TestCase().assertRaises


def prepared(root):
    folder = Path(root) / "passes/look"
    (folder / "pages").mkdir(parents=True)
    (folder / "rows/p008").mkdir(parents=True)
    rows = ["row 00\n  first : wort\n  now   : wort", "row 01\n  known : withheld"]
    rows += [f"row {i:02d}\n  first : ¤\n  now   : ¤" for i in range(2, 6)]
    rows.append("row 06\n  first : weiter\n  now   : folgerung")
    (folder / "pages/p008.txt").write_text("PAGE 008\n\n" + "\n\n".join(rows) + "\n", encoding="utf-8")
    img = folder / "rows/p008/r00.jpg"
    Image.new("L", (1800, 192), 85).save(img)
    return folder, img


def test_look_options_offline():
    parser = argparse.ArgumentParser()
    local.arguments(parser)
    with tempfile.TemporaryDirectory() as root:
        folder, img = prepared(root)
        args = ["look", "--out", root, "--whole-page", "--checks-first", "--original-strips"]
        sample = lambda extra: parser.parse_args(args + extra)
        record = []
        def request(server, route, body=None):
            if route == "/v1/models":
                return {"data": [{"id": server.model}]}
            if route == "/props":
                return {"default_generation_settings": {"n_ctx": 8192}}
            record.append(body)
            if route == "/v1/chat/completions/input_tokens":
                return {"input_tokens": 3300}
            assert route == "/v1/chat/completions"
            reply = {"page": 8, "rows": {"00": {"checks": [], "final": "wort"}}}
            return {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps(reply)}}]}
        with patch.object(local.Server, "request", request):
            local.main(sample(["--check-context"]))
            assert not (folder / "local").exists()
            local.main(sample([]))
            assert len(record) == 2 and record[0] == record[1]
            body = local.decode(record[0])
            image, text = body["messages"][1]["content"]
            assert base64.b64decode(image["image_url"]["url"].split(",")[1]) == img.read_bytes()
            assert "06 folgerung" in text["text"] and "withheld" not in text["text"]
            props = body["response_format"]["json_schema"]["schema"]["properties"]
            row = props["rows"]["properties"]["00"]
            assert list(row["properties"]) == row["required"] == ["checks", "final"]
            identity = local.decode((folder / "local/reader.json").read_bytes())
            settings = metadata(folder, "look")["settings"]
            assert all(identity["options"][k] is settings[k] is True for k in local.LOOK_OPTIONS)
            for flag in args[3:]:
                changed = parser.parse_args([v for v in args if v != flag])
                with raises(ValueError):
                    local.main(changed)
                changed.verify_cache = True
                with raises(FileNotFoundError):
                    local.main(changed)
            assert len(record) == 2
        with patch.object(local.VerifyCache, "request", side_effect=AssertionError):
            local.main(sample(["--verify-cache"]))
            Image.new("L", (1800, 192), 66).save(img)
            with raises(FileNotFoundError):
                local.main(sample(["--verify-cache"]))


def test_look_options_defaults_and_input_validation():
    with tempfile.TemporaryDirectory() as root:
        folder, img = prepared(root)
        (_, default), = look.look_groups(folder, 8)
        assert default["images"][0] == look._jpeg(look._thumbnail(img, look.ROW_SIZE))
        assert "folgerung" not in default["prompt"] and "withheld" not in default["prompt"]
        assert local._look_options("text", {"checks_first": False}) == {}
        for stage, opts in [("look", {"bogus": True}), ("text", {"whole_page": True}),
                            ("layout", {"checks_first": True}), ("look", {"original_strips": 1})]:
            with raises(ValueError):
                local.check_context(stage, folder, None, look_options=opts)
            with raises(ValueError):
                local.run(stage, folder, None, look_options=opts)
        Image.new("L", (160, 12)).save(img, "PNG")
        with raises(ValueError):
            list(look.look_groups(folder, 8, original_strips=True))
