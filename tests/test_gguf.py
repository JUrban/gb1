"""Small offline checks of the local sequence scorer, with a stub executable."""
import json
from pathlib import Path
import sys
import tempfile
from unittest import TestCase
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # pipeline.py: scripts/run_tests.py does not put the repository root on the path
from htr import gguf

raises = TestCase().assertRaises


def setup(folder):
    root = Path(folder)
    gg, binary = root / "synthetic.gguf", root / "helper"
    gg.write_bytes(b"synthetic")
    binary.write_text("""#!/usr/bin/env python3
import sys
print('ready 1234', flush=True)
src = sys.stdin.buffer
while line := src.readline():
    a, n = map(int, line.split())
    x, y = src.read(a).decode(), src.read(n).decode()
    print('3 2 -1 -2' if y.strip() == 'größer' else '3 1 -15', flush=True)
""")
    binary.chmod(0o700)
    return gg, binary, root / "cache"


def test_utf8_frame_and_invalid_results():
    assert gguf.frame("a\nß", " ") == b"4 1\na\n\xc3\x9f "
    assert gguf.parse(b"3 2 -1 -2") == dict(prefix_tokens=3, tokens=2, logp=-3)
    for wrong in (b"", b"1 0", b"1 1 -inf", b"0 1 -2", b"3 3 -2", b"4 1 1", b"1 1 nan", b"1024 2 -1 -2"):
        with raises(ValueError):
            gguf.parse(wrong)


def test_native_scores_bind_weights_and_offline_replay():
    with tempfile.TemporaryDirectory() as folder:
        model, binary, cache = setup(folder)
        with gguf.Scorer(model, binary, cache) as scorer:
            live = scorer.logprobs("Kontext", ["größer", "weniger", "größer"])
            assert live == [-3, -15, -3]
            assert len(scorer.calls) == 3
        assert len(list((cache / "requests").glob("*.json"))) == 2
        assert all("Kontext" not in p.read_text() for p in cache.rglob("*.json"))
        with patch.object(gguf.subprocess, "Popen", side_effect=AssertionError):
            assert gguf.Scorer.replay(cache).logprobs("Kontext", ["größer", "weniger", "größer"]) == live
            with raises(FileNotFoundError):
                gguf.Scorer.replay(cache).logprobs("changed", ["größer"])
        with raises(ValueError):
            gguf.Scorer(model, binary, cache, layers=1)
        model.write_bytes(b"other")
        with raises(ValueError):
            gguf.Scorer(model, binary, cache)


def test_gguf_cache_cannot_relabel_arbitrary_files():
    with tempfile.TemporaryDirectory() as folder:
        model, binary, cache = setup(folder)
        (cache / "requests").mkdir(parents=True)
        (cache / "requests/unbound.json").write_text("{}")
        with raises(ValueError):
            gguf.Scorer(model, binary, cache)
        with raises(ValueError):
            gguf.Scorer(model, binary, cache, expected_sha256="0"*64)
        assert not (cache / "reader.json").exists()


def test_pipeline_keeps_gguf_identity_and_retries_interrupted_realignment():
    import pipeline
    from htr import rescore, read_pages
    with tempfile.TemporaryDirectory() as folder:
        model, binary, _ = setup(folder)
        path = Path(folder) / "readings/A.json"
        path.parent.mkdir()
        original = dict(blind=True, lines=[dict(line=0, lm_text="weniger", nbest=[
            dict(text="weniger", score=-1), dict(text="größer", score=-2)])])
        path.write_text(json.dumps(original))
        man = [dict(name="A")]
        gguf_options = dict(gguf=model, helper=binary)
        with patch.object(read_pages, "realign") as realign, patch.object(rescore, "written", lambda x: x):
            pipeline.stage_rescore(man, folder, "a1", gguf_options)
            realign.assert_called_once()
            result = json.loads(path.read_bytes())
            assert result["lines"][0]["lm_text"] == "größer"
            assert result["rescored"]["model"] == model.name
            assert result["rescored"]["weights_sha256"] == gguf.digest(model)
            for candidate in result["lines"][0]["nbest"]:
                key = candidate["llm_request"]
                assert (Path(folder) / "rank_gguf/requests" / f"{key}.json").exists()
            # Fake realign left stale_positions set, as if interrupted.
            realign.reset_mock()
            pipeline.stage_rescore(man, folder, "a1", gguf_options)
            realign.assert_called_once()
            assert json.loads(path.read_bytes()) == result
            with raises(ValueError):
                pipeline.stage_rescore(man, folder, "a1", dict(gguf_options, threads=2))
