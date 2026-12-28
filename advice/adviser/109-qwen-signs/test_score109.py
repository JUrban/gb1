from itertools import product
import json
import os
from pathlib import Path
import tempfile
import unittest

from read109 import ALIAS, decode, save_new
import score109 as s


def reply(a, b, seen="seen"):
    choice = {True: "present", False: "absent", None: "unclear"}
    fields = dict(image=seen, before="-", after="-", left=choice[a], right=choice[b])
    return dict(finish="stop", content=json.dumps(fields))


def simulate(small, big):
    plan = [dict(case=i, scale=k) for i in range(101) for k in (1, 4)]
    fake = [reply(*values[i]) for i in range(101) for values in (small, big)]
    return s.evaluate(plan, fake)


class Scoring(unittest.TestCase):
    def setUp(self):
        _, self.gold, _ = s.key()

    def test_exact(self):
        data = simulate(self.gold, self.gold)
        self.assertTrue(data["manuscript_bar"] and data["printed_check"])
        for arm in ("enlarged", "native", "agree"):
            out = data[arm]
            self.assertEqual(out["manuscript"]["exact"], 85)
            self.assertEqual(out["printed"]["exact"], 16)
            self.assertEqual(out["pairs"]["single_change"]["exclusive"]["wins"], 55)
            self.assertEqual(out["pairs"]["equal"]["false_difference"], 0)
            self.assertEqual(out["closing_negatives"]["y"]["correct"], 6)
            self.assertEqual(out["closing_negatives"]["other"]["correct"], 11)

    def test_present_and_pass_controls(self):
        data = simulate([(True, True)] * 101, [s.PASS] * 101)
        self.assertFalse(data["manuscript_bar"] or data["printed_check"])
        self.assertEqual(data["native"]["manuscript"]["exact"], 39)
        self.assertEqual(data["native"]["manuscript"]["total"]["correct"], 124)
        self.assertEqual(data["native"]["printed"]["exact"], 4)
        self.assertEqual(data["scale_change"]["manuscript"]["lost"], 39)
        self.assertEqual(data["agree"]["manuscript"]["total"]["unanswered"], 170)
        for arm in ("enlarged", "native", "agree"):
            self.assertEqual(data[arm]["pairs"]["single_change"]["neither"], 55)

    def test_reversed_and_disputed(self):
        reverse = [(not a, not b) for a, b in self.gold]
        data = simulate(reverse, self.gold)
        self.assertEqual(data["native"]["pairs"]["single_change"]["exclusive"]["wrong"], 55)
        self.assertEqual(data["scale_change"]["manuscript"]["gained"], 85)
        self.assertEqual(data["agree"]["manuscript"]["total"]["unanswered"], 170)
        self.assertEqual(s.consensus((True, False), (None, False)), (None, False))
        for a, b in product((False, True, None), repeat=2):
            self.assertEqual(s.vote(a, b), int(a is True and b is False) -
                             int(a is False and b is True))

    def test_false_differences_count_once(self):
        records, truth, _ = s.key()
        idx = next(i for i, a in enumerate(records)
                   if any(a[:3] == b[:3] and truth[i] == truth[j]
                          for j, b in enumerate(records) if i != j))
        original = truth[idx]
        truth[idx] = (not original[0], original[1])
        one = s.comparisons(records, truth[:85])["equal"]["false_difference"]
        truth[idx] = (not original[0], not original[1])
        both = s.comparisons(records, truth[:85])["equal"]["false_difference"]
        self.assertGreater(one, 0)
        self.assertEqual(one, both)

    def test_damaged_and_unavailable(self):
        r = reply(True, False)
        for bad in [dict(r, finish="length"), dict(r, content="{"),
                    dict(r, content='{"left":0,"left":1}'), {}, reply(None, True, "?")]:
            self.assertEqual(s.parse(bad), ("invalid", s.PASS))
        self.assertEqual(s.parse(reply(True, True, "unavailable")), ("unavailable", s.PASS))
        self.assertEqual(s.parse(reply(None, True)), ("seen", (None, True)))
        with self.assertRaises(ValueError):
            s.evaluate([dict(case=0, scale=1)] * 202, [r] * 202)

    @unittest.skipUnless(os.getenv("SIGNS109_HOST"), "use prepared inputs for synthetic replay")
    def test_host_replay_and_tamper(self):
        source = Path(os.environ["SIGNS109_HOST"])
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work)
            for name in s.PINS:
                (dest / name).write_bytes((source / name).read_bytes())
            plan = decode((dest / "plan.json").read_bytes())["records"]
            lengths = decode((dest / "sizes.json").read_bytes())["sizes"]
            hashes = []
            for j, item in enumerate(plan):
                pin = item["pin"]
                path = dest / "calls" / (f"{j:03d}-" + pin + ".json")
                save_new(path, dict(reply(True, True), model=ALIAS, request=pin, position=j,
                                    usage=dict(prompt_tokens=lengths[pin][0])))
                hashes.append(s.digest(path.read_bytes()))
            save_new(dest / "sealed.json", dict(plan=s.PINS["plan.json"], sizes=s.PINS["sizes.json"],
                                                 replies=hashes))
            out = s.audit(dest)
            self.assertEqual(out["results"]["native"]["manuscript"]["exact"], 39)
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaises(ValueError):
                s.audit(dest)
