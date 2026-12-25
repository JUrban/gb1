"""Standard library plus NumPy. Run python -m unittest -v test_search."""

import itertools
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from search_audit import audit, ctc, inspect, oracle


class Tests(unittest.TestCase):
    def test_ctc(self):
        # Exhaustive sums over all alignments, including repeated labels.
        rng = np.random.default_rng(42)
        for t in (1, 2, 3, 4, 5):
            prob = rng.dirichlet([1.0, 1.0, 1.0], size=t)
            target_list = [x for n in range(4) for x in itertools.product((1, 2), repeat=n)]
            for k, thresh in [(1, 0.01), (2, 0.4), (1, 0.5), (2, 0.00001)]:
                sums = {x: np.zeros(2) for x in target_list}
                for path in itertools.product(range(3), repeat=t):
                    ok = True
                    ids = []
                    p = 1
                    for i, c in enumerate(path):
                        p *= prob[i, c]
                        if c and (i == 0 or path[i - 1] != c):
                            ids.append(c)
                            if prob[i, c] <= thresh or (prob[i, 1:] > prob[i, c]).sum() >= k:
                                ok = False
                    if tuple(ids) in sums:
                        sums[tuple(ids)] += np.array([p, p * ok])
                for x in target_list:
                    np.testing.assert_allclose(
                        np.exp(ctc(np.log(prob), x, k, thresh)), sums[x], atol=1e-12
                    )

    def test_recombine(self):
        ref = ["a", "und", "b", "oder", "c"]
        paths = [s.split() for s in ["a und y oder z", "x und b oder z", "x und y oder c"]]
        self.assertEqual(oracle(ref, paths), (2, 2, 0))
        self.assertEqual(oracle(["a", "b"], [["a", "c"], ["x", "b"]]), (1, 1, 1))
        self.assertEqual(oracle(["a", "b"], [[], ["x", "b"]]), (2, 1, 1))
        self.assertEqual(oracle(["a", "¤", "b"], [["a", "¤", "c"], ["x", "¤", "b"]]), (1, 1, 1))

    def test_gate(self):
        lp = np.log([[0.01, 0.95, 0.04]])
        rep = inspect(
            lp, lambda s: [{"a": 1, "b": 2}[w] for w in s], ["b"], ["a"], [["a"]], 1, 0.001
        )
        self.assertTrue(rep["ref_feasible"])
        self.assertFalse(rep["gates_allow_ref"])
        self.assertLess(rep["changes"][0]["ctc_delta"], 0)
        json.dumps(rep, allow_nan=False)

    def test_files(self):
        with TemporaryDirectory() as d:
            obj = {
                "page": "p030",
                "blind": True,
                "heldout": [30],
                "lines": [
                    {
                        "spec": "T",
                        "approx": False,
                        "line": 2,
                        "text": "a und b",
                        "lm_text": "a und c",
                        "nbest": [{"text": "a und c"}, {"text": "x und b"}],
                    },
                    {"spec": "T", "approx": True, "line": 3, "text": "other"},
                ],
            }
            f = Path(d) / "p030.json"
            f.write_text(json.dumps(obj))
            args = SimpleNamespace(model=None, readings=d, other=d, pages="30")
            res = audit(args)
            self.assertEqual(res["counts"]["tokens"], 3)
            self.assertEqual(res["wer"]["pool_anchor_oracle"], 0.0)
            self.assertEqual(res["wer"]["list_oracle"], 0.33333)
            obj["blind"] = False
            f.write_text(json.dumps(obj))
            with self.assertRaises(ValueError):
                audit(args)


if __name__ == "__main__":
    unittest.main()
