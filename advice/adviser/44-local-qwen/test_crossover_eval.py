import unittest

from crossover import plan
from crossover_eval import compare,qualifies
from test_serial_read import sample


def example():
    settings, _ = plan(sample())
    results = []
    for r in settings["rounds"]:
        rows, intervals = [], []
        for i,q in enumerate(r["items"]):
            p,n,rev = q["address"]
            c = dict(sha256=q["bodies"][0],timings=dict(cache_n=0),seconds=.01,
                     usage=dict(prompt_tokens=5,completion_tokens=3))
            pick = "rival"
            if r["run"] == 2 and r["arm"] == "D" and i < 2:
                pick = ("draft","unsure")[i]
            rows.append(dict(condition="image",page=p,row=n,reverse=rev,index=3,
                             digest="img",call=c,ceiling=64,answer=pick))
            t = (i if r["arm"] == "S" else i//2)*10
            intervals.append([[t,t+10,q["bodies"][0]]])
        results.append(dict(ns=t+10,rows=rows,intervals=intervals))
    return settings,results


class Measure(unittest.TestCase):
    def test_exact_thresholds(self):
        self.assertTrue(qualifies(6,16,6,25,10))
        for args in [(7,16,6,25,10),(6,15,6,25,10),(6,16,5,25,10),(6,16,6,26,10)]:
            self.assertFalse(qualifies(*args))

    def test_known_changes(self):
        stats = compare(*example())
        self.assertTrue(stats["qualified"])
        self.assertEqual(stats["joint_changes"],dict(neither=112,only_S=0,only_D=16,both=0))
        self.assertEqual(stats["single_wins"],8)
        self.assertEqual(stats["D"]["direct"],8)
        self.assertEqual(stats["D"]["unsure"],8)
        self.assertEqual(stats["single_time_ratio"],2)
        self.assertEqual(stats["S"]["calls"][1]["prompt"],640)

    def test_missing_overlap(self):
        plan,rs = example()
        rs[1]["intervals"] = rs[0]["intervals"]
        rs[1]["ns"] = rs[0]["ns"]
        out = compare(plan,rs)
        self.assertIn("withheld",out)
        self.assertNotIn("joint_changes",out)
        self.assertEqual(out["dual_rounds_with_overlap"],15)

    def test_retried_question(self):
        plan,rs = example()
        row = rs[0]["rows"][0]
        retry = plan["rounds"][0]["items"][0]["bodies"][1]
        row["call"]["sha256"] = retry
        row["ceiling"] = 256
        rs[0]["intervals"][0][0][1] = 4
        rs[0]["intervals"][0].append([4,10,retry])
        stats = compare(plan,rs)
        self.assertEqual(stats["retries"],1)
        self.assertNotIn("S",stats)

    def test_wrong_image(self):
        plan,rs = example()
        rs[-1]["rows"][0]["digest"] = "different"
        with self.assertRaisesRegex(ValueError,"Mismatched"):
            compare(plan,rs)
