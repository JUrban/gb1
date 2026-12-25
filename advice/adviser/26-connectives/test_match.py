import json
import unittest
from pathlib import Path

import numpy as np

from blind import groups
from match import COMPARE, CONTROLS, Q, calibrate, rank


class Check(unittest.TestCase):
    def test_ranking(self):
        queries = np.array([[1.0, 1.0], [0.9, 1.0], [0.2, 0.3]])
        keys = np.array([[3, 4, i] for i in range(3)])
        d = rank(queries[0], keys, ["a", "a", "b"], queries)
        self.assertEqual(d, {"a": [1, "3.4.0", 1.0], "b": [2, "3.4.2", 0.25]})

    def test_exclude(self):
        ids = np.array([[1, 0, 1], [1, 1, 1], [2, 0, 1]])
        fs = np.array([[1.0, 1.0], [1.0, 1.0], [0.2, 0.3]])
        got = calibrate(ids, np.array(["mit", "mit", "von"]), fs)
        self.assertEqual(got["mit"], [2, 1, 0])
        self.assertEqual(got["von"], [1, 2, 0])

    def test_plates(self):
        ids = set(Q.values()) | {
            (p, i) for g in CONTROLS.values() for p, v in g.items() for i in v
        }
        ids.update(k for cc in COMPARE.values() for k in cc)
        all_cases = [k for group in groups().values() for k in group]
        self.assertEqual(len(set(all_cases)), len(all_cases))
        self.assertTrue(set(all_cases) <= ids)

    def test_saved(self):
        a = json.loads(Path(__file__).with_name("results.json").read_text())
        self.assertEqual(set(a["words"]), set(Q))
        for k in ["49.20/195", "49.24/234", "49.28/272"]:
            self.assertEqual(a["words"][k][0][0], "mit")
            self.assertGreater(a["checks"][k]["height"], a["or_height"][2])
        for k in ["49.20/192", "49.24/230", "50.12/118"]:
            self.assertEqual(a["words"][k][0][0], "vertauschung")
        v = a["transfer"]
        self.assertGreater(min(v["verb"].values()), max(0.90, max(v["noun"].values())))


if __name__ == "__main__":
    unittest.main()
