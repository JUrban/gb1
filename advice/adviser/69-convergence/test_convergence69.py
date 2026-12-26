"""Independent controls on the public joins and on the proposed H59 decision."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, product

import audit69 as audit
import h59


class Audit(unittest.TestCase):
    def test_tsv_support_is_not_truth(self):
        self.assertEqual(audit.decision("NO: cites a different assertion"), "no")
        self.assertEqual(audit.decision("not decided (outside the proof)"), "open")
        self.assertEqual(audit.decision("yes, but implicit"), "yes")
        with self.assertRaises(ValueError):
            audit.decision("nothing here")

    def test_absent_steps_and_partial_coverage(self):
        for bad in ["2-1", "0", "-2"]:
            with self.assertRaises((AssertionError, ValueError)):
                audit.span(bad)
        for bad in (0, 2):
            with self.assertRaises(IndexError):
                audit.get(["yes"], bad)
        self.assertFalse(audit.proof_flags(["partial"])["covered"])
        self.assertTrue(audit.proof_flags(["other"])["same"])
        self.assertFalse(audit.proof_flags(["other"])["any_step"])

    def test_page_fit(self):
        self.assertFalse(audit.Review("stands", "in part", ("yes",)).passes["clean"])
        self.assertFalse(audit.Review("stands", "yes", ("no",)).passes["clean"])

    def test_replay(self):
        actual = audit.analyze()
        self.assertEqual(
            json.loads(json.dumps(actual)),
            json.loads((audit.HERE / "counts.json").read_text()),
        )
        self.assertEqual(actual["round_two"]["t18_singleton"], ["no", "yes", "no"])
        for label, n in [("all", 12), ("originals", 4), ("modified", 8)]:
            for v in actual["by_proof"][label].values():
                self.assertEqual(sum(v.values()), n)

    def test_legacy_counts(self):
        x = audit.panel()
        for folder in (audit.O0, audit.S0, audit.O1, audit.S1, audit.S2):
            counts = json.loads((audit.DATA / folder / "refscore.json").read_text())[
                "counts"
            ]
            for planted in (True, False):
                key = "planted" if planted else "as handed in"
                subset = [r for p, r in x[folder].items() if p.endswith("x") == planted]
                legacy = sum(v in ("no", "open") for r in subset for v in r.votes)
                self.assertEqual(
                    legacy,
                    counts.get(
                        key + ": steps said not to follow from what they cite", 0
                    ),
                )
        self.assertEqual(sum(len(r.marked) for r in x[audit.S1].values()), 14)
        self.assertEqual(x[audit.S1]["t20x"].votes[24], "open")

    def test_k08_already_requested(self):
        proof = audit.DATA / "mend/t21"
        step = audit.get(audit.rows(proof / "referee_steps.tsv"), 15)
        [repair] = audit.rows(proof / "mend.tsv")
        self.assertEqual(step[0], repair[0])
        self.assertEqual(audit.decision(step[3]), "no")
        self.assertIn("K08 does not test transitivity of 2x", step[3])
        self.assertIn("K08 now also tests transitivity of 2x", repair[2])

        def transitive(y, triple):
            a, b, c = triple
            return not (y(a) == b and y(b) == c) or y(a) == c

        self.assertFalse(transitive(lambda x: x + 1, (0, 1, 2)))
        self.assertFalse(transitive(lambda x: 2 * x, (1, 2, 4)))

    def test_singleton_premise(self):
        # All binary relations on two A-things. s has just a as a member.
        # The constant z is unconstrained until the emptiness premise is added.
        terms = (0, 1)
        cases = Counter()
        for a, s, z in product(terms, repeat=3):
            for bits in product((0, 1), repeat=4):

                def member(x, y, bits=bits):
                    return bool(bits[x * 2 + y])

                if not all(member(x, s) == (x == a) for x in terms):
                    continue
                empty = not any(member(x, z) for x in terms)
                cases[empty, s == z] += 1
        self.assertGreater(cases[False, True], 0)
        self.assertGreater(cases[True, False], 0)
        self.assertEqual(cases[True, True], 0)


class ProposedRule(unittest.TestCase):
    def test_inputs(self):
        for bad in [(10,), (-1, 11, 0, 0, 0, 0), (0, 0, 0, 0, 0, 9)]:
            with self.assertRaises(ValueError):
                h59.conditional(bad)
        self.assertTrue(h59.margins((4, 0, 0, 4, 0, 2))["passes"])
        self.assertFalse(h59.margins((5, 0, 0, 3, 0, 2))["passes"])
        self.assertFalse(h59.margins((0, 0, 0, 7, 0, 3))["passes"])

    def test_conditional(self):
        self.assertEqual(h59.conditional((4, 0, 0, 4, 0, 2))["one_sided_tail"], "1/81")
        self.assertEqual(h59.conditional((10, 0, 0, 0, 0, 0))["one_sided_tail"], "1")

    def test_independent_rule_scan(self):
        # A second calculation. Add triples one proof at a time and condition
        # on its number of flags. Keep the two post-repair reports distinct.
        best = Fraction(0)
        gains = set()
        for profile in combinations_with_replacement(range(4), 10):
            states = Counter({(0, 0, 0): 1})
            for total in profile:
                more = Counter()
                for x, y, z in product((0, 1), repeat=3):
                    if x + y + z != total:
                        continue
                    for (split, both, clear), ways in states.items():
                        more[
                            split + (x == 0) + (y != z),
                            both + (y == z == 1),
                            clear + (y == z == 0),
                        ] += ways
                states = more
            good = 0
            for (splits, both, clear), ways in states.items():
                if splits <= 4 and both <= 2 and clear >= 5:
                    good += ways
                    after = 10 - clear + both
                    gains.add(2 * sum(profile) - 3 * after)
            best = max(best, Fraction(good, sum(states.values())))
        summary = h59.scan()
        self.assertEqual(str(best), summary["maximum_conditional_gate_probability"])
        self.assertEqual(best, Fraction(43, 2187))
        self.assertEqual([min(gains), max(gains)], summary["gain_range_in_twentieths"])
        self.assertEqual(min(gains), 8)


if __name__ == "__main__":
    unittest.main()
