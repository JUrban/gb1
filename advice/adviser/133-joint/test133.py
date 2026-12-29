"""Real-photo regression checks. The graph key and target labels are for scoring."""

import unittest

import numpy as np

from joint133 import compile_proofs, encode, joint, terms
from parallel133 import assign, diagram_choices, equivalent, mood, paired, vowel_scores
from reader133 import inputs, logic132, oof, photograph_ids
from score133 import metrics


class Reader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c, labels, key = logic132.read()
        s = {k: v.upper() for k, v in labels.items()}
        slots, x, photos, graph = inputs(c, s)
        cls.c, cls.s, cls.labels, cls.key, cls.graph = c, s, labels, key, graph
        cls.slots, cls.x, cls.photos = slots, x, photos
        cls.y = np.array([int(terms(labels[k])[side].islower()) for k, side in slots])
        cls.proofs = compile_proofs(s, graph, slots)
        cls.logits = oof(x, cls.y, photos)
        cls.linked = joint(cls.logits, cls.proofs)

    def test_masks(self):
        self.assertEqual(self.x.shape, (114, 10))
        self.assertEqual(len(set(self.slots)), len(self.slots))
        self.assertEqual(self.y.sum(), 29)
        self.assertEqual(self.key, self.graph)
        for i in range(0, len(self.y), 2):
            k, _ = self.slots[i]
            self.assertEqual(encode(self.s[k], self.y[i : i + 2]), self.labels[k])
        with self.assertRaises(ValueError):
            inputs(self.c, self.labels)
        with self.assertRaises(ValueError):
            compile_proofs(self.labels, self.graph, self.slots)

    def test_photo_isolation(self):
        ids = photograph_ids(self.c)
        self.assertEqual(ids[50], ids[51])
        self.assertNotEqual(ids[49], ids[50])
        for photo in set(self.photos):
            held = self.photos == photo
            y = self.y.copy()
            y[held] = 1 - y[held]
            scores = oof(self.x, y, self.photos)
            self.assertTrue(np.array_equal(self.logits[held], scores[held]))
            self.assertTrue(
                np.array_equal(self.linked[held], joint(scores, self.proofs)[held])
            )

    def test_options(self):
        self.assertEqual(len(self.proofs), 21)
        self.assertEqual(
            sorted(np.concatenate([p.idx for p in self.proofs])), list(range(114))
        )
        for proof in self.proofs:
            options = proof.options.tolist()
            self.assertIn(self.y[proof.idx].tolist(), options)
            self.assertEqual(options, sorted(options))
            self.assertEqual(len(set(self.photos[proof.idx])), 1)
            self.assertEqual(
                joint(np.zeros_like(self.y), self.proofs)[proof.idx].tolist(),
                options[0],
            )

    def test_primary(self):
        idx = np.ones(114, dtype=bool)
        raw = self.logits > 0
        self.assertEqual(
            metrics(raw, self.y, self.proofs, idx),
            {
                "terms": 100,
                "expressions": 45,
                "proofs": 12,
                "bars_added": 8,
                "bars_found": 23,
            },
        )
        self.assertEqual(
            metrics(self.linked, self.y, self.proofs, idx),
            {
                "terms": 107,
                "expressions": 50,
                "proofs": 17,
                "bars_added": 2,
                "bars_found": 24,
            },
        )
        self.assertEqual(np.sum((raw == self.y) & (self.linked != self.y)), 1)

    def test_moods(self):
        self.assertTrue(equivalent("M>P", "-Mp"))
        self.assertFalse(equivalent("M>P", "-MP"))
        self.assertEqual(mood("S>p", "SP"), "E")
        self.assertEqual(mood("+Mp", "MP"), "O")
        self.assertIsNone(mood("m>s", "MS"))

    def test_parallel_links(self):
        ds, skip = diagram_choices(self.c, self.s, self.logits, self.proofs)
        self.assertEqual(skip, [("49.23", "49.24", "49.25")])
        table = vowel_scores()
        first, words = assign(self.linked, ds, True, table)
        self.assertEqual(words, "AII EIO IAI OAO")
        self.assertEqual(np.sum(first != self.y), 3)
        self.assertFalse(
            np.array_equal(first, assign(self.linked, ds, True, table[::-1])[0])
        )
        both, n = paired(first, self.proofs, self.s, self.logits, False)
        last, m = paired(first, self.proofs, self.s, self.logits, True)
        self.assertEqual((n, m), (8, 16))
        self.assertTrue(np.array_equal(both, last))
        self.assertEqual(
            [self.slots[i] for i in np.flatnonzero(both != self.y)], [("51.12a", 1)]
        )


if __name__ == "__main__":
    unittest.main()
