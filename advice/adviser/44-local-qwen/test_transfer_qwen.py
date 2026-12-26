"""Simulated page, partial transport failure, sealed layers and offline checks."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import transfer_qwen as q


def fixture():
    rows = []
    for i, t in enumerate(["eins ¤ .", "¤", "", "a", "b", "c", "d", "e", "f"]):
        rows.append(dict(line=i, lm_text=t, greedy=t, nbest=[dict(text=t)] if t else []))
    return dict(page="A018", lines=rows)


class Mock(q.Client):
    def __init__(self, fail=False):
        super().__init__()
        self.calls = []
        self.fail = fail

    def request(self, route, body):
        req = q.decode(body)
        self.calls.append(req["max_tokens"])
        schema = req["response_format"]["json_schema"]["schema"]
        if "00" not in schema["properties"]:
            raise q.Cutoff
        answer = {k: dict(strict="", best="", changes=[]) for k in schema["properties"]}
        answer["00"].update(strict="eins ¤.", best="zwei ¤.")
        if self.fail:
            answer.pop("00")
        return {"choices": [dict(finish_reason="stop", message=dict(content=q.encoded(answer).decode()))]}


class TransferQwen(unittest.TestCase):
    def test_planner(self):
        page = fixture()
        (first, req), (last, _) = list(q.groups("A018", page))
        self.assertEqual(list(first), ["00", "03", "04", "05", "06"])
        self.assertEqual(list(last), ["07", "08"])
        self.assertIn("row 01", req["prompt"])
        self.assertIn("row 08", req["prompt"])
        self.assertIn(q.NEUTRAL, req["system"])
        self.assertNotIn("1929", req["system"])
        self.assertEqual(req["images"], [])
        with self.assertRaises(ValueError):
            list(q.groups("B018", page))
        page["lines"][0]["text"] = "reference"
        with self.assertRaises(ValueError):
            list(q.groups("A018", page))

    def test_seal(self):
        raw = q.encoded(fixture())
        with TemporaryDirectory() as d, redirect_stdout(StringIO()):
            root = Path(d)
            server = Mock()
            args = ("A018", raw, q.sha(raw), root)
            sealed = q.process(*args, server)
            self.assertEqual(server.calls, [4648, 4648, 6144])
            def layer(k):
                return q.load(root / k / "A018.json")["lines"]
            self.assertEqual(layer("strict")[0]["text"], "eins ¤ .")
            self.assertEqual(layer("best")[0]["text"], "zwei ¤ .")
            self.assertEqual(layer("strict")[1]["status"], "context")
            self.assertEqual(layer("strict")[2]["text"], "")
            self.assertEqual(layer("strict")[-1], dict(line=8, text="f", status="length"))
            self.assertEqual(sealed, q.process(*args, q.Client(True)))
            self.assertEqual(sealed, q.process(*args, server))
            self.assertEqual(len(server.calls), 3)
            path, = list((root / "requests").glob("*.json"))
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaises(ValueError):
                q.process(*args, q.Client(True))

    def test_resume_missing_records(self):
        raw = q.encoded(fixture())
        for item, error in (("request", FileNotFoundError), ("failure", FileNotFoundError),
                            ("null", ValueError)):
            with self.subTest(item=item), TemporaryDirectory() as d, redirect_stdout(StringIO()):
                root = Path(d)
                args = ("A018", raw, q.sha(raw), root)
                q.process(*args, Mock())
                path, = list((root / "requests").glob("*.json"))
                failed, = [f for f in (root / "decisions").glob("*.json") if q.load(f)["status"] == "length"]
                if item == "null":
                    failed.write_text("null")
                else:
                    (path if item == "request" else failed).unlink()
                def snapshot():
                    return {p: p.read_bytes() for p in root.rglob("*.json")}
                before = snapshot()
                server = Mock()
                with self.assertRaises(error):
                    q.process(*args, server)
                self.assertEqual(server.calls, [])
                self.assertEqual(snapshot(), before)

    def test_resume_partial(self):
        raw = q.encoded(fixture())
        with TemporaryDirectory() as d, redirect_stdout(StringIO()):
            root = Path(d)
            args = ("A018", raw, q.sha(raw), root)
            sealed = q.process(*args, Mock())
            (root/"best/A018.json").unlink()
            server = Mock()
            self.assertEqual(sealed, q.process(*args, server))
            self.assertEqual(server.calls, [])
            for k in ("calls", "strict", "best"):
                (root/k/"A018.json").unlink()
            path, = list((root / "requests").glob("*.json"))
            saved = path.read_bytes()
            path.unlink()
            with self.assertRaises(FileNotFoundError):
                q.process(*args, server)
            self.assertEqual(server.calls, [])
            path.write_bytes(saved)
            failed, = [f for f in (root / "decisions").glob("*.json") if q.load(f)["status"] == "length"]
            failed.unlink()
            self.assertEqual(sealed, q.process(*args, server))
            self.assertEqual(server.calls, [4648, 6144])

    def test_resume_sealed_run_works_entirely_offline(self):
        key = "A018"
        data = fixture()
        tasks = list(q.groups(key, data))
        data["lines"].extend(dict(line=i, lm_text="") for i in range(len(data["lines"]), 5018))
        raw = q.encoded(data)
        with TemporaryDirectory() as d, redirect_stdout(StringIO()), \
                patch.object(q, "order", return_value=[key]), patch.object(q, "groups", return_value=tasks):
            root = Path(d)
            out = root/"destination"
            q.save_new(root/"readings"/(key+".json"), data)
            optical = (root/"readings"/(key+".json")).read_bytes()
            self.assertEqual(q.decode(optical), q.decode(raw))
            q.save_new(root/"sealed.json", {key:q.sha(optical)})
            args = (root, q.sha((root/"sealed.json").read_bytes()), out, "read")
            with patch.object(q, "Client", return_value=Mock()), patch.object(Mock, "check"):
                q.run(*args)
            with patch.object(q.Client, "request", side_effect=AssertionError):
                q.run(*args)
                layer = out/"A/best/A018.json"
                layer.unlink()
                with self.assertRaises(FileNotFoundError):
                    q.run(*args)
                self.assertFalse(layer.exists())

    def test_timeout_does_not_change_cache_or_success_policy(self):
        for value in (0, -1, True):
            with self.assertRaises(ValueError):
                q.Client(timeout=value)
        raw = q.encoded(fixture())
        with TemporaryDirectory() as d, redirect_stdout(StringIO()):
            path = Path(d)
            args = ("A018", raw, q.sha(raw), path)
            with patch.object(q.Server, "request", side_effect=TimeoutError):
                with self.assertRaises(TimeoutError):
                    q.process(*args, q.Client())
            self.assertFalse(list(path.rglob("*.json")))
            sealed = q.process(*args, Mock())
            client = q.Client(replay=True, timeout=2400)
            self.assertEqual(client.timeout, 2400)
            self.assertEqual(sealed, q.process(*args, client))

    def test_validation(self):
        raw = q.encoded(fixture())
        with TemporaryDirectory() as d, redirect_stdout(StringIO()):
            path = Path(d)
            args = ("A018", raw, q.sha(raw), path)
            with self.assertRaises(FileNotFoundError):
                q.process(*args, q.Client(True))
            q.process(*args, Mock(True))
            row = q.load(path / "best/A018.json")["lines"][0]
            self.assertEqual(row, dict(line=0, text="eins ¤ .", status="validation"))
            q.process(*args, q.Client(True))

    def test_transport(self):
        server = q.Client()
        for content in ("invalid", "[]", '{"a":1,"a":2}'):
            choice = dict(finish_reason="stop", message=dict(content=content))
            with patch.object(q.Server, "request", return_value={"choices": [choice]}):
                with self.assertRaises(q.Invalid):
                    server.request("/v1/chat/completions")
        with patch.object(q.Server, "request", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                server.request("/v1/chat/completions")


if __name__ == "__main__":
    unittest.main()
