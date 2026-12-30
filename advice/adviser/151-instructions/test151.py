"""Regression checks for both constructions, including target substitutions."""

import unittest
from unittest.mock import patch

import solve151 as s


class TestInstructions(unittest.TestCase):
    def test_order(self):
        moves = s.parse(
            "erst Umbenennung von $a$ in $c$, dann von $b$ in $a$ dann von $c$ in $b$."
        )
        self.assertEqual(s.apply("abba", moves), "baab")
        self.assertFalse(s.parse("durch Umbenennung"))
        with self.assertRaises(ValueError):
            s.parse("Umbenennung von $a$ in $b$ dann von ...")

    def test_capture(self):
        for move in ("ab", "aa", "cd"):
            with self.assertRaises(ValueError):
                s.apply("abba", [move])
        for text in ("(a)(a)A(a,a)", "(a)A(a,b)"):
            with self.assertRaises(ValueError):
                s.closed(text)

    def test_schedules(self):
        paths = list(s.traces("abba", "baab", 3, "abcd"))
        self.assertEqual(set(paths), {"acbacb", "adbadb", "bcabca", "bdabda"})
        self.assertEqual(len(s.compatible(paths, "acbacb", {1, 4})), 2)
        self.assertEqual(s.compatible(paths, "acbacb", {1}), ["acbacb"])

    def test_layout(self):
        orders = list(s.prenex("abab", "ccc"))
        self.assertEqual(
            orders,
            [
                ("AEE", "cababcc", False),
                ("EAE", "acbabcc", False),
                ("EEA", "abcabcc", False),
            ],
        )
        self.assertTrue(all(bad for _, _, bad in s.prenex("abab", "aaa")))
        self.assertEqual(
            s.minimal({"a": "aa", "b": "ab", "c": "ba", "d": "bb"}, "bb"), [(1, 2)]
        )

    def test_mask_isolation(self):
        lines = s.f.rows(s.f.pages())

        def replay():
            with patch.object(s.f, "rows", return_value=lines):
                return list(s.cases())

        baseline = replay()
        for addr in [(62, 12), (94, 23)]:
            kind, line = lines[addr]
            lines[addr] = kind, line.translate(str.maketrans("xyz", "aaa"))
        # Even the side word can be wrong. It does not choose the options.
        kind, line = lines[94, 21]
        lines[94, 21] = kind, line.replace("rechts", "links")
        changed = replay()
        self.assertEqual(len(baseline), 2)
        for a, b in zip(baseline, changed, strict=True):
            self.assertEqual(a[:-1], b[:-1])
            self.assertNotEqual(a[-1], b[-1])

    def test_archive(self):
        for page, _, _, opts, collisions, key in s.cases():
            self.assertEqual([v[1] for _, v in s.archived(page)], [key, key])
            self.assertEqual(
                sum(a == b for a, b in zip(opts["copy"], key, strict=True)), 4
            )
            if page == 62:
                self.assertEqual(opts["swap"], key)
                self.assertEqual(opts["execute"], key)
            else:
                self.assertEqual(collisions, {"copy", "both"})
                self.assertEqual(opts["right"], key)
                self.assertEqual(len(s.minimal(opts, key)), 6)
                self.assertEqual(
                    s.minimal(
                        {k: v for k, v in opts.items() if k not in collisions}, key
                    ),
                    [(1,), (2,), (4,), (6,), (7,)],
                )


class TestTransfer(unittest.TestCase):
    def test_ink(self):
        import ink151

        seen = set()
        for page, donor, (dx, tag, active, ranks, _) in ink151.run():
            seen.add((page, donor, dx, tag))
            self.assertGreater(ranks[-1].mean(), ranks[0].mean())
            if page == 62:
                self.assertTrue((ranks[-1] == ranks[1]).all())
                self.assertTrue((ranks[-1] > ranks[0]).all())
            else:
                self.assertEqual(active.tolist(), [0, 1, 3, 5, 6])
                self.assertGreater(ranks[-1].mean(), ranks[:-1].mean(1).max())
                if tag == "transfer":
                    self.assertNotEqual(page, donor)
                    self.assertTrue((ranks[-1, -2:] < ranks[0, -2:]).all())
                    # Without the outer declaration the unsafe copy wins.
                    self.assertEqual(ranks[:, 1:].mean(1).argmax(), 0)
                    # Reject the two collisions, still hiding the first slot.
                    self.assertGreater(ranks[-1, 1:].mean(), ranks[1, 1:].mean())
                    # Remove all declarations and the safe readings flip at -8.
                    self.assertEqual(
                        ranks[-1, 2:].mean() > ranks[1, 2:].mean(), dx != -8
                    )
        self.assertEqual(len(seen), 21)


if __name__ == "__main__":
    unittest.main()
