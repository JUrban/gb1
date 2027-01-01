"""Check both orientations, abstentions and source weights on development ink."""

import unittest
from collections import Counter

import numpy as np

import locate186 as loc
import ones186 as extra


def features(im):
    return np.stack([loc.n.c.t.s.r.descriptor(im, keep) for keep in (False, True)])


def replay(pair, one_vectors, two):
    """Squared distance to a unit vector is twice one minus its cosine."""
    left, right = pair
    d2 = np.stack([((q - two) ** 2).sum(1) for q in pair])
    d1 = np.stack(
        [
            np.minimum.reduce([((q - ref) ** 2).sum(1) for ref in one_vectors])
            for q in (left, right)
        ]
    )
    tol = 2e-10

    def smaller(a, b):
        if abs(a - b) <= tol:
            return -1
        return int(b < a)

    ranked = smaller(*d2.mean(1))
    relative = smaller(*(d2 - d1).mean(1))
    votes = [smaller(*dist) for dist in d2.T]
    agree = votes[0] if len(set(votes)) == 1 else -1
    strict = -1
    for i in (0, 1):
        if (d2[i] + tol < d1[i]).all() and (d1[1 - i] + tol < d2[1 - i]).all():
            strict = i
    return ranked, relative, agree, strict


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boxes, cls.cuts, cls.one, cls.twos = loc.inputs()
        cls.parts, cls.results = loc.trials(cls.cuts, cls.one, list(cls.twos.values()))
        cls.targets = loc.truth(cls.boxes)
        cls.sources, cls.refs = extra.singles()
        _, cls.w, cls.more = extra.experiment(
            cls.boxes, cls.cuts, cls.one, cls.twos, cls.sources, cls.refs
        )

    def test_boxes(self):
        self.assertEqual(
            Counter(b.label for b in self.boxes),
            {
                "11": 5,
                "12": 10,
                "21": 5,
                "22": 3,
                "13": 2,
                "23": 2,
                "32": 1,
                "52": 1,
                "62": 1,
            },
        )
        self.assertEqual(Counter(self.targets), {-1: 10, 0: 7, 1: 13})
        self.assertEqual(len({(b.page, b.bounds) for b in self.boxes}), 30)
        self.assertEqual({b.page for b in self.boxes}, {57, 66, 83, 86, 93})
        self.assertEqual(len(self.twos), 8)
        self.assertEqual(set(self.sources), {83, 93})
        self.assertEqual(len(self.refs), 8)
        self.assertFalse(set(loc.ink.f.pages()) & {25, 45, 64, 85, 91, 113})
        for b, t in zip(self.boxes, self.targets, strict=True):
            expect = {"12": 1, "21": 0, "23": 0, "32": 1, "52": 1, "62": 1}.get(
                b.label, -1
            )
            self.assertEqual(t, expect)

    def test_distances(self):
        a = features(self.one)
        refs = list(map(features, self.twos.values()))
        for i, cuts in enumerate(self.cuts):
            for key, pair in cuts.items():
                halves = list(map(features, pair))
                expected = [replay(halves, [a], two) for two in refs]
                np.testing.assert_array_equal(expected, self.results[key][i])
            self.assertEqual(self.parts[i], "parts" in cuts)
            n = "parts" if "parts" in cuts else 0
            np.testing.assert_array_equal(
                self.results["fallback"][i], self.results[n][i]
            )

    def test_reversal(self):
        swapped = loc.locate(
            [c[0][::-1] for c in self.cuts], self.one, list(self.twos.values())
        )
        orig = self.results[0]
        np.testing.assert_array_equal(swapped, np.where(orig == -1, -1, 1 - orig))

    def test_ties_and_agreement(self):
        # Each row is similarity to the 1 then to the 2.
        def decide(a, b):
            return loc.decide(np.array([a, b])[:, None, :, :])[0, 0].tolist()

        tied = [[0.6, 0.6], [0.6, 0.6 + 5e-11]]
        self.assertEqual(decide(tied, tied), [-1] * 4)
        right = [[0.8, 0.1], [0.1, 0.8]]
        self.assertEqual(decide(right, right), [1] * 4)
        self.assertEqual(decide(right, right[::-1]), [-1] * 4)
        both = [[0.4, 0.6], [0.4, 0.8]]
        self.assertEqual(decide(both, both), [1, 1, 1, -1])
        self.assertEqual(decide(right, both), [1, 1, 1, -1])

    def test_outcomes(self):
        for key, trial in self.results.items():
            use = self.parts if key == "parts" else np.ones(len(self.boxes), dtype=bool)
            counts = loc.counts(self.targets[use], trial[use])
            for j, row in enumerate(counts):
                for k, totals in enumerate(row):
                    expected = [0] * 4
                    for truth, vote in zip(
                        self.targets[use], trial[use, j, k], strict=True
                    ):
                        if truth == -1:
                            expected[3] += int(vote != -1)
                        elif vote == -1:
                            expected[2] += 1
                        else:
                            expected[int(vote != truth)] += 1
                    np.testing.assert_array_equal(totals, expected)

    def test_other_photographs(self):
        photos = loc.ink.f.pages()
        for i, box in enumerate(self.boxes):
            allowed = {p for p in self.sources if photos[p] != photos[box.page]}
            expected = [
                0
                if p not in allowed
                else 1 / len(allowed) / list(self.sources).count(p)
                for p in self.sources
            ]
            np.testing.assert_allclose(self.w[i], expected)
        with self.assertRaises(ValueError):
            extra.weights(["photo"], np.array(["photo"]))

    def test_additional_one(self):
        a, two = features(self.one), features(self.twos[loc.FIXED])
        more = list(map(features, self.refs))
        for i, cuts in enumerate(self.cuts):
            pair = list(map(features, cuts[0]))
            for j, v in enumerate(more):
                for k, ones in (("original", [a]), ("replace", [v]), ("add", [a, v])):
                    np.testing.assert_array_equal(
                        replay(pair, ones, two), self.more[k][i, j]
                    )
        for trial in self.more.values():
            for j in (1, 3):
                counts = extra.outcomes(self.targets, trial[:, :, j], self.w)
                for i, box in enumerate(self.boxes):
                    means = []
                    for page in sorted(set(self.sources) - {box.page}):
                        calls = trial[i : i + 1, self.sources == page, j : j + 1]
                        means.append(
                            loc.counts(self.targets[i : i + 1], calls).mean((0, 1))
                        )
                    np.testing.assert_allclose(counts[i], np.mean(means, 0))


if __name__ == "__main__":
    unittest.main()
