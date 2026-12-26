"""Public archive replay, alignment counterexamples and a tiny CPU model on invented strips."""

import hashlib
import itertools
import json
import math
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import torch

import audit68 as audit
import optical68 as op
from panel68 import HERE, ROOT, Row, contests, load, sites, tokens, vote


class Alignment(unittest.TestCase):
    def test_singles(self):
        self.assertEqual(list(sites(tokens("der der"), tokens("der"), True)), [])
        self.assertEqual(list(sites(tokens("an stelle"), tokens("anstelle"), True)), [])
        (s,) = sites(tokens("es ist so"), tokens("es sei so"))
        self.assertTrue(s.anchored)
        for w, result in [
            ("ist", "a"),
            ("sei", "b"),
            ("war", "other"),
            ("¤", "nonword"),
            ("", "unplaced"),
        ]:
            self.assertEqual(vote(s, tokens(f"es {w} so")), result)
        # Both strings can align to a voter yet point to two distinct words.
        self.assertEqual(vote(s, tokens("es ist sei so")), "unplaced")

    def test_confirmed(self):
        text = tokens("es gibt es")
        r = Row(0, 3, 1, text, text, text, None)

        def checked(x):
            return audit.confirmed(
                r,
                {
                    "final": "es gibt es",
                    "checks": [{"word": x, "verdict": "confirmed"}],
                },
            )

        self.assertEqual(checked("es"), set())
        self.assertEqual(checked("gibt es"), {1, 2})

    def test_omissions(self):
        x, y = sites(tokens("wir lesen die sache"), tokens("sie lesen die seiten"))
        both = [x, y]
        self.assertEqual(
            op.sequences(x, both), (("wir lesen die", "sie lesen die"),) * 2
        )
        self.assertEqual(
            op.sequences(y, both), (("lesen die sache", "lesen die seiten"),) * 2
        )
        (s,) = sites(tokens("an stelle des herrn"), tokens("anstelle des herren"))
        self.assertEqual(
            op.sequences(s, [s]),
            (
                ("an stelle des herrn", "an stelle des herren"),
                ("anstelle des herrn", "anstelle des herren"),
            ),
        )

    def test_page_87_context(self):
        rows, refs = load()
        p87 = [r for r in rows if r.page == 87]
        self.assertNotIn(25, [r.line for r in p87])
        with tarfile.open(ROOT / "reports/correct_a1_lmb_text_v1.tar.gz") as arc:
            for model in ("opus", "sonnet"):
                with arc.extractfile(f"a1_lmb/text_v1_{model}/f1/p087.json") as f:
                    text = json.load(f)["rows"]["25"]["strict"]
                    self.assertEqual(tokens(text), ("stets", "wahr"))
        answers = audit.answers(p87)
        self.assertNotIn((1, 87, 23), answers)
        self.assertEqual(tokens(answers[1, 87, 25]["final"]), ("es", "würde"))
        (r,) = [r for r in p87 if r.line == 27]
        self.assertEqual(r.final[:2], ("also", "folgt"))
        self.assertTrue(all(x == r.final for x in (r.first, r.text, r.sonnet)))
        self.assertIn(1, audit.confirmed(r, answers[r.address]))
        self.assertEqual(refs[r.address][:2], ("also", "folgen"))
        other = [word for k, line in refs.items() if k[1] != 87 for word in line]
        self.assertEqual((other.count("folgt"), other.count("folgen")), (3, 0))

    def test_archive(self):
        self.assertEqual(audit.analyze(), json.loads((HERE / "audit.json").read_text()))
        rows, refs = load()
        self.assertEqual(len(contests(rows)), 59)
        errors = [(r, s) for r in rows for s in sites(r.final, refs[r.address])]
        self.assertEqual(len(errors), 193)
        self.assertEqual(len({r.address for r, _ in contests(rows) + errors}), 167)


