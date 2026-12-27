"""Local checks for the page 106 study and proposed follow-up."""

import json
import re
from collections import Counter
from unittest import TestCase
from unittest.mock import patch

import context85 as ctx
import number85 as n
import sensitivity85 as s


class TestRows(TestCase):
    def test_protected(self):
        with self.assertRaises(ValueError):
            ctx.page_rows(25)
        with self.assertRaises(ValueError):
            ctx.supplement("    l03: ¤", 3, {3: "exposed"})

    def test_pairs(self):
        data = list(ctx.audit())
        self.assertEqual(len(data), 18)
        self.assertEqual(sum(len(e) for _, _, e, *_ in data), 55)
        self.assertEqual(sum(len(m) for _, _, _, m, *_ in data), 16)
        places = json.loads((ctx.PACKET.parent / "places.json").read_text())["places"]
        kinds = {
            p["name"]: ("empty" if p.get("planted") else p["kind"]) for p in places
        }
        self.assertEqual(
            Counter(kinds[k] for k, _, _, m, *_ in data if m),
            {"asked": 5, "empty": 3, "control": 2},
        )
        for i, seen, eligible, missing, old, new in data:
            q = int(i[-2:])
            self.assertEqual(set(ctx.typed(new)), seen | eligible | {q})
            self.assertEqual(old != new, bool(missing))
            self.assertEqual(
                old[old.index("Pictures:") :], new[new.index("Pictures:") :]
            )
            self.assertEqual(old.count("¤"), new.count("¤"))

            def target(text):
                return re.search(
                    r"The row asked about.*?\n\n    l\d+: [^\n]+", text
                ).group()

            self.assertEqual(target(old), target(new))
            for r, text in ctx.typed(old).items():
                self.assertEqual(ctx.typed(new)[r], text)
            if i == "p106_l15":
                self.assertEqual(
                    missing, {16: "dem Durchschnitt derjenigen Mengen, welche"}
                )
            if i == "p067_l01":
                self.assertEqual(seen, set())
                self.assertEqual(set(missing), {2, 3})


class TestInk(TestCase):
    def test_exclusions(self):
        self.assertEqual(
            Counter(n.label(k) for k, p, _ in n.boxes() if p == 106),
            {"u": 3, "n": 6, "?": 1},
        )
        with self.assertRaises(ValueError):
            n.rank("106.22", [n.TARGET], {}, 0)
        feats = {"106.22": 0, "106.06b": 1, "106.23a": 2}
        with patch.object(n, "compare", side_effect=lambda a, b: (abs(a - b),)):
            pred, near = n.rank("106.22", list(feats), feats, 0)
            self.assertEqual(pred, "u")
            self.assertEqual(near[0][1], "106.23a")

    def test_location_and_controls(self):
        for pad in (0, 3):
            images = n.read_images(pad)
            self.assertEqual(len(images), 20)
            left, top, w, h, _ = s.component(images[n.TARGET])
            for x in [720, 730]:
                self.assertTrue(left <= x < left + w and top <= 1795 < top + h)
            adjacent = [k for k in images if not k.startswith("106.")]
            local = [k for k in images if k.startswith("106.") and k != n.TARGET]
            for level in n.LEVELS:
                feats = {k: n.features(im, level) for k, im in images.items()}
                for method in [0, 1]:
                    self.assertEqual(
                        n.rank(n.TARGET, adjacent, feats, method)[0],
                        "n" if level < 0 else "u",
                    )
                    self.assertEqual(n.rank(n.TARGET, local, feats, method)[0], "u")
