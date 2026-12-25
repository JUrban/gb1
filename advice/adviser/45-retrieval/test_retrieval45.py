import unittest
from itertools import permutations
from pathlib import Path

import numpy as np
from PIL import Image

import control45 as ctrl
import probe45 as trial
import restore45 as photo


def named(p, n=1):
    return f"Hs973-212_p{p:03d}_l01_w{n:02d}.png"


class Gallery(unittest.TestCase):
    def test_inverse(self):
        for angle in (-0.14, 0, 0.08):
            geom = {
                "M": [[0.5, angle, 1.2], [-angle, 0.5, 2]],
                "top": -3,
                "c0": 12,
                "x0": 8,
                "y0": 100,
            }
            for ends in ((0, 62), (13, 45), (5, 91)):
                box = photo.page_bbox(geom, *ends)
                self.assertEqual(photo.recover(geom, box, 91), ends)
                with self.assertRaises(ValueError):
                    photo.recover(geom, box[:3] + (box[3] + 2,), 91)

    def test_nonunique(self):
        geom = {"M": [[2, 0, 0], [0, 2, 0]], "top": 0, "c0": 0, "x0": 0, "y0": 0}
        with self.assertRaises(ValueError):
            photo.recover(geom, photo.page_bbox(geom, 4, 10), 20)

    def test_reserved_rejected(self):
        for p in photo.EXPECTED:
            with self.assertRaises(ValueError):
                trial.gm.page(named(p))
            with self.assertRaises(ValueError):
                photo.process(({"page": p}, None, [], Path(".")))

    def test_pool(self):
        pool = [named(i) for i in [1, 2, 3, 4, 5, 6, 7]] + [named(3, 2)]
        widths = dict(zip(pool, [21, 20, 25, 16, 26, 15, 20, 20], strict=True))
        self.assertEqual(
            trial.alternatives(pool[0], pool[1], pool, widths.get),
            [pool[2], pool[3], pool[6], pool[7]],
        )
        self.assertEqual(trial.pick([pool[2], pool[7], pool[3]]), (pool[2], pool[3]))
        self.assertIsNone(trial.pick([pool[2], pool[7]]))

    def test_ink(self):
        im = Image.new("L", (44, 96))
        im.paste(255, (6, 21, 9, 62))
        vec = trial.fixed(im)
        self.assertAlmostEqual(float(vec @ vec), 1)


class Decision(unittest.TestCase):
    def test_tie_and_cut(self):
        self.assertEqual(trial.outcome(0.8, 0.8, 0.7, 0.65), ("abstain", "wrong"))
        self.assertEqual(trial.outcome(0.8, 0.7, 0.7, 0.8), ("abstain", "abstain"))
        self.assertEqual(trial.outcome(0.9, 0.8, 0.8, 0.65), ("right", "abstain"))

    def test_limit_by_enumeration(self):
        rng = np.random.default_rng(45)
        for n in [6, 10, 24, 144]:
            rows = (rng.integers(0, 30, (n, 3)) / 30.0).tolist()
            costs = [
                trial.tally(rows, c)
                for c in [-2] + sorted({s for row in rows for s in row})
            ]
            feasible = [
                r["present_right"]
                for r in costs
                if max(r["present_wrong"], r["absent_wrong"]) <= 7
            ]
            self.assertEqual(trial.best_possible(rows)["present_right"], max(feasible))
            cut = ctrl.calibrate(rows)
            valid = [
                r["present_right"] for r in costs if r["absent_wrong"] <= n * 7 // 144
            ]
            self.assertEqual(trial.tally(rows, cut)["present_right"], max(valid))

    def test_shuffled_law(self):
        pool = [(1, 0.9), (1, 0.5), (2, 0.8), (3, 0.2), (3, 0.9)]
        direct = []
        for order in permutations(pool):
            p, a = order[0]
            b = next(s for page, s in order if page != p)
            direct.append(trial.outcome(0, a, b, 0.85)[1] == "wrong")
        self.assertAlmostEqual(ctrl.shuffled_probability(pool, 0.85), np.mean(direct))
        with self.assertRaises(ValueError):
            ctrl.shuffled_probability(pool[:2], 0.85)

    def test_leave_page_out(self):
        sim = np.array([[0.89, 0.83, 0.77, 0.93], [0.86, 0.33, 0.87, 0.27]])
        np.testing.assert_allclose(
            ctrl.local_means(sim, [1, 2], [1, 1, 2, 3], 2), [0.85, 0.595]
        )
        with self.assertRaises(ValueError):
            ctrl.local_means(sim, [1, 2], [1, 1, 2, 3], 3)

    def test_kit44_agrees(self):
        from abstain_score import classify

        triples = [(("A", "x"), ("B", "y"), ("C", "z"))]

        def score(q, a, clip):
            sims = [[0.8, 0.5, 0.75], [0.4, 0.9, 0.92], [0.7, 0.4, 0.6]]
            return 0, 0, sims["xyz".index(q)]["ABC".index(a)] - 0.18 * int(clip)

        for clip in [False, True]:
            ours = trial.tally(trial.triple_rows(triples, score, clip), 0.62)
            for present in [True, False]:
                cases = [
                    case
                    for case in trial.abstain.design(triples)
                    if case["clipped"] == clip and case["present"] == present
                ]
                replies = []
                for case in cases:
                    a, b = (
                        score(case["query"], case[k], clip)[2]
                        for k in ("left", "right")
                    )
                    decision = (
                        "neither"
                        if max(a, b) <= 0.62 or a == b
                        else ("left" if a > b else "right")
                    )
                    replies.append({"choice": decision})
                result = classify(cases, replies)
                prefix = "present_" if present else "absent_"
                self.assertEqual(result["inconsistent"], 0)
                self.assertEqual(result["right_accept"], ours.get(prefix + "right", 0))
                self.assertEqual(result["wrong_accept"], ours[prefix + "wrong"])
                self.assertEqual(result["neither_twice"], ours[prefix + "abstain"])


class Challenge(unittest.TestCase):
    def test_dedup_and_contrasts(self):
        from challenge45 import report

        key = {"cases": [], "order": []}
        replies = []
        for present in (False, True):
            for arm in ("shuffle", "pixels"):
                for swap in (False, True):
                    u, v = ("p" if present else arm), "w"
                    l, r = (v, u) if swap else (u, v)
                    digest = l + r
                    key["cases"].append(
                        {
                            "query": "q",
                            "correct": "p",
                            "left": l,
                            "right": r,
                            "present": present,
                            "arm": arm,
                            "digest": digest,
                        }
                    )
                    if digest not in key["order"]:
                        key["order"].append(digest)
                        choice = (
                            "neither"
                            if arm == "shuffle" and not present
                            else ("right" if swap else "left")
                        )
                        replies.append(
                            {
                                "digest": digest,
                                "choice": choice,
                                "call": {"sha256": digest},
                            }
                        )
        result = report(key, replies)
        self.assertEqual(result["distinct_requests"], 6)
        self.assertEqual(
            result["absent_wrong_changes"], {"added": 1, "removed": 0, "both": 0}
        )
        for arm in ["shuffle", "pixels"]:
            self.assertEqual(result[arm]["present"]["right_accept"], 1)
        with self.assertRaises(ValueError):
            report(key, replies[::-1])
        with self.assertRaises(ValueError):
            report(key, replies[1:])
        replies[-1]["call"] = replies[0]["call"]
        with self.assertRaises(ValueError):
            report(key, replies)
