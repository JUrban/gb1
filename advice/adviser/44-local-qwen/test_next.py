from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from next_pages import ARMS, RUNS, SOURCES, TARGETS, excerpt, prepared, source
from next_read import Client, Truncated, answer, augment, invoke, order
from next_score import report
from qwen_local import decode


class Fake(Client):
    def request(self, route, body):
        req = decode(body)
        prompt = req["messages"][1]["content"][-1]["text"]
        assert "HIDDEN" not in prompt and "test continuation" in prompt
        assert req["reasoning_budget_tokens"] == 2048 and req["max_tokens"] == 4648
        keys = list(req["response_format"]["json_schema"]["schema"]["properties"])
        result = {k: {"strict": "", "best": "", "changes": []} for k in keys}
        return dict(choices=[dict(finish_reason="stop", message={"content": json.dumps(result)})])


def synthetic():
    return [dict(line=i, lm_text="ein wert", greedy="ein wort", spec="T", text="HIDDEN",
                 nbest=[dict(text="ein wort", label="HIDDEN")]) for i in range(10)]


class Next(unittest.TestCase):
    def test_orders_and_exclusions(self):
        for arm in ARMS:
            self.assertEqual(sorted(source(arm, p) for p in TARGETS), [p+1 for p in TARGETS])
        for run in RUNS:
            for p in run:
                self.assertNotIn(source("far", p), (*run, run[-1]+1))
        self.assertFalse(set(SOURCES) & {25, 30, 45, 53, 58, 59, 64, 85, 89, 90, 91, 113, 118})
        self.assertEqual(Counter(a for a, _ in order()[::2]), {"near": 8, "far": 8})

    def test_no_extra_fields(self):
        rows = synthetic()
        rows[0]["lm_text"] = None
        self.assertEqual(excerpt(rows), "\n".join(["ein wert"] * 8))
        rows[1]["lm_text"] = "x" * 1000
        self.assertEqual(excerpt(rows), "x" * 960)
        with self.assertRaises(ValueError):
            augment("bad", "text")

    def test_only_one_ceiling_retry(self):
        with TemporaryDirectory() as d:
            calls = []
            def truncate(**req):
                calls.append(req["max_tokens"])
                raise Truncated
            with self.assertRaises(Truncated):
                invoke(truncate, Path(d), "next", prompt="p\n\nReturn just these rows in order: 00",
                       max_tokens=2600)
            self.assertEqual(calls, [2600, 4096])

    def test_replay(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            folder = root / "near/passes/text"
            for sub in ("pages", "continuations"):
                (folder / sub).mkdir(parents=True)
            (folder / "INSTRUCTIONS.md").write_text("correct rows")
            (folder / "pages/p003.txt").write_text(prepared(3, synthetic()))
            extra = folder / "continuations/p003.txt"
            extra.write_text("test continuation")
            expected = answer(root, "near", 3, Fake())
            self.assertEqual(expected, answer(root, "near", 3, Client(True)))
            extra.write_text("changed")
            with self.assertRaisesRegex(ValueError, "Missing cache"):
                answer(root, "near", 3, Client(True))

    def test_paired_scoring_counts_all_rows(self):
        raw = {p: synthetic() for p in TARGETS}
        for rows in raw.values():
            for row in rows:
                row["text"] = "ein wort"
            rows[0]["approx"] = True
            rows[2]["text"] = ""
        near = {(p, 9): {"strict": "ein wort", "best": "ein wort"} for p in TARGETS}
        result = report(raw, {"near": near, "far": {}})
        self.assertEqual(result["total"]["rows"], 128)
        contrast = result["comparisons"]["strict"]
        self.assertEqual(contrast["near_vs_far"]["saved"], 16)
        self.assertEqual(contrast["by_position"]["last_five"]["saved"], 16)
        self.assertEqual(contrast["saved_by_run"], list(map(len, RUNS)))
        self.assertTrue(contrast["qualified"])


class EchoTest(unittest.TestCase):
    def test_only_new_distinctive_terms(self):
        from next_echo import introduced
        result = introduced("alte alte", "alte größe, neue neue ab ¤ dann", "dann",
                            "alte grösse dann neue", "neue")
        self.assertEqual(result, dict(new=3, in_shown=3, in_control=1, specific=2, specific_to_one_output=1))
