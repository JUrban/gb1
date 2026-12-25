import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from evaluate import crossfit, distance, fit, score
from queue_rows import eligible, read
from replay import select
from router import before, predict, text_features
from sklearn.linear_model import PoissonRegressor
from sklearn.preprocessing import StandardScaler


class Checks(unittest.TestCase):
    def test_weights(self):
        x = [[1, 4, 0], [1, 6, 1], [1, 4, 2], [1, 1, 1]]
        y = [0, 1, 0, 4]
        fitted = fit(x, y)
        z = StandardScaler().fit_transform(x)
        ref = PoissonRegressor(alpha=0.2, max_iter=500, tol=1e-8).fit(z, y).predict(z)
        np.testing.assert_allclose([predict(fitted, v) for v in x], ref)

    def test_unseen_fold(self):
        rows = [SimpleNamespace(key=i, fold=i % 3, missing=i % 2) for i in range(12)]
        x = {r.key: [r.key] for r in rows}
        a = crossfit(rows, x)
        for r in rows:
            if r.fold == 2:
                r.missing = 100
        b = crossfit(rows, x)
        for k in x:
            if k % 3 == 2:
                self.assertEqual(a[k], b[k])

    def test_no_later_read(self):
        first = ["a b", "a b c", "a b d"]
        changes = [{"sure": 41, "kind": "raw"}]

        def x(later, checks):
            return before(
                text_features(first + later, score.words, distance, changes, checks)
            )

        a = x(["a b c", "a b d"], [])
        self.assertEqual(a, x(["", "unrelated"], [{"sure": 0, "verdict": "reverted"}]))
        self.assertEqual(a, [2, 3, 2, 3, 0, 1, 1, 1, 59, 1, 0])

    def test_cost_order(self):
        rows = [SimpleNamespace(key=i) for i in [3, 2, 1]]
        chosen = select(rows, {1: 2, 2: 2, 3: 5}, 3, {1: 1, 2: 1, 3: 4})
        self.assertEqual([r.key for r in chosen], [1, 2])

    def test_no_reading_in_queue(self):
        rows = {
            "07": {"changes": [{"sure": 70}, {"sure": 83}]},
            "08": {"changes": []},
            "09": {"changes": [{"sure": 59}]},
            "10": {"changes": [{"sure": None}]},
        }
        with TemporaryDirectory() as d:
            p = Path(d) / "p004.json"
            p.write_text(json.dumps({"page": 4, "rows": rows}))
            self.assertEqual(eligible(read(Path(d)), 70), [(4, 9), (4, 7)])
            self.assertEqual(eligible(read(Path(d)), 60), [(4, 9)])
            p.write_text(json.dumps({"page": 5, "rows": rows}))
            with self.assertRaises(ValueError):
                list(read(Path(d)))


if __name__ == "__main__":
    unittest.main()
