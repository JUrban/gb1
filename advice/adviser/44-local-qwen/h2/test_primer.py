"""Notation guide isolation, exact image pairing and retry tests on synthetic data."""
from io import BytesIO
from pathlib import Path
import tempfile
import unittest

from PIL import Image

import primer as p


def png(color):
    data = BytesIO()
    Image.new("RGB", (36, 16), color).save(data, format="PNG")
    return data.getvalue()


class Fake:
    model = p.ALIAS

    def __init__(self, fail):
        self.fail = fail
        self.requests = []

    def request(self, route, body):
        self.requests.append(p.decode(body))
        if self.fail:
            raise p.Truncated
        result = dict(expressions=["@Phi"])
        return dict(choices=[dict(finish_reason="stop", message=dict(content=p.encoded(result).decode()))])


class PrimerTest(unittest.TestCase):
    def test_strict_separation(self):
        cases = p.cases()
        self.assertEqual(len(set(cases)), 234)
        self.assertEqual({page for page, _, _ in cases}, {40, 73, 86, 110, 111})
        self.assertEqual([(a, sum(case[2] == a for case in cases)) for a in p.ARMS],
                         [("text", 117), ("illustrated", 117)])
        guide = {(49, 3): ("F", "H", ["a"], True), (49, 0): ("M", "H", ["b"], True),
                 (49, 1): ("F", "H", ["abc"], False), (78, 4): ("M", "H", ["xy"], True),
                 (78, 5): ("S", "H", [], True), (78, 6): ("F", "L", ["abcdef"], True)}
        self.assertEqual(p.select(guide), [(49, 0), (78, 4), (78, 5)])
        guide[110, 4] = "F", "H", ["x"], True
        with self.assertRaises(ValueError):
            p.select(guide)

    def test_same_target_and_labels(self):
        raw, sheet = png("black"), png("white")
        labels = [["@seq"], []]
        a, b = [p.present(raw, labels, sheet, arm) for arm in p.ARMS]
        self.assertEqual(a[0], b[0])
        self.assertIn('1. ["@seq"]', a[0])
        self.assertEqual(b[1], [sheet] + a[1])
        self.assertEqual(a[1], [p.presentation(raw, "large")[1]])

    def test_cache_arms_do_not_collide(self):
        with tempfile.TemporaryDirectory() as root:
            server = Fake(False)
            for _ in range(2):
                for arm in p.ARMS:
                    out = p.one(Path(root), (40, 0, arm), png("red"), [[]], png("black"), server)
                    self.assertEqual(out["expressions"], [r"\Phi"])
            self.assertEqual(len(server.requests), 2)
            self.assertEqual(len(list(Path(root).glob("requests/*.json"))), 2)

    def test_truncation_survives_resume(self):
        with tempfile.TemporaryDirectory() as root:
            server = Fake(True)
            for _ in range(2):
                out = p.one(Path(root), (40, 0, "text"), png("red"), [[]], png("black"), server)
                self.assertEqual(out["failure"], "truncated_twice")
            self.assertEqual([r["max_tokens"] for r in server.requests], [1024, 2048])


if __name__ == "__main__":
    unittest.main()
