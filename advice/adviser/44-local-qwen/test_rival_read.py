"""One word hidden in both conditions. No production files or model required."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import rival_read as r
from rival_score import gate
from test_primer import png


class Fake:
    model = r.ALIAS
    reasoning_budget = 256

    def __init__(self, fail):
        self.fail = fail
        self.requests = []

    def request(self, route, body):
        self.requests.append(r.decode(body))
        if self.fail:
            raise r.Truncated
        choice = dict(finish_reason="stop", message=dict(content='{"pick":"A"}'))
        return dict(choices=[choice])


class RivalReadTest(TestCase):
    def test_registration(self):
        self.assertEqual(gate(8, 11, 301), 1)
        self.assertEqual(gate(7, 12, 400), 3)
        self.assertEqual(gate(7, 12, 401), 0)
        self.assertEqual(gate(7, 11, 300), 0)

    def test_reverse(self):
        self.assertEqual([r.decided(x, False) for x in "ABX"], ["draft", "rival", "unsure"])
        self.assertEqual([r.decided(x, True) for x in "ABX"], ["rival", "draft", "unsure"])

    def test_hide(self):
        lines = {(3, 0): ["alpha"], (3, 1): ["beta", "original"], (4, 2): ["other"]}
        options = ["rival", "original"]
        p = r.present(lines, (3, 1), 1, options)
        self.assertNotIn("other", p)
        self.assertEqual(p.count("original"), 1)
        self.assertIn("beta [...]", p)
        self.assertIn("A = rival", p)
        self.assertEqual(p.rsplit("\n", 2)[0],
                         r.present(lines, (3, 1), 1, options[::-1]).rsplit("\n", 2)[0])

    def test_limits_and_replay(self):
        for failure in (False, True):
            with TemporaryDirectory() as root:
                client = Fake(failure)
                for reverse in [True, False]:
                    for condition in r.CONDITIONS:
                        job = (dict(page=3, row=0, condition=condition, reverse=reverse),
                               str(reverse), [png("black")] if condition == "image" else [])
                        result = r.one(Path(root), client, job)
                        expected = "failed" if failure else ("rival" if reverse else "draft")
                        self.assertEqual(result["answer"], expected)
                        offline = r.VerifyCache(r.PORT, r.ALIAS, reasoning_budget=256)
                        self.assertEqual(result, r.one(Path(root), offline, job))
                expected = [320, 512] if failure else [320]
                self.assertEqual([q["max_tokens"] for q in client.requests], expected*4)
