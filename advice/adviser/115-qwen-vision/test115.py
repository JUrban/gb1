from collections import Counter
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import read115 as r
import score115 as s


def reply(state="seen", left="absent", right="absent"):
    content = json.dumps(dict(image=state, before="-", after="-", left=left, right=right))
    return dict(content=content, finish="stop")


class Availability(unittest.TestCase):
    def setUp(self):
        self.plan = [dict(case=i, scale=1) for i in range(101)]
        self.plan += [dict(case=i, scale=0) for i in range(10)]
        self.empty = [s.s.PASS] * 101

    def test_false_seen_and_no_votes(self):
        seen = s.evaluate(self.plan, [reply()] * 111, self.empty)
        self.assertTrue(seen["checks"]["at_least_90_seen"])
        self.assertFalse(seen["checks"]["at_most_one_false_seen"])
        self.assertEqual(seen["printed"]["exact"], 4)
        rejected = s.evaluate(self.plan, [reply("unavailable")] * 111, self.empty)
        self.assertEqual(rejected["status"]["printed"]["unavailable_with_vote"], 16)
        self.assertEqual(rejected["manuscript"]["total"]["unanswered"], 170)
        self.assertEqual(rejected["pairs"]["equal"]["false_difference"], 0)

    def test_invalid_is_separate(self):
        values = [reply("unavailable", "unclear", "unclear")] * 111
        values[0] = dict(finish="length")
        result = s.evaluate(self.plan, values, self.empty)
        self.assertEqual(result["status"]["manuscript"]["invalid"], 1)
        self.assertEqual(result["status"]["manuscript"]["unavailable_with_vote"], 0)
        with self.assertRaises(ValueError):
            s.evaluate(self.plan[:-1], values[:-1], self.empty)

    def test_exact_and_one_false_seen(self):
        _, truth, _ = s.s.key()
        labels = ["absent", "present"]
        values = [reply("seen", labels[x], labels[y]) for x, y in truth]
        values += [reply("unavailable", "unclear", "unclear")] * 9 + [reply()]
        result = s.evaluate(self.plan, values, self.empty)
        self.assertTrue(all(result["checks"].values()))
        self.assertEqual(result["change_from_native_diagnostic"]["gained"], 85)
        self.assertEqual(result["pairs"]["single_change"]["exclusive"]["wins"], 55)
        self.assertEqual(result["pairs"]["equal"]["false_difference"], 0)

    @unittest.skipUnless(os.getenv("VISION115_HOST"), "use the private packet for live-path simulation")
    def test_matching_and_envelopes(self):
        host = Path(os.environ["VISION115_HOST"])
        cards = r.prior.decode((host / "packet.json").read_bytes())["cards"]
        order, get = r.jobs(cards)
        self.assertEqual(Counter(flag for _, flag in order), {0: 10, 1: 101})
        negative = set()
        for i, flag in order:
            job = get((i, flag))
            original = r.prior.request(cards[i], 1)
            original["system"] += r.ADD
            if not flag:
                negative.add(job["prompt"])
                original["images"] = []
            self.assertEqual(job, original)
        self.assertEqual(len(negative), 10)

        def serve(server, route, body=None):
            if route == "/v1/models":
                return {"data": [{"id": r.prior.ALIAS}]}
            self.assertEqual(route, "/v1/chat/completions")
            data = r.prior.decode(body)["messages"][1]["content"]
            image = len(data) == 2
            fields = reply("seen" if image else "unavailable")
            return dict(choices=[dict(message=fields, finish_reason="stop")],
                        usage=dict(prompt_tokens=267 if image else 241))

        with tempfile.TemporaryDirectory() as work, patch.object(r.prior.Server, "request", serve):
            dest = Path(work)
            for name in ("packet.json", "plan.json", "sizes.json"):
                (dest / name).write_bytes((host / name).read_bytes())
            live = r.run(dest, "read")
            self.assertEqual(live, r.run(dest, "replay"))
            result = s.evaluate(*live[:2], self.empty)
            self.assertEqual(result["status"]["missing"]["unavailable"], 10)
            self.assertEqual(result["status"]["printed"]["seen"], 16)
            path = next((dest / "calls").glob("*.json"))
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaises(ValueError):
                r.run(dest, "replay")
