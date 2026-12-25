"""Small synthetic keys and exhaustive two-order choices. No model or manuscript data."""
from itertools import product
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from h15_eval import ARMS, ORDERS, PICKS, bind, evaluate, merge, physical, paired, describe, decision, unit_key, digest


class Audit(TestCase):
    def test_orders(self):
        for a, b in product((*PICKS, "length"), repeat=2):
            vote = merge(physical(a, "forward"), physical(b, "reverse"))
            self.assertEqual(vote, {("A", "B"): "A", ("B", "A"): "B",
                                    ("other", "other"): "other"}.get((a, b), "unresolved"))

    def test_key(self):
        qs = [dict(rows=[dict(images=[1]), dict(images=[2, 3])], examples=[[], [0]],
                   candidates=[r"\mathfrak{A}", "B"])]
        key = [dict(q=1, row="x01", page=2, line=4, truth="A", letter="FRA", other="B", refs_both=False),
               dict(q=1, row="x02", page=3, line=3, truth="B", letter="B", other="FRA", refs_both=False)]
        rows, seen = unit_key("toy", qs, key[::-1])
        self.assertEqual(seen, {(2, 4), (3, 3)})
        self.assertEqual([r["illustrated"] for r in rows], [False, True])
        self.assertTrue(all(r["truth"] != r["shifted"] and r["changed_count"] for r in rows))
        for change in (dict(page=25), dict(truth="B"), dict(other="C"), dict(refs_both=True),
                       dict(row="x02"), dict(line=-1), dict(page=3, line=3)):
            with self.assertRaises(ValueError):
                unit_key("toy", qs, [dict(key[0], **change), key[1]])

    def test_bind(self):
        answers = [dict(plan="p", question=1, row=1, arm=a, order=o, request="same",
                        pick="B" if a == "text" and o == "reverse" else "A") for a in ARMS for o in ORDERS]
        def fresh():
            return dict(p=[dict(choices={}, address=("p", 1, 1), shifted="B", truth="A", changed_count=True)])
        inputs = fresh()
        self.assertEqual(bind(inputs, answers)["inconsistent_groups"], 1)
        report = describe(inputs["p"])
        self.assertEqual(report["arms"]["text"]["correct"], 1)
        self.assertEqual(report["arms"]["shift"]["unresolved"], 1)
        self.assertIsNone(report["arms"]["shift"]["letter_accuracy"])
        self.assertEqual(report["paired"]["own_over_text"]["lost"], 1)
        for group in (answers[:-1], answers+answers[:1]):
            with self.assertRaises(ValueError):
                bind(fresh(), group)

    def test_transition(self):
        states = ("A", "B", "other", "unresolved")
        rows = [dict(choices=dict(new=x, old=y), truth="A") for x, y in product(states, repeat=2)]
        report = paired(rows, "new", "old")
        self.assertEqual((report["gained"], report["lost"], report["net"]), (3, 3, 0))
        self.assertEqual(report["transitions"]["wrong_to_unresolved"], 2)

    def test_rule(self):
        p = dict(arms={a: dict(wrong=1) for a in ARMS},
                 questions={i: dict(own_over_shift=dict(net=1)) for i in range(3)},
                 paired=dict(own_over_shift=dict(net=4), own_over_text=dict(net=4), examples_over_own=dict(net=2)))
        q = dict(arms=dict(examples=dict(wrong=0), own=dict(wrong=0)))
        self.assertEqual(decision(p, q), dict(advance=True, questions_improved=3, retain_examples=True))
        q["arms"]["examples"]["wrong"] += 1
        self.assertFalse(decision(p, q)["retain_examples"])
        p["paired"]["own_over_text"]["net"] -= 1
        self.assertFalse(decision(p, q)["advance"])

    def test_gate(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            for name in ("frozen.json", "answers.sha256"):
                (folder / name).write_text("absent")
            with patch("h15_eval.study") as replay:
                with self.assertRaisesRegex(ValueError, "Not sealed"):
                    evaluate(folder, folder, None)
                replay.assert_not_called()
            (folder / "answers.sha256").write_text(digest(b"absent"))
            with patch("h15_eval.study", return_value=[]):
                with self.assertRaisesRegex(ValueError, "Incomplete replay"):
                    evaluate(folder, folder, None)
