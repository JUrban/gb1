"""Brute-force all edit sequences for small inputs. No manuscript data."""
from itertools import product
import unittest

from mandatory import optional, required, t


def oracle(a, b):
    results = []
    def walk(i, j, cost, credit, history):
        if i == len(a) and j == len(b):
            results.append(((cost, -credit), set(history)))
            return
        for n, m in ((0,1), (1,0), (1,1), (2,1), (3,1), (1,2), (1,3)):
            if i+n > len(a) or j+m > len(b):
                continue
            left, right = a[i:i+n], b[j:j+m]
            if n+m > 2 and (not all(t.is_word(x) for x in left+right)
                            or "".join(left) != "".join(right)):
                continue
            match = n+m > 2 or left == right
            walk(i+n, j+m, cost+int(not match), credit+int(match), history+[(i,i+n,j,j+m)])
    walk(0, 0, 0, 0, [])
    minimum = min(key for key, path in results)
    paths = [path for key, path in results if key == minimum]
    return minimum, len(paths), set.intersection(*paths)


class Mandatory(unittest.TestCase):
    def test_compare_to_oracle(self):
        sequences = [s for n in range(4) for s in product(("aa", "bb", "aabb", t.MARK), repeat=n)]
        for a, b in product(sequences, repeat=2):
            self.assertEqual(required(a, b), oracle(a, b))

    def test_tied_dispute_and_tied_agreement(self):
        for a, b, label in ((["gelb", "blau"], ["rot"], t.DIFF), (["rot"], ["rot", "rot"], t.SAME)):
            classes = t.classify([dict(core=x) for x in a], [dict(core=x) for x in b])
            self.assertEqual(required(a, b), ((2, 0) if label == t.DIFF else (1,-1), 2, set()))
            self.assertEqual([x[0] for x in optional(classes, a, b)], [label])

    def test_three_words_and_a_dispute(self):
        a = ["stadt", "haus", "tür", "gelb"]
        b = ["stadthaustür", "rot"]
        self.assertEqual(required(a,b), ((1,-1), 1, {(0,3,0,1), (3,4,1,2)}))
        self.assertEqual(required(b,a), oracle(b,a))

    def test_two_choices_preserve_flanks(self):
        a, b = ["davor", "gelb", "blau", "danach"], ["davor", "rot", "danach"]
        self.assertEqual(required(a,b), ((2,-2), 2, {(0,1,0,1), (3,4,2,3)}))


if __name__ == "__main__":
    unittest.main()
