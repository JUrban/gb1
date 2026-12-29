"""Regression checks against real photographs, plus independent finite-set tests."""

import unittest
from itertools import product
from random import Random

import check132 as check
import ink132 as ink
import logic132 as logic


def possible(proof):
    """Independent bit-set calculation. A minus or inclusion bans cells.
    Every required intersection needs an unbanned witness.
    """
    letters = sorted({c for s in proof for c in s.upper() if c.isalpha()})
    space = (1 << (1 << len(letters))) - 1
    terms = {
        letter: sum(1 << t for t in range(1 << len(letters)) if t & (1 << i))
        for i, letter in enumerate(letters)
    }
    terms.update({x.lower(): space ^ v for x, v in list(terms.items())})
    forbid = 0
    require = [space]
    for s in proof:
        if s[1] == ">":
            forbid |= terms[s[0]] & ~terms[s[2]]
        else:
            cells = space
            for x in s[1:]:
                cells &= terms[x]
            if s[0] == "-":
                forbid |= cells
            else:
                require.append(cells)
    return all(c & ~forbid for c in require)


class ProofTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c, cls.s, cls.key = logic.read()

    def test_exact_entailments(self):
        for child, parents in self.key.items():
            options = [logic.alternatives(self.s[k]) for k in sorted(parents)]
            for premises in product(*options):
                for extra in {(), check.IMPORT.get(child, ())}:
                    p = premises + extra
                    for v in logic.alternatives(self.s[child]):
                        if v[1] == ">":
                            opposite = "+" + v[0] + v[2].swapcase()
                        else:
                            opposite = ("-" if v[0] == "+" else "+") + v[1:]
                        self.assertEqual(
                            logic.valid(p, v),
                            possible(p) and not possible((*p, opposite)),
                            (p, v),
                        )

    def test_existence(self):
        self.assertFalse(logic.valid(("A>B",), "+AB"))
        self.assertTrue(logic.valid(("A>B", "+A"), "+AB"))
        self.assertTrue(logic.valid(("P>M", "M>S", "+P"), "+SP"))
        self.assertFalse(logic.valid(("+A", "-A"), "A>B"))
        self.assertFalse(logic.valid(("P>M", "M>S", "+M"), "+SP"))

    def test_no_target_leak(self):
        for k, s in self.s.items():
            swapped = self.s | {k: check.flipped(s)}
            self.assertEqual(
                check.choices(self.s, self.key, k), check.choices(swapped, self.key, k)
            )

    def test_read_ahead(self):
        self.assertEqual((len(self.s), len(self.key)), (61, 22))
        counts = check.compare(self.key, self.s, self.key)
        self.assertEqual(counts["earlier"]["right"], 19)
        self.assertEqual(
            counts["both_directions"],
            {"right": 54, "wrong": 0, "both": 2, "neither": 5},
        )
        self.assertEqual(counts["with_import"]["right"], 59)
        no_ink = check.compare(logic.links(self.c), self.s, self.key)
        self.assertEqual(no_ink["spurious_steps"], 20)
        self.assertEqual(no_ink["both_directions"]["right"], 17)

    def test_real_ink(self):
        images = ink.images(self.c)
        hits = {k: ink.evidence(images[p], x, y) for k, (p, x, y) in self.c.items()}
        bars = ink.detected(hits)
        self.assertEqual(bars - set(self.key), {"50.20a", "51.12b"})
        self.assertEqual(logic.links(self.c, bars), self.key)
        # No dependence on insertion order or the lexical content of the IDs.
        names = list(self.c)
        Random(132).shuffle(names)
        key = dict(zip(self.c, names))
        shuffled = {key[k]: v for k, v in reversed(list(self.c.items()))}
        self.assertEqual(
            logic.links(shuffled, {key[k] for k in bars}),
            {key[k]: {key[p] for p in ps} for k, ps in self.key.items()},
        )

    def test_page51(self):
        counts = check.page51(self.c, self.s, set(self.key))
        for suffix in ("a", "b"):
            last = "51.04" + suffix
            first = "51.02" + suffix
            self.assertEqual(counts["premises_present"][last], "+SP")
            self.assertEqual(counts["premises_removed"][last], "both")
            noisy = self.s | {last: "+Sp"}
            self.assertEqual(check.repairs(noisy, self.key), [first, last])
            self.assertEqual(
                check.choices(noisy, self.key, first), {check.flipped(self.s[first])}
            )
            self.assertEqual(
                check.choices(noisy, self.key, last, first), {"+Sp", "+SP"}
            )

    def test_unlocated_errors(self):
        self.assertIsNone(check.repairs(self.s, self.key))
        self.assertEqual(
            check.blind_stress(self.s, self.key, 1),
            {"unique_improves": 33, "ambiguous": 26, "undetected": 2},
        )
        self.assertEqual(
            check.blind_stress(self.s, self.key, 2),
            {"unique_improves": 2, "no_single_repair": 43, "undetected": 13},
        )

    def test_neighbor(self):
        self.assertEqual(
            check.pair_stress(self.s, self.key),
            {
                "right": 2,
                "wrong": 27,
                "neither": 87,
                "joint_unique": 88,
                "joint_ambiguous": 28,
                "distinct_targets_with_wrong_decision": 27,
            },
        )


if __name__ == "__main__":
    unittest.main()
