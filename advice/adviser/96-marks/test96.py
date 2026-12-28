"""Synthetic checks and a replay using direct pairwise comparisons."""

import json
import os
import unittest
from collections import defaultdict
from pathlib import Path

import numpy as np

import score96 as s
import size96 as z

HERE = Path(__file__).resolve().parent


class TestMarks(unittest.TestCase):
    def test_references(self):
        def item(photo):
            return dict(word="im", written="im", logp=-1, photo=photo, components=[1])

        rows = {str(i): item(p) for i, p in enumerate("aabbcdefg")}
        rows["6"]["written"] = "im,"
        rows["7"]["logp"] = -1.01
        rows["8"]["components"] = [1, 2]
        rows[s.c.d.IST[0]] = item("extra")
        bank = s.training(rows)
        self.assertEqual(s.bank(bank, "x"), {"im": ["0", "2", "4", "5"]})
        self.assertFalse(s.bank(bank, "a"))

    def test_agreement_and_ties(self):
        a = np.array([[0.5, 0.6], [0.9, 0.3]])
        b = np.array([[0.6, 0.5], [0.6, 0.7]])
        picks, _ = s.blind(a, b)
        self.assertEqual(picks["largest"], (0, 0))
        self.assertEqual(picks["free"], (1, 0))
        self.assertEqual(picks["agreed"], (0, 0))
        self.assertEqual(s.blind(a, a)[0]["agreed"], (1, 0))
        self.assertEqual(s.best(np.ones((2, 3))), (0, 0))

    def test_proposed_word_selects_its_own_mark(self):
        mat = np.array([[1.0, 0.0], [0.8, 0.6], [0.0, 1.0]])
        scores = np.array([[1.0, 0.1, 0.0], [0.0, 0.9, 0.1]])
        result = s.challenge(scores, scores, mat, 0)
        self.assertEqual(result["foil"], dict(before=False, after=True, component=1))
        self.assertTrue(result["true"]["after"])
        self.assertFalse(s.challenge(scores, scores, mat, 0, 0)["foil"]["after"])

    def test_guard(self):
        boxes = [[1, 2, 4, 4, 16], [3, 4, 2, 2, 4], [5, 6, 1, 1, 1]]
        self.assertEqual(z.choose(boxes, [2, 2, 4], 2), (1, 0))
        self.assertEqual(z.choose(boxes, [2, 2, 4], 1), (1, 1))
        self.assertEqual(z.choose(boxes, [4, 4, 16], 1), (0, 0))

    def test_paired_counts(self):
        for name in ("results.json", "size.json"):
            data = json.loads((HERE / name).read_text())
            for section in ("all", "marked", "bare"):
                d = data[section]
                metrics = [
                    item
                    for item in d.values()
                    if isinstance(item, dict) and "gained" in item
                ]
                metrics += [
                    q for group in d["prompted"].values() for q in group.values()
                ]
                for q in metrics:
                    wins, losses = set(q["gained"]), set(q["lost"])
                    self.assertTrue(wins.isdisjoint(losses))
                    self.assertEqual(q["after"] - q["before"], len(wins) - len(losses))
                    self.assertEqual(
                        q["moved"], len(wins | losses) + q["moved_neutral"]
                    )

    @unittest.skipUnless(
        os.getenv("TILES96"), "set TILES96 to the external tile folder"
    )
    def test_direct_recount(self):
        folder = Path(os.environ["TILES96"])
        meta, feat = s.load(folder)
        rows, demo, _ = s.trials(meta, feat)
        self.assertEqual(len(rows), 176)
        self.assertEqual([r["key"] for r in demo], list(s.c.d.IST))
        self.assertFalse({r["page"] for r in rows} & s.c.EXCLUDE)
        # Rebuild eligible references, one earliest address per word and photograph.
        first = {}
        for k in sorted(meta, reverse=True):
            m = meta[k]
            if (
                k[:3] != "089"
                and len(m["components"]) == 1
                and m["written"] == m["word"]
                and m["logp"] >= -1
            ):
                first[m["word"], m["photo"]] = k
        fixed = z.apply(rows + demo, meta, feat)
        for r, u in zip(rows + demo, fixed, strict=True):
            k = r["key"]
            m = meta[k]
            refs = defaultdict(list)
            for (word, photo), ref in first.items():
                if photo != m["photo"]:
                    refs[word].append(ref)
            words = sorted(w for w, items in refs.items() if len(items) >= 4)
            keys = [sorted(refs[w])[:4] for w in words]
            refs4 = np.stack([[feat[t + "-0"] for t in group] for group in keys])
            q = np.stack([feat[f"{k}-{i}"] for i in range(r["n"])])
            # Average individual similarities rather than using averaged templates.
            sims = np.einsum("ij,wrj->iwr", q, refs4)
            all4 = sims.mean(axis=-1).round(12)
            halves = [
                sims[:, :, pair].mean(axis=-1).round(12) for pair in ([0, 2], [1, 3])
            ]

            def read(scores, idx=None, labels=words):
                i = int(scores.max(axis=1).argmax()) if idx is None else idx
                return i, labels[scores[i].argmax()]

            big, free = read(all4, 0), read(all4)
            left, right = map(read, halves)
            agree = left if left == right and left[0] else big
            self.assertEqual(
                r["guesses"],
                dict(largest=big, free=free, a=left, b=right, agreed=agree),
                k,
            )
            sizes = [meta[t]["components"][0][2:] for group in keys for t in group]
            # Equivalent product of multiplicative width, height and area discrepancies.
            ratio = np.asarray(m["components"])[:, 2:] / np.median(sizes, axis=0)
            cost = np.maximum(ratio, 1 / ratio).prod(axis=1)
            j = int(cost.argmin())
            self.assertEqual(u["guesses"]["fixed"], read(all4, j))
            self.assertEqual(
                u["guesses"]["guarded"], agree if cost[agree[0]] < cost[0] else big
            )
            truth = words.index(m["word"])
            for i, direction in enumerate(("ab", "ba")):
                h = refs4[:, i::2]
                dots = np.einsum("wrd,sd->wrs", h, h[truth]).mean(axis=(1, 2)).round(12)
                dots[truth] = -1
                for kind, idx in [("true", truth), ("foil", int(dots.argmax()))]:
                    for case, component in [
                        (r, int(halves[i][:, idx].argmax())),
                        (u, j),
                    ]:
                        judge = halves[1 - i]
                        self.assertEqual(
                            case[direction][kind],
                            dict(
                                component=component,
                                before=read(judge, 0)[1] == words[idx],
                                after=read(judge, component)[1] == words[idx],
                            ),
                            k,
                        )
                    if k == "006.08.06":
                        self.assertEqual(
                            words[idx], "zwei" if kind == "true" else "wie"
                        )
                        self.assertTrue(r[direction][kind]["after"])


if __name__ == "__main__":
    unittest.main()
