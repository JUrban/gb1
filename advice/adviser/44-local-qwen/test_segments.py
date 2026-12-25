"""Small synthetic lattices only. Exact cross-checks against every allowed complete path."""
from itertools import chain, product
from random import Random
from unittest import TestCase

import editdistance

from segments import branches, parts, minimum, missing, score


class Stretches(TestCase):
    def test_combine(self):
        options = ["one und two", "three und four"]
        result = score(options, options, 0, "one und four".split())
        self.assertEqual((result["displayed"], result["combined"], result["guarded"]), (1, 0, 0))

    def test_formula(self):
        first, second = "x¤ und ¤", "y und ¤¤"
        q = score([first, second], [first, second], 0, ["y", "und", "¤"])
        self.assertEqual((q["combined"], q["guarded"]), (0, 1))
        self.assertEqual(minimum(branches([["¤"], []], True), []), 1)
        self.assertEqual(minimum(branches([["¤"], []]), []), 0)

    def test_dividers(self):
        lines = [s.split() for s in ("ab x a! cd ab ef gh ÜZ", "ab x a! ef ab cd gh ÜZ")]
        self.assertEqual(parts(lines)[1], ["gh", "ÜZ"])
        self.assertEqual(parts([["ab", "cd"], ["cd", "ab"]])[1], [])
        self.assertEqual(parts([[], ["ab"]])[1], [])
        with self.assertRaises(ValueError):
            parts([])

    def test_multiplicity(self):
        self.assertEqual(missing([["x", "x"], ["y", "z"]], ["x", "x", "x", "w", "w"]), (2, 3))

    def test_enumerate(self):
        examples = [(), ("a",), ("b",), ("a", "b")]
        groups = [list(pair) for pair in product(examples, repeat=2)]
        for segments in product(groups, repeat=2):
            paths = [list(chain(*path)) for path in product(*segments)]
            for ref in examples:
                brute = min(editdistance.eval(p, ref) for p in paths)
                self.assertEqual(minimum(segments, ref), brute)

    def test_synthetic_rows(self):
        rnd = Random(4441)
        def sample():
            return [rnd.choice(["a", "b", "¤", "c¤", "dd", "ee"]) for _ in range(rnd.randrange(5))]
        for _ in range(500):
            lines = [sample()+["muss"]+sample()+["sein"]+sample() for _ in range(3)]
            ref = sample()+sample()+sample()
            for protect in (False, True):
                groups = branches(lines, protect)
                paths = {tuple(chain(*segments)) for segments in product(*groups)}
                self.assertIn(tuple(lines[0]), paths)
                if protect:
                    self.assertTrue(all("".join(p).count("¤") == "".join(lines[0]).count("¤") for p in paths))
                else:
                    self.assertTrue(all(tuple(row) in paths for row in lines))
                self.assertEqual(minimum(groups, ref), min(editdistance.eval(p, ref) for p in paths))
