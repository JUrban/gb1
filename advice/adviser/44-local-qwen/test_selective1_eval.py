"""Synthetic full costs, direction of page effects and decision rule."""
from collections import Counter
import unittest

from selective1_eval import summarize, endpoints, CONTROLS, fallback_counts, difference


class Evaluate(unittest.TestCase):
    def test_decision(self):
        methods = {m: {"errors": 22} for m in CONTROLS}
        result = dict(qualified=True, methods=dict(methods, order_changes={"errors": 20}))
        self.assertTrue(endpoints(result, 30))
        self.assertFalse(endpoints(result, 29))
        self.assertFalse(endpoints(dict(result, qualified=False), 30))
        result["methods"]["length"]["errors"] = 21
        self.assertFalse(endpoints(result, 30))

    def test_fallback_effect(self):
        plan = dict(keep=1, ranks=dict(order_changes=[1, 0]),
                    groups=[dict(page=1, order_changes=2), dict(page=2, order_changes=4)])
        self.assertEqual(fallback_counts(plan, {2}), dict(groups_with_failure=1, selected_with_failure=1,
                                                         changes_under_fallback=4, changes_both_read=2))
        d = difference({(1,1): 3}, {(1,1): 2}, {1: 5, 2: 0})
        self.assertEqual((d["unscored_pages"], d["tied_pages"], d["ci95"]), (1, 0, [20, 20]))
        self.assertGreater(d["empty_resamples"], 0)

    def test_mix(self):
        pages, sources, choices, groups = {}, {}, {}, []
        u = dict(prompt_tokens=5, completion_tokens=8)
        for i in range(4):
            p = 10+i
            g = dict(page=p, index=0, targets=[1], tag=str(i))
            groups.append(g)
            attempts = [dict(usage=u)]
            if i == 0:
                attempts.insert(0, dict(usage=u, reason="length"))
            call = dict(attempts=attempts, targets=[1], tag=str(i), status="read")
            pages[p] = dict(page=p, source="ok", calls=[call], rows={"01": {"strict": "b" if i < 2 else "c"}})
            sources[p] = [dict(line=1, lm_text="a", text="b", approx=i == 1), dict(line=2, lm_text="x", text="x")]
            choices[p, 1] = dict(first="a", forward="a" if i < 2 else "b")
        packet_hashes = {p:"ok" for p in pages}
        plan = dict(keep=2, groups=groups,
                    ranks={m: [0,1,2,3] for m in ("order_changes", *CONTROLS)})
        usage = {a: Counter(requests=4, prompt=30, output=8) for a in ("forward","reverse")}
        d = summarize(plan, choices, usage, pages, sources, packet_hashes)
        trial = d["routing"]["methods"]["order_changes"]
        self.assertEqual((d["scored"], d["tokens"], d["first"]), (7,7,3))
        self.assertEqual((trial["errors"], trial["generated"], trial["prompt"], trial["gpu_retries"]), (0,40,75,1))
        self.assertEqual(d["paired"]["forward"]["saved"], 1)
        self.assertEqual(d["paired"]["full"]["saved"], 2)
        self.assertEqual(d["paired"]["first"]["better_pages"], 3)
        self.assertFalse(d["qualified"])
        with self.assertRaises(ValueError):
            summarize(plan, choices, usage, pages, {**sources, 10: sources[10]*2}, packet_hashes)
        with self.assertRaisesRegex(ValueError, "wrong page"):
            summarize(plan, choices, usage, pages, sources, {**packet_hashes, 10:"stale"})
        groups[0]["targets"] = [3]
        with self.assertRaises(ValueError):
            summarize(plan, choices, usage, pages, sources, packet_hashes)
