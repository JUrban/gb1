import functools
import json
import operator
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from batches import N20, analysis, distinct, groups, route


class ReaderCounts(unittest.TestCase):
    def test_move(self):
        used = [(27, 0), (28, 1)]
        shown, answer = route(
            [27, 28],
            {"027": ["00", "p028.01"], "028": []},
            {27: {"p028.01": {"strict": "ja"}}},
            used,
        )
        self.assertEqual(shown[(28, 1)], 27)
        self.assertEqual(answer[(28, 1)]["strict"], "ja")
        with self.assertRaises(ValueError):
            route([27, 28], {"027": ["00", "p028.01"], "028": ["01"]}, {}, used)
        with self.assertRaises(ValueError):
            route([27, 28], {"027": ["00"], "028": []}, {}, used)
        with self.assertRaises(ValueError):
            route([27, 28], {"027": ["00"], "028": ["01"]}, {27: {"01": {}}}, used)

    def test_actual_production_functions(self):
        with TemporaryDirectory() as root:

            def write(name, data):
                path = Path(root) / "passes" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(data))

            write("text/keys.json", {"017": ["00", "01", "02"]})
            write(
                "readings/p017.json",
                {
                    "blind": True,
                    "lines": [{"line": i, "lm_text": "testwort"} for i in range(3)],
                },
            )
            write("text/answers/p017.json", {"rows": {"00": {"strict": "das"}}})
            write("layout/answers/p017.json", {"rows": []})
            a = analysis(Path(root), [17])
            self.assertEqual(a["missing"]["image"], [17])
            write("look/answers/p017.json", {"rows": {}})
            self.assertTrue(analysis(Path(root), [17])["complete_files"])
            write(
                "look/answers/p017.json",
                {
                    "rows": {
                        "00": {
                            "final": "testwort",
                            "checks": [{"verdict": "reverted"}],
                        },
                        "01": {"final": "ja", "checks": [{"verdict": "unsure"}]},
                        "02": {"final": ""},
                    }
                },
            )
            outcome = analysis(Path(root), [17])
            self.assertNotIn("testwort", json.dumps(outcome))
            self.assertEqual(outcome["text"]["total"]["changed"], 1)
            self.assertEqual(outcome["image"]["total"]["changed"], 2)
            self.assertEqual(outcome["image"]["total"]["looked"], 3)
            self.assertEqual(outcome["image"]["total"]["emptied"], 1)
            self.assertEqual(outcome["image"]["total"]["unsure"], 1)
            self.assertEqual(outcome["image"]["total"]["checks"], 2)

    def test_groups_and_duplicates(self):
        self.assertEqual([len(g) for g in groups(N20)["text"]], [9, 11])
        self.assertEqual([len(g) for g in groups(N20)["image"]], [3] * 6 + [2])
        for stages in groups(N20).values():
            self.assertEqual(functools.reduce(operator.iadd, stages, []), N20)
        with self.assertRaises(ValueError):
            distinct([("01", {}), ("01", {})])
