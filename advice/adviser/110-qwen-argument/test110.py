from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import read110 as r
import score110 as s


def fake(choice, expression="-", certainty=70):
    return dict(finish="stop", content=json.dumps(dict(
        argument="one\ttwo", rival="third\nfourth", choice=choice,
        expression=expression, certainty=certainty)))


class Argument(unittest.TestCase):
    def test_completion_envelope_and_resumption(self):
        counts = Counter()
        def serve(server, route, body=None):
            if route == "/v1/models":
                return {"data": [{"id": r.ALIAS}]}
            self.assertEqual(route, "/v1/chat/completions")
            counts[r.digest(body)] += 1
            result = fake("not determined")
            return {"choices": [{"message": {"content": result["content"]},
                                 "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 500, "completion_tokens": 31}}

        with tempfile.TemporaryDirectory() as work, patch.object(r.Server, "request", serve):
            dest = Path(work)
            for name in r.PAGES:
                folder = dest / name
                folder.mkdir()
                text = ((s.study.m.H91 / "pages.md").read_text() if name == "original"
                        else s.study.packet.packet()[0])
                (folder / "pages.md").write_text(text)
                (folder / "TASK.md").write_bytes((s.study.m.H91 / "TASK.md").read_bytes())
            with patch.object(r.Ask, "text_size", lambda self, **job:
                              (r.digest(self.body(**job)), 500, r.BUDGET + r.ANSWER)):
                r.run(dest, "plan")
            self.assertEqual(r.digest((dest / "plan.json").read_bytes()), s.PLAN)
            plan, replies, seal = r.run(dest, "read")
            self.assertEqual(counts, Counter(x["pin"] for x in plan))
            self.assertTrue(all(x["usage"]["completion_tokens"] == 31 for x in replies))
            self.assertTrue(all(x["content"] == fake("not determined")["content"] for x in replies))
            self.assertEqual(r.run(dest, "replay")[2], seal)
            next((dest / "calls").glob("*.json")).unlink()
            self.assertEqual(r.run(dest, "read")[2], seal)
            self.assertEqual(sum(counts.values()), 129)

    def test_strict_answer(self):
        for bad in [{}, dict(fake("nothing"), finish="length"), fake("nothing", "$x$"),
                    fake("not determined", certainty=True), fake("nothing", certainty=101),
                    fake("formula", "$x$ $y$"), fake("formula", "x"), fake("formula", "$$")]:
            self.assertTrue(s.parse(bad)[-1])
        self.assertEqual(s.parse(fake("formula", "$x$")), ("$x$", 70, "one two third fourth", False))
        self.assertEqual(s.parse(fake("nothing"))[0], "nothing")
        self.assertEqual(s.parse(fake("not determined"))[0], "not determined")

    def test_page_scope(self):
        text = "# The pages\n" + "".join(f"## Page {i}\n⟦{i}⟧\n" for i in range(1, 65))
        data = r.sections(text)
        job = r.request(("instructions", data), 4)
        self.assertIn("⟦4⟧", job["prompt"])
        self.assertNotIn("⟦5⟧", job["prompt"])
        self.assertEqual(job["images"], [])
        with self.assertRaises(ValueError):
            r.sections(text + "⟦63⟧")
        with self.assertRaises(ValueError):
            r.sections(text.replace("⟦2⟧", ""))

    def test_display_replay(self):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work)
            packets = {}
            for name in r.PAGES:
                folder = dest / name
                folder.mkdir()
                text = ((s.study.m.H91 / "pages.md").read_text() if name == "original"
                        else s.study.packet.packet()[0])
                (folder / "pages.md").write_text(text)
                (folder / "TASK.md").write_bytes((s.study.m.H91 / "TASK.md").read_bytes())
                packets[name] = r.display(folder, name)
            client = r.Ask(r.VerifyCache(r.PORT, r.ALIAS, reasoning_budget=r.BUDGET), None)
            order = [(name, i) for name in r.PAGES for i in range(1, 65)]
            r.random.Random(110641).shuffle(order)
            plan = [dict(arm=name, number=i, pin=r.digest(client.body(**r.request(packets[name], i))))
                    for name, i in order]
            self.assertEqual(Counter(Counter(x["pin"] for x in plan).values()), {1: 88, 2: 20})
            self.assertEqual(r.lock(dest / "plan.json", dict(model=r.ALIAS, records=plan), True), s.PLAN)
            hashes = []
            for j, job in enumerate(plan):
                pin = job["pin"]
                path = dest / "calls" / (f"{j:03d}-" + pin + ".json")
                # A deliberately useless reader says every original question is empty
                # and declines every revised one. No answer key enters the fake output.
                decision = "nothing" if job["arm"] == "original" else "not determined"
                r.save_new(path, dict(fake(decision), request=pin, position=j, model=r.ALIAS))
                hashes.append(r.digest(path.read_bytes()))
            sizes = {job["pin"]: [500, r.BUDGET + r.ANSWER] for job in plan}
            actual = r.lock(dest / "sizes.json", dict(plan=s.PLAN, sizes=sizes), True)
            r.save_new(dest / "sealed.json", dict(plan=s.PLAN, sizes=actual, replies=hashes))
            plan, replies, _ = r.run(dest, "replay")
            folders = {name: dest / name for name in r.PAGES}
            result = s.evaluate(plan, replies, folders)
            self.assertEqual(result["identical_requests"], {"n": 20, "same_normalized_answer": 0})
            self.assertEqual(result["original"]["all_formula"], {"false_empty": 28})
            self.assertEqual(result["original"]["old_empty"], {"correct": 8})
            self.assertEqual(result["revised"]["both_correct"], 0)
            self.assertEqual(result["revised"]["new_empty"], {"abstain": 8})
            self.assertEqual(result["revised"]["all_formula"], {"abstain": 28})
            self.assertEqual(s.evaluate(plan, replies, folders), result)
            with self.assertRaises(ValueError):
                s.evaluate(plan, [{}] * 128, folders)
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaises(ValueError):
                r.run(dest, "replay")
            with self.assertRaises(ValueError):
                s.audit(dest)
