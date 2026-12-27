"""Independent small-domain comparison and checks against the algebraic cases."""

import unittest
from itertools import product

import joint83 as joint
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

    def test_joint(self):
        propagated = 0
        kept = 0
        cost = [0, 0]
        for tree in t.corpus():
            orig = "".join(s for _, _, s in t.sites(tree))
            options = joint.survivors(tree)
            kept += len(options)
            self.assertIn(orig, options)
            for reading in options:
                # Transposition reverses each argument pair, leaving xx and yy alone.
                transposed = "".join(
                    reading[i : i + 2][::-1] for i in range(0, len(reading), 2)
                )
                self.assertIn(transposed, options)
            for b in (False, True):
                routes = dict(joint.paths(options, b))
                self.assertEqual(set(routes), set(options))
                cost[int(b)] += len(routes[orig])
                for reading, indices in routes.items():
                    self.assertEqual(len(indices), len(set(indices)))
                    self.assertEqual(
                        [
                            v
                            for v in options
                            if all(v[i - 1] == reading[i - 1] for i in indices)
                        ],
                        [reading],
                    )
            for position in routes[orig]:
                distance = joint.one_wrong(options, orig, position)
                self.assertIn(distance, (1, 2))
                propagated += distance == 2
        self.assertEqual(propagated, 22)
        self.assertEqual(kept, 337)
        self.assertEqual(cost, [34, 34])

    def test_continuations(self):
        # Read only the consequent on 78 r03, withholding the repeated premise.
        def row(page, line):
            d = (
                (t.ROOT / f"edition/pages/p{page:03}.md")
                .read_text()
                .split("## D.")[1]
                .split("## E.")[0]
            )
            return d.split(f"**l{line:02}**")[1].split("- **l")[0]

        target = row(78, 3).splitlines()[0].split("\\seq")[1].strip().rstrip("$")
        self.assertEqual(target, "A(a,b)")
        display = (
            row(94, 23).split("formulas read from the photograph")[1].split("$")[1]
        )
        self.assertEqual(display, r"(z)(Ex)(Ey)(\overline{A(x,y)} \vee A(z,z))")

        def atom(s):
            return f"A({s[0]},{s[1]})"

        same_order = [
            s for s in t.ALTS if atom(s.translate(str.maketrans("xy", "ab"))) == target
        ]
        either = [
            s
            for s in t.ALTS
            if any(
                atom(s.translate(str.maketrans("xy", args))) == target
                for args in ("ab", "ba")
            )
        ]
        self.assertEqual(same_order, ["xy"])
        self.assertEqual(either, ["xy", "yx"])
        self.assertEqual(
            [
                s
                for s in t.ALTS
                if r"(z)(Ex)(Ey)(\overline{" + atom(s) + r"} \vee A(z,z))" == display
            ],
            ["xy"],
        )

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
