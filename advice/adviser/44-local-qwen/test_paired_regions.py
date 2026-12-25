"""Synthetic graph and order checks, including all 3 x 3 incidence matrices."""
from itertools import product
import unittest

from paired_regions import Group, Region, layout, link

BOX = (1, 2, 3, 4)


class Components(unittest.TestCase):
    def test_graph(self):
        groups = link([0, 3, 5, 6, 8, 11, 12], [
            Region(1, (5,)), Region(2, (0, 8)), Region(3, (5,)),
            Region(4, (3, 6)), Region(5, (6,)), Region(6, (), BOX),
            Region(7, (12,)), Region(8, (11,))])
        self.assertEqual(groups, [Group((0, 8), (2,)), Group((3, 6), (4, 5)),
                                  Group((5,), (1, 3)), Group((11,), (8,)),
                                  Group((12,), (7,)), Group((), (6,))])
        counts = layout(groups)
        self.assertEqual([counts[k] for k in ("pairs", "physical_interleaving",
                         "reading_interleaving", "both_interleaved", "inversions")], [10, 3, 1, 1, 1])

    def test_bad_ids(self):
        for rows, regions in (([0, 1], [Region(1, (0,))]), ([0], [Region(1, (0, 0))]),
                              ([0], [Region(1, (False,))]), ([0], [Region(1, (0, 1))]),
                              ([0, 0], [Region(1, (0,))]), ([2, 1], [Region(1, (1, 2))]),
                              ([0], [Region(1, (0,)), Region(1, (0,))]),
                              ([0], [Region(1, (0,)), Region(2, ())]),
                              ([0], [Region(1, (0,)), Region(2, (), (0, 0, 0, 2))])):
            with self.assertRaises(ValueError):
                link(rows, regions)

    def test_exhaustive(self):
        # Independent transitive closure on 6 vertices.
        valid = 0
        for bits in product((False, True), repeat=9):
            records = [Region(i+1, tuple(j for j in range(3) if bits[3*i+j]), BOX)
                       for i in range(3)]
            if set().union(*(set(r.rows) for r in records)) != set(range(3)):
                with self.assertRaises(ValueError):
                    link(range(3), records)
                continue
            valid += 1
            g = link(range(3), records)
            reach = [[a == b for a in range(6)] for b in range(6)]
            for r in records:
                for j in r.rows:
                    i = r.number + 2
                    reach[i][j] = reach[j][i] = True
            for k, i, j in product(range(6), repeat=3):
                reach[i][j] |= reach[i][k] and reach[k][j]
            expected = {tuple(j for j, v in enumerate(row) if v) for row in reach}
            self.assertEqual(expected, {z.rows + tuple(i+2 for i in z.regions) for z in g})
            counts = layout(g)
            self.assertEqual(counts["regions"], 3)
            self.assertEqual(counts["rows"], 3)
        self.assertEqual(valid, 343)


if __name__ == "__main__":
    unittest.main()
