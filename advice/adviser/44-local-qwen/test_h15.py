"""Artificial targets only. Check both orders, rotation, independent caching and replay."""
from collections import Counter
import io
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from h15 import ALIAS, PORT, Reader, VerifyCache, Truncated, present, one, digest, study, encoded, decode


def fake_question(n=3):
    return dict(candidates=["U", "V"], examples=[[dict(text="ref-u", image="ref")], []],
                rows=[dict(text=f"blank {i}", places=i+1,
                           images=[f"{i}a", f"{i}b"] if i%2 else [f"{i}a"]) for i in range(n)])


class Server(Reader):
    def check(self):
        pass

    def request(self, route, body):
        assert route == "/v1/chat/completions"
        request = decode(body)
        assert not request["chat_template_kwargs"]["enable_thinking"]
        return {"choices": [{"finish_reason": "stop", "message": {"content": '{"pick":"B"}'}}]}


class Limited(Reader):
    def request(self, route, body):
        raise Truncated()


class Trial(TestCase):
    def test_orders(self):
        for order, label in (("forward", "A"), ("reverse", "B")):
            prompt, images = present(fake_question(), 1, "examples", order)
            self.assertIn(label+" = U", prompt)
            self.assertIn("for "+label+"  ref-u", prompt)
            self.assertEqual(images, ["ref", "1a", "1b"])
            self.assertIn("blank 1", prompt)
            self.assertNotIn("blank 2", prompt)
            prompt, images = present(fake_question(), 1, "text", order)
            self.assertFalse(images)
            self.assertNotIn("ref-u", prompt)

    def test_shift(self):
        for n in range(2, 14):
            q = fake_question(n)
            target, shift = Counter(), Counter()
            for i, row in enumerate(q["rows"]):
                a, original = present(q, i, "own", "forward")
                b, other = present(q, i, "shift", "forward")
                self.assertEqual(original, row["images"])
                self.assertEqual(other, q["rows"][(i+n//2)%n]["images"])
                self.assertEqual(a.splitlines()[-1], b.splitlines()[-1])
                target.update(original)
                shift.update(other)
            self.assertEqual(target, shift)
        with self.assertRaises(ValueError):
            present(fake_question(1), 0, "shift", "forward")

    def test_distinct_cache(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            path = Path(d)
            a, b = [one(path, Server(PORT, ALIAS), (("single", "text", "forward", 1, i), "same", []))
                    for i in [1, 2]]
            self.assertEqual(a["request"], b["request"])
            self.assertNotEqual(a["file"], b["file"])
            limited = (("single", "text", "forward", 1, 3), "same", [])
            result = one(path, Limited(PORT, ALIAS), limited)
            self.assertEqual(result["pick"], "length")
            self.assertEqual(one(path, VerifyCache(PORT, ALIAS), limited), result)

    def test_freeze(self):
        q = fake_question(2)
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            path = Path(d)
            for name in ("ref", "0a", "1a", "1b"):
                raw = b"\x89PNG\r\n\x1a\n" + name.encode()
                (path / (digest(raw)+".png")).write_bytes(raw)
                q = decode(encoded(q).replace(encoded(name), encoded(digest(raw))))
            packed = encoded(dict(fake=[q]))
            (path / "questions.json").write_bytes(packed)
            out = path / "out"
            with (patch("h15.PLANS", {"fake": 2}), patch("h15.PACKET", digest(packed)), patch("h15.Reader", Server)):
                rows = study(path, out, "read")
                self.assertEqual(len(rows), 16)
                self.assertEqual(study(path, out, "replay"), rows)
                with self.assertRaises(FileExistsError):
                    study(path, out, "read")
                cache = out / rows[0]["file"]
                cache.write_bytes(cache.read_bytes()+b"\n")
                with self.assertRaises(ValueError):
                    study(path, out, "replay")
                cache.unlink()
                with self.assertRaises(FileNotFoundError):
                    study(path, out, "replay")
