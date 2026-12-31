"""Reconstruct the cuts and check the votes and intact score decomposition."""

import unittest

import numpy as np

import bend180 as b
import swap180 as swap

# isort: split
from test179 import score

c = b.c


def erased(mask, bottom, by_ink, reverse):
    """Specify the lost pixels by rank in the original coordinates."""
    out = mask.copy()
    pixels = list(zip(*np.nonzero(mask), strict=True))
    if by_ink:
        order = sorted(
            pixels,
            key=lambda p: (-p[0] if bottom else p[0], -p[1] if reverse else p[1]),
        )
        drop = order[: int(0.25 * len(pixels) + 0.5)]
    else:
        k = int(0.25 * len(mask) + 0.5)
        drop = [(i, j) for i, j in pixels if (len(mask) - i - 1 if bottom else i) < k]
    for i, j in drop:
        out[i, j] = 0
    return out


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.text, cls.photos, cls.pool = c.inputs()
        cls.refs = b.references(cls.pool)
        cls.scores = b.compare(cls.text, cls.photos, cls.pool, cls.refs)

    def test_replay(self):
        self.assertEqual(self.scores.shape, (8, 5, 2, 7))
        self.assertEqual(
            list(self.refs), ["p1", "p4", "p5", "p13", "p16", "p17", "40.03a", "40.03b"]
        )
        np.testing.assert_allclose(
            self.scores[:, 0, 0, 0],
            [64.410, 22.049, 91.146, 25, 55.903, 30.382, 91.667, 3.472],
            rtol=0,
            atol=0.00051,
        )
        for cols in (slice(0, 3), slice(4, 7)):
            np.testing.assert_allclose(
                self.scores[..., cols].sum(-1), 100, rtol=0, atol=1e-10
            )
        self.assertTrue(np.all(self.scores[..., 3] <= self.scores[..., 1] + 1e-10))

    def test_cuts(self):
        for mask in self.refs.values():
            old = mask.copy()
            for bottom in (False, True):
                for by_ink in (False, True):
                    for reverse in (False, True):
                        x = b.blank(mask, bottom=bottom, by_ink=by_ink, reverse=reverse)
                        np.testing.assert_array_equal(
                            x, erased(old, bottom, by_ink, reverse)
                        )
            np.testing.assert_array_equal(old, mask)

    def test_center(self):
        for mask, table in zip(self.refs.values(), self.scores, strict=True):
            for label, x in zip(b.MODES, table, strict=True):
                examples = [mask]
                if label != "intact":
                    ink = label.endswith("-ink")
                    examples = [
                        erased(mask, label.startswith("bottom"), ink, r)
                        for r in ((False, True) if ink else (False,))
                    ]
                expected = np.mean(
                    [score(self.text, self.photos, self.pool, z) for z in examples],
                    axis=0,
                )
                np.testing.assert_allclose(x[0], expected, rtol=0, atol=1e-10)

    def test_swap(self):
        start = list(self.refs).index("40.03b")
        for end in ("40.03a", "p5"):
            finish = list(self.refs).index(end)
            for normalize in (False, True):
                values = swap.decisions(self.text, self.pool, self.refs, end, normalize)
                np.testing.assert_allclose(
                    values[[0, 3]],
                    self.scores[[start, finish], 0, 0, 0],
                    rtol=0,
                    atol=1e-10,
                )
                self.assertAlmostEqual(
                    swap.attribution(values).sum(), values[3] - values[0]
                )
                for keep in (False, True):
                    q = [
                        self.text.samples[i * c.N + b.f.m.CENTER]
                        for i in b.f.m.groups(self.text.marks)["list"]
                    ]
                    parts = b.intact(self.text, self.refs, keep)
                    vectors = np.array([b.parts(x, keep) for x in self.refs.values()])
                    norm = (vectors**2).sum(axis=2) if normalize else None
                    expected = np.stack(
                        [
                            np.r_[vectors[j, 0], vectors[k, 1]]
                            for k in (start, finish)
                            for j in (start, finish)
                        ]
                    )
                    if normalize:
                        expected /= np.linalg.norm(expected, axis=1)[:, None]
                    query = np.array([np.concatenate(b.parts(x, keep)) for x in q])
                    np.testing.assert_allclose(
                        swap.combine(parts, start, finish, norm),
                        query @ expected.T,
                        rtol=0,
                        atol=1e-12,
                    )

    def test_parts(self):
        queries = [
            q
            for q, r in zip(
                self.text.samples[b.f.m.CENTER :: 25], self.text.marks, strict=True
            )
            if r.digit == 2 and r.page != 89
        ]
        self.assertEqual(len(queries), 8)
        direct = c.a.scores(queries, list(self.refs.values()))
        # Each 36-vector is a block. The first row of blocks is all upper.
        # In each block of the middle row, only the first 18 bins are upper.
        upper = list(range(108)) + [
            j for start in (108, 144, 180) for j in range(start, start + 18)
        ]
        for view, keep in enumerate((False, True)):
            parts = b.intact(self.text, self.refs, keep)
            np.testing.assert_allclose(parts.sum(-1), direct[view], rtol=0, atol=1e-12)
            for i, q in enumerate(queries):
                v = c.t.s.r.descriptor(q, keep)
                for j, r in enumerate(self.refs.values()):
                    w = c.t.s.r.descriptor(r, keep)
                    self.assertAlmostEqual(
                        v[upper] @ w[upper], parts[i, j, 0], places=12
                    )


if __name__ == "__main__":
    unittest.main()
