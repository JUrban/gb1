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
