"""Artificial page blocks and row files. No key or photos."""
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from h15_build import ALLOWED, development, question
from qwen_local import decode, encoded


class Restricted(TestCase):
    def test_skip(self):
        rows = [dict(pages=[p], tokens=["allowed"]) for p in sorted(ALLOWED)]
        rows.insert(3, dict(pages=[25], tokens=["forbidden"]))
        def limited(raw):
            self.assertNotIn(b"forbidden", raw)
            return decode(raw)
        with patch("h15_build.decode", side_effect=limited):
            self.assertEqual(set(development(encoded(rows))), ALLOWED)

    def test_mixed(self):
        for pages in ([25, 26], [1, 1], [], [26]):
            with self.assertRaises(ValueError):
                development(encoded([{"pages": pages}]))

    def test_projection(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)
            for d in ("rows", "refs", "packet"):
                (path / d).mkdir()
            for s in ("rows/x01_a", "rows/x02_a", "rows/x02_b", "refs/b1"):
                (path / (s + ".png")).write_bytes(b"\x89PNG\r\n\x1a\n" + s.encode())
            q = ("* **A** = \x60X\x60\n* **B** = \x60Y\x60\n"
                 "* **x01** (one image; 1 place): $☐$\n"
                 "* **x02** (two halves; 2 places): $☐ = ☐$\n")
            f = path / "question.md"
            f.write_text(q)
            (path / "refs.md").write_text("## Candidate A = \x60X\x60\n## Candidate B = \x60Y\x60\n* **b1**: $⟦Y⟧$\n")
            case = question(path, path / "packet")
            self.assertEqual([len(x) for x in case["examples"]], [0, 1])
            self.assertEqual([len(r["images"]) for r in case["rows"]], [1, 2])
            self.assertEqual(set(case), {"candidates", "examples", "rows"})
            for bad in (q.replace("2 places", "1 place"), q.replace("x02", "x03"), q.replace("X", "Z")):
                f.write_text(bad)
                with self.assertRaises(ValueError):
                    question(path, path / "packet")