class Replay(unittest.TestCase):
    def test_rotation(self):
        keys = [(1, 2, 3), (0, 4, 1), (1, 2, 4), (0, 4, 2), (0, 4, 1)]
        shift = op.rotate(keys)
        self.assertEqual(set(shift.values()), set(keys))
        self.assertTrue(all(k != v and k[0] == v[0] for k, v in shift.items()))
        with self.assertRaises(ValueError):
            op.rotate(keys[:2])

    def test_ctc_enumeration(self):
        (label,) = op.encode("a")
        logits = torch.full((3, 60), -60.0, dtype=torch.float64)
        logits[:, 0] = 0
        logits[:, label] = torch.tensor([2.0, -1.0, 3.0])
        lp = logits.log_softmax(-1)
        mass = [0.0] * 4
        for path in itertools.product([0, label], repeat=3):
            decoded = [k for k, _ in itertools.groupby(path) if k]
            mass[len(decoded)] += math.exp(
                sum(float(lp[t, k]) for t, k in enumerate(path))
            )
        expected = math.log(mass[1] / mass[2])
        self.assertAlmostEqual(op.ctc(lp, ("a", "aa")), expected, places=10)
        self.assertAlmostEqual(op.ctc(lp, ("aa", "a")), -expected, places=10)
        self.assertIsNone(op.ctc(lp[:2], ("a", "aa")))
        self.assertIsNone(op.ctc(lp, ("a", "A")))

    def test_synthetic_disputes(self):
        a, b = tokens("ab"), tokens("cd")
        rows = [Row(0, 3, i, a, a, a, b) for i in [1, 2]]

        def frames(x):
            scores = torch.zeros(4, 60)
            for i, s in enumerate(op.encode(x)):
                scores[2 * i, s] = 8.0
                scores[2 * i + 1, 0] = 8.0
            return scores.log_softmax(-1)

        lp = {r.address: frames(w) for r, w in zip(rows, ("ab", "cd"), strict=True)}
        refs = {r.address: a for r in rows}
        panel = contests(rows)
        d = op.summarize(panel, lp, refs)
        self.assertEqual(d["actual_stable"]["all"]["echo_same_as_key"], 1)
        self.assertEqual(d["difference_stable"]["all"]["ink_wins"], 1)
        self.assertEqual(d["rotated_a"]["all"]["oppose"], 1)
        self.assertEqual(
            op.summarize(panel, lp)["actual_stable"]["all"]["inherited_b"], 1
        )

    def test_tiny_checkpoint(self):
        import cv2
        import numpy as np
        from autoalign import build_model

        with tempfile.TemporaryDirectory() as td, torch.random.fork_rng(devices=[]):
            torch.manual_seed(68)
            root = Path(td)
            args = {"width": 16, "rnn": 16, "layers": 1, "drop": 0.0, "hstride": 2}
            path = root / "a1_f0" / "last.pt"
            path.parent.mkdir()
            torch.save(
                {
                    "args": args,
                    "model": build_model(60, args).state_dict(),
                    "heldout": [3, 25],
                },
                path,
            )
            (root / "p003").mkdir()
            self.assertTrue(
                cv2.imwrite(
                    str(root / "p003" / "l07.png"), np.eye(96, dtype=np.uint8) * 255
                )
            )
            with self.assertRaisesRegex(ValueError, "checkpoint"):
                op.infer({(0, 3, 7)}, root, root)
            with patch.object(
                op, "PINS", [hashlib.sha256(path.read_bytes()).hexdigest()]
            ):
                for p in [4, 25]:
                    with self.assertRaisesRegex(ValueError, "withheld"):
                        op.infer({(0, p, 7)}, root, root)
                lp, meta = op.infer({(0, 3, 7)}, root, root)
                self.assertEqual(meta["n"], 1)
                self.assertEqual(lp[(0, 3, 7)].shape[1], 60)
                self.assertIsNotNone(op.ctc(lp[(0, 3, 7)], ("ab", "cd")))


if __name__ == "__main__":
    unittest.main()
