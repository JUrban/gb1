"""Synthetic budget checks exercise both token counters without a completion endpoint."""
from unittest import TestCase

from vision_size import measure
from qwen_local import decode


class Counter:
    model = "test"
    reasoning_budget = 256
    n = 30

    def check(self):
        pass

    def request(self, route, body=None):
        if route == "/props":
            return {"default_generation_settings": {"n_ctx": 541}}
        if route == "/apply-template":
            return {"prompt": "formatted"}
        if route == "/tokenize":
            return {"tokens": list(range(20))}
        if route != "/v1/chat/completions/input_tokens":
            raise AssertionError("Unexpected endpoint")
        request = decode(body)
        assert request["reasoning_budget_tokens"] == self.reasoning_budget
        return {"input_tokens": self.n}


def job(images=True):
    return dict(prompt="query", system="system", schema={}, images=[b"\xff\xd8\xffx"] if images else [],
                max_tokens=64, tag="trial")


class Sizing(TestCase):
    def test_duplicates_and_reserve(self):
        jobs = [job(), job(False), job()]
        got = measure(Counter(), jobs, retry=256)
        self.assertEqual((got["images"], got["image_requests"], got["unique"], got["requests"]), (2, 2, 2, 3))
        self.assertEqual((got["prompt_tokens"], got["longest_prompt"], got["minimum_spare"]), (80, 30, -1))
        short = measure(Counter(), jobs)
        self.assertEqual(short["minimum_spare"], 191)
        self.assertEqual(got["ordered_sha256"], short["ordered_sha256"])
        self.assertNotEqual(got["ordered_sha256"], measure(Counter(), jobs[1:]+jobs[:1])["ordered_sha256"])

    def test_no_missing_or_changed_counts(self):
        class Moving(Counter):
            def request(self, route, body=None):
                self.n += 1
                return super().request(route, body)
        for jobs, retry in (([], None), ([job(), job()], None), ([job()], 256), ([job()], 64)):
            with self.assertRaises(ValueError):
                measure(Moving(), jobs, retry)
