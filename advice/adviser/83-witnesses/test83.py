"""Independent small-domain comparison and checks against the algebraic cases."""

import unittest
from itertools import product

import transfer83 as t


def direct(tree, names):
    domain = range(2)
    cells = list(product(sorted(names), domain, domain))
    valid = 0
    traces = []
    for m in range(1 << len(cells)):
        ip = {k: set() for k in names}
        for j, (k, x, y) in enumerate(cells):
            if m & (1 << j):
                ip[k].add((x, y))
        valid |= int(t.logic.holds(tree, domain, ip, {})) << m

        def visit(node, ip=ip):
            if node[0] in ("all", "ex"):
                yield tuple(
                    t.logic.holds(node[2], domain, ip, {node[1]: v}) for v in domain
                )
            else:
                for sub in node[1:]:
                    yield from visit(sub)

        traces.append(list(visit(tree)))
    outer = tuple(
        tuple(sum(int(tr[i][x]) << m for m, tr in enumerate(traces)) for x in domain)
        for i in range(len(traces[0]))
    )
    return valid, outer


class TestTransfer(unittest.TestCase):
    def test_scalar(self):
        for tree in t.corpus():
            names = t.logic._signature(tree)[0]
            world = t.World(2, names)
            for path, _, _ in t.sites(tree):
                for alt in t.ALTS:
                    variant = t.replace(tree, path, alt)
                    self.assertEqual(world.measure(variant), direct(variant, names))

    def test_algebra(self):
        accepted = {
            "R147": ["xy yx", "xx xy yx yy"],
            "R162": ["xy", "xy"],
            "R166": ["xy", "xx xy", "xx xy", "xy"],
            "R181": ["xy yx"] * 4,
            "R183": ["xy", "xy"],
            "R184": ["xx xy", "xy", "xy", "xx xy"],
            "R189,R201": ["xy yy", "xx xy"],
            "R190,R221": ["xx xy yx yy"],
            "R219": ["xx xy yx yy"],
        }
        seen = {}
        for rid, _i, _name, orig, outs in t.study():
            self.assertEqual(orig, "xy")
            self.assertEqual(outs[orig], ((False, False),) * 3)
            for alt, v in outs.items():
                self.assertEqual(v[1], v[2])
                self.assertEqual(v[1][1], alt != orig)
            seen.setdefault(rid, []).append(
                " ".join(a for a, v in outs.items() if not v[1][0])
            )
        self.assertEqual(seen, accepted)

    def test_exclusions(self):
        for s in (
            "all x. A(x,y)",
            "all x. all y. A(x)",
            "all x. all z. A(x,z)",
            "all x. all x. A(x,x)",
        ):
            with self.assertRaises(ValueError):
                list(t.sites(t.logic.parse(s)))


if __name__ == "__main__":
    unittest.main()
