"""Replay the worker's H72 archive using our original host layout and ledger."""

import json
import random
import sys
from collections import Counter
from pathlib import Path

from transfer83 import ROOT

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "82-pivots"))
import packet82  # noqa: E402
import pivots82  # noqa: E402
import trace82  # noqa: E402

HERE = ROOT / "annotations/letter_check/p122_r286"


def load(stem):
    return json.loads((HERE / f"{stem}.json").read_text())


def run():
    rows, slots, labels = pivots82.evidence()
    base = trace82.trace(pivots82.mutate(rows, slots, ()))
    flagged = {
        s for s in labels if trace82.trace(pivots82.mutate(rows, slots, (s,))) != base
    }
    name = {s: f"r{int(s[:2])} {s[2]}" for s in labels}
    reference = {name[s]: c for s, c in labels.items()}
    assert reference == load("reference")["letters"]
    judgments = {"opus": {}, "sonnet": {}}
    for panel in "AB":
        key = load(f"key_{panel}")
        spec = load(f"spec_{panel}")
        expected = [p for batch, p in packet82.places() if panel in batch]
        # H72 explicitly serializes a null label for each question.
        assert spec["places"] == [dict(t, label=t.get("label")) for t in expected]
        assert spec["window"] == packet82.WINDOW
        assert spec["origin"] == [0, 0] and spec["page"] == "p122"
        seed = 820 + ord(panel)
        assert key["seed"] == seed
        judge_scores = load(f"score_{panel}")
        for judge, results in judgments.items():
            todo = sorted(
                (p for p in expected if p["use"] != "shown"),
                key=lambda p: (p["row"], p["role"]),
            )
            random.Random(f"{seed}:{judge}").shuffle(todo)
            coded = {
                str(i): [f"r{t['row']} {t['role']}", t.get("label")]
                for i, t in enumerate(todo, 1)
            }
            assert coded == key["judges"][judge]
            lines = (HERE / f"answers_{panel}_{judge}.tsv").read_text().splitlines()
            answers = {}
            for line in lines:
                number, letter, confidence, strokes = line.split("\t")
                i = str(int(number))
                assert i not in answers and letter in ("x", "y", "cannot tell")
                assert strokes.strip() and 0 <= int(confidence) <= 100
                answers[i] = (letter, int(confidence))
            assert set(answers) == set(coded)
            asked = {k: answers[i] for i, (k, c) in coded.items() if c is None}
            controls = [
                answers[i][0] == c for i, (k, c) in coded.items() if c is not None
            ]
            assert len(controls) == 8 and all(controls)
            assert len(asked) == 13 and not results.keys() & asked.keys()
            assert {k: v[0] for k, v in asked.items()} == judge_scores[judge]["asked"]
            assert judge_scores[judge]["counts"] == {
                "hidden controls": 8,
                "hidden controls: right": 8,
            }
            print(
                panel,
                judge,
                "controls",
                sum(controls),
                "asked",
                len(asked),
                "least confident",
                min((v[1], k) for k, v in asked.items()),
            )
            results.update(asked)
    for judge, results in judgments.items():
        assert set(results) == set(reference)
        counts = Counter(
            (s in flagged, results[name[s]][0] == labels[s]) for s in labels
        )
        print(
            judge,
            "match at flagged",
            counts[True, True],
            "of",
            len(flagged),
            "elsewhere",
            counts[False, True],
            "of",
            len(labels) - len(flagged),
        )
        assert counts == {(True, True): 20, (False, True): 6}
    for s in ("05e", "05h", "06d", "09c"):
        print(s, labels[s], *(d[name[s]] for d in judgments.values()))


if __name__ == "__main__":
    run()
