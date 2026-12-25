"""Small exhaustive matches and a synthetic three-page pipeline run."""

import contextlib
import io
import json
import random
import sys
import tempfile
import unittest
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import trace_links as t


def brute(ref, hyp, mask):
    for length in range(min(len(ref), len(hyp)), -1, -1):
        possible = set(combinations(ref, length))
        contributions = [
            sum(mask[j] for j in indices)
            for indices in combinations(range(len(hyp)), length)
            if tuple(hyp[j] for j in indices) in possible
        ]
        if contributions:
            return length, min(contributions), max(contributions)


def put(file, value):
    file.parent.mkdir(exist_ok=True, parents=True)
    file.write_text(json.dumps(value))


class Links(unittest.TestCase):
    def test_bounds(self):
        r = random.Random(606)
        for _ in range(250):
            a, b = [r.choices("abc", k=r.randrange(8)) for _ in range(2)]
            mask = r.choices([True, False], k=len(b))
            self.assertEqual(t.support(a, b, mask), brute(a, b, mask))
        self.assertEqual(t.support("das", "dasdas", [0, 0, 0, 1, 1, 1]), (3, 0, 3))

    def test_not_just_removal(self):
        # The unique best path uses 2 marked positions but deletion loses only 1 match.
        a, b, flags = "abc", "bcabc", [0, 0, 1, 1, 0]
        self.assertEqual(t.support(a, b, flags), (3, 2, 2))
        self.assertEqual(t.score.not_found(a, "bcc"), 1)

    def test_run(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            man = ["IMG_1095_R", "IMG_1096_L", "IMG_1097_R"]
            put(root / "pages.json", [{"name": k} for k in man])
            texts = [["zwei", "vier", "rest"], ["eins fünf"], ["drei ¤", "seite"]]
            sub = "readings_corrected"
            donor = root / "donor"
            baseline = root / "base"
            for j, (name, p, strings) in enumerate(
                zip(man, (11, 12, 15), texts, strict=True), 1
            ):
                lines = [{"line": i, "lm_text": s} for i, s in enumerate(strings)]
                put(root / sub / (name + ".json"), {"lines": lines})
                for folder in (donor, baseline):
                    marks = []
                    rows = []
                    if p in (12, 11):
                        marks = [
                            {
                                "row": 0,
                                "after_word": 1,
                                "from_page": ("11" if p == 12 else "15"),
                                "sure": "sure",
                            }
                        ]
                    if p == 11 and folder == donor:
                        rows = [
                            {
                                "row": 0,
                                "role": "insertion",
                                "target": {"page": "12"},
                                "continues": [1],
                                "sure": "sure",
                            }
                        ]
                    if p == 15:
                        rows = [
                            {
                                "row": 0,
                                "role": "insertion",
                                "target": {"page": "11"},
                                "sure": "sure",
                            }
                        ]
                    put(
                        folder / "answers" / f"p{j:03d}.json",
                        {"rows": rows, "marks": marks, "page_number": str(p)},
                    )
            g = root / "training.jsonl"
            put(g, {"page": man[0], "line": 0})
            ref = root / "ref.json"
            put(
                ref,
                [
                    {"page": 12, "text": "eins zwei drei vier fünf" + " null" * 396},
                    {"page": 13, "text": "leer"},
                ],
            )
            args = SimpleNamespace(
                run=root, sub=sub, to=None, pages=None, only=None, out=baseline
            )
            with contextlib.redirect_stdout(io.StringIO()):
                t.lp.apply(args)
            buf = io.StringIO()
            args = [
                "trace_links.py",
                str(root),
                str(baseline),
                "--donor",
                str(donor),
                "--chain",
                str(g),
                "--reference",
                str(ref),
                "--verify",
                str(root / (sub + "_layout_layers")),
            ]
            with contextlib.redirect_stdout(buf), patch.object(sys, "argv", args):
                t.main()
            out = json.loads(buf.getvalue())
            self.assertEqual(out["as_recorded"]["matched_files"], 3)
            self.assertEqual(out["as_recorded"]["block12"]["score"], [399, 399])
            b = out["add_11_to_12"]["block12"]
            self.assertEqual(b["score"], [396, 396])
            self.assertEqual(b["groups"]["page_11"]["hits"], [2, 2])
            self.assertEqual(b["groups"]["page_15"]["input"], 1)
            self.assertEqual(b["groups"]["X1p"]["without"], [397, 397])
            put(baseline / "made_from.json", {"rows": {man[0]: "different"}})
            with self.assertRaisesRegex(ValueError, "stale"):
                t.pages_from(root, baseline, sub)

    def test_unsure_target(self):
        source = {
            "name": "IMG_1095_R",
            "lines": [{"line": 0, "lm_text": "b"}],
            "number": "11",
            "marks": [],
            "order": None,
            "rows": [{"row": 0, "target": {"page": "12"}, "role": "insertion"}],
        }
        dest = {
            "name": "IMG_1096_L",
            "lines": [{"line": 8, "lm_text": "a c"}],
            "number": "12",
            "marks": [],
            "order": None,
            "rows": [],
            "review_marks": [
                {"row": 8, "after_word": 1, "from_page": "11", "sure": "unsure"}
            ],
        }
        pages = [source, dest]

        def result(p):
            x, o, _n = t.trace(p)
            return "".join(o[k] for k in x[dest["name"]][8])

        self.assertEqual(result(pages), "acb")
        self.assertEqual(result(t.review_target(pages)), "abc")
        self.assertEqual(result(pages), "acb")

    def test_protect_positions(self):
        data = [
            {
                "name": "one",
                "number": "1",
                "lines": [
                    {"line": 0, "lm_text": "das das"},
                    {"line": 1, "lm_text": "wert"},
                ],
                "rows": [
                    {
                        "row": 0,
                        "words": [2],
                        "role": "piece",
                        "target": {"row": 1, "after_word": 1},
                    },
                    {"row": 1, "struck": [1]},
                ],
                "marks": [],
                "order": [1, 0],
            }
        ]
        view, _, _ = t.trace(data, True)
        self.assertEqual(list(view["one"]), [1, 0])
        self.assertEqual(view["one"][1], [("one", 0, 2)])
        data[0]["rows"][0]["words"] = [2, 2]
        try:
            view, _, _ = t.trace(data)
        except ValueError as e:
            self.assertRegex(str(e), "duplicated")
        else:
            self.assertEqual(view["one"][1].count(("one", 0, 2)), 1)


if __name__ == "__main__":
    unittest.main()
