"""Assignment and presentation invariants on synthetic input."""
from collections import Counter
import unittest

from rival_control import paired, rotate


def source(p, i, rev):
    label = f"{p}.{i}"
    return (dict(condition="image", page=p, row=i, reverse=rev, digest=label, visual_tokens=i+1),
            f"ask {label} {rev}", [label.encode()])


class ControlTest(unittest.TestCase):
    def test_sizes(self):
        for size in range(2, 101):
            rows = list(range(0, 3 * size, 3))
            mapping = rotate([(2, i) for i in rows[::-1]])
            self.assertEqual(sorted(mapping.values()), rows)
            for i in rows:
                self.assertEqual((mapping[2, i]-i) % (3*size), 3*(size//2))
        for keys in ([(0, 0)], [(1, 0), (1, 0)], [(1, 0), (2, 0)]):
            with self.assertRaises(ValueError):
                rotate(keys)

    def test_permutation(self):
        original = [source(p, i, r) for p in (1, 2) for i in range(2+p) for r in (False, True)]
        tasks = paired(original)
        self.assertEqual(tasks, paired(reversed(original)))
        self.assertEqual(len(tasks), 28)
        for arm in ("image", "rotated"):
            for rev in (False, True):
                selected = [(r, t, f) for r, t, f in tasks if r["condition"] == arm and r["reverse"] == rev]
                self.assertEqual(Counter(t for _, t, _ in selected),
                                 Counter(t for r, t, _ in original if r["reverse"] == rev))
                self.assertEqual(Counter(f[0] for _, _, f in selected),
                                 Counter(f[0] for r, _, f in original if r["reverse"] == rev))
                for r, t, f in selected:
                    self.assertEqual(r["source"] == r["row"], arm == "image")
                    self.assertEqual(t, source(r["page"], r["row"], rev)[1])
                    expect, _, frame = source(r["page"], r["source"], rev)
                    self.assertEqual(f, frame)
                    self.assertEqual(r["digest"], expect["digest"])
                    self.assertEqual(r["visual_tokens"], expect["visual_tokens"])

    def test_failed_checks(self):
        orig = [source(1, i, r) for i in range(2) for r in (False, True)]
        for bad in ([], orig[1:], orig+[orig[0]], orig[:-1]+[(*orig[-1][:2], [b"wrong"])]):
            with self.assertRaises(ValueError):
                paired(bad)
        for d in (False, True):
            orig[-1-int(d)][2][0] = orig[0][2][0]
        with self.assertRaises(ValueError):
            paired(orig)
