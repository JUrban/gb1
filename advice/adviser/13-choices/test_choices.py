"""Offline regression and exactness checks. Use python -B test_choices.py."""

import itertools
import json
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from choices import bridge, copy_control, distance, shortlist
from compare import analyse, live, oracle, refs, score
from recall import chance


class Checks(unittest.TestCase):
    def test_infix_and_global_against_enumeration(self):
        randomizer = random.Random(27)

        def tokens():
            return randomizer.choices(["a", "b", "a"], k=randomizer.randrange(5))

        for _ in range(250):
            ref = tokens()
            slots = [(tokens(), tokens()) for _ in range(randomizer.randrange(5))]
            paths = [
                list(itertools.chain.from_iterable(c))
                for c in itertools.product(*slots)
            ]
            self.assertEqual(
                oracle(ref, slots), min(score.infix(ref, p)[0] for p in paths)
            )
            self.assertEqual(
                oracle(ref, slots, False), min(distance(ref, p) for p in paths)
            )

    def test_exits_in_arc_and_crosses_rows(self):
        m = analyse(["a", "b", "c", "d", "e"], [("x a b c", "y z c"), ("z z", "d e x")])
        self.assertEqual(m["row_min"], 0)
        self.assertGreater(min(m["primary"], m["donor"]), 0)
        m = analyse(["a", "b", "c"], [("a b z", "z b c")], False)
        self.assertEqual((m["row_min"], m["span_min"]), (1, 0))

    def test_bridge(self):
        self.assertEqual(
            bridge("a ⟨?⟩ c", "a b c", score.words), (["a", "b", "c"], 1, 1)
        )
        for d in ["a c", "c b a", "a b b c", "a b c a", "a b ¤ c", "a ⟨?⟩ c"]:
            self.assertEqual(bridge("a ⟨?⟩ c", d, score.words), (["a", "c"], 0, 1))
        for a in ["a ⟨?⟩ c c", "a⟨?⟩c", "a ⟨?⟩ ⟨?⟩ c", "⟨?⟩ c"]:
            self.assertEqual(bridge(a, "a b c", score.words)[1], 0)

    def test_future(self):
        readings = {
            1: [["bäume", "stehen"]],
            2: [["bäumen", "stehen"]],
            3: [["baumhaus"]],
        }
        hints = shortlist(1, readings, [2])
        self.assertEqual(hints, [("bäumen", [2], 1 / 6)])
        self.assertEqual(copy_control(readings[1][0], hints), ["bäumen", "stehen"])
        self.assertAlmostEqual(chance([{"a"}, {"b"}, {"a"}, {"c"}], 2, "a"), 5 / 6)

    def test_window(self):
        blocks = [{"page": 4, "text": "a " * 30}, {"page": 6, "text": "a " * 30}]
        with (
            tempfile.TemporaryDirectory() as d,
            patch.object(refs, "pages", return_value=blocks),
        ):
            primary, donor = Path(d) / "e", Path(d) / "p"
            for root in (primary, donor):
                (root / "readings").mkdir(parents=True)
                names = ["IMG_1092_L", "IMG_1092_R"]
                (root / "pages.json").write_text(
                    json.dumps([{"name": n} for n in names])
                )
                for n in names:
                    (root / "readings" / (n + ".json")).write_text(
                        json.dumps({"lines": [{"line": 0, "lm_text": "a " * 15}]})
                    )
            self.assertEqual(
                dict(live(primary, donor, 4, 4, "readings", "readings"))[4]["row_min"],
                0,
            )
            (primary / "pages.json").write_text('[{"name":"IMG_1092_L"}]')
            with self.assertRaisesRegex(ValueError, "page 5"):
                dict(live(primary, donor, 4, 4, "readings", "readings"))


if __name__ == "__main__":
    unittest.main()
