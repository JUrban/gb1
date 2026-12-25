"""Small exact checks for sum-product and the reader packet separation."""

import itertools
import json
import tempfile
from pathlib import Path

import numpy as np
from scipy.special import softmax

from lookahead import sequence
from reading_trial import make, measure_words, save, score


def test_chain():
    rng = np.random.default_rng(42)
    a = rng.normal(size=(4, 3))
    edge = rng.normal(size=(3, 3))
    left, right = sequence(a, edge)
    for n in range(1, 5):
        z = np.zeros((n, 3))
        for path in itertools.product(range(3), repeat=n):
            g = sum(a[i, t] for i, t in enumerate(path)) + sum(
                edge[u, v] for u, v in itertools.pairwise(path)
            )
            for i, t in enumerate(path):
                z[i, t] += np.exp(g)
        z /= z.sum(1, keepdims=True)
        assert np.allclose(z[-1], softmax(left[n - 1]))
        if n == 4:
            assert np.allclose(z, softmax(left + right, axis=1))
    print(
        "All hidden-word marginals and prefix scores agree with exhaustive enumeration."
    )


def test_packet(root):
    (root / "config").mkdir()
    fold = {"fold": 0, "pages": [1, 2, 3], "scored_lines": 12, "scored_tokens": 24}
    save(root / "config/folds.json", {"test_pages_excluded": [99], "folds": [fold]})
    save(root / "fold_0.json", {"pages": fold["pages"], "blind": True, "model": "mock"})
    for p in fold["pages"]:
        d = root / f"data/lines/p{p:03d}"
        d.mkdir(parents=True)
        rows = []
        for i in range(4):
            rows.append(
                {
                    "line": i,
                    "text": "hidden answer",
                    "greedy": "a",
                    "lm_text": "a",
                    "evidence": "hidden",
                    "nbest": [{"text": "a", "score": 0.0}],
                }
            )
            (d / f"l{i:02d}.png").write_bytes(bytes([p, i]))
        save(
            root / f"p{p:03d}.json",
            {
                "page": f"p{p:03d}",
                "model": "mock",
                "blind": True,
                "heldout": [1, 2, 3, 99],
                "lines": rows,
            },
        )
    from examples import export

    (root / "img").mkdir()
    obj = json.loads((root / "fold_0.json").read_text())
    obj["bank"] = "."
    save(root / "fold_0.json", obj)
    ex = {
        "id": "Hs973-212_p004_l01_w00",
        "page": 4,
        "line": 1,
        "k": 0,
        "tok": "fall",
        "logp_char": 0,
    }
    (root / "img" / (ex["id"] + ".png")).write_bytes(b"fixture")
    (root / "index.jsonl").write_text(json.dumps(ex))
    export(root, root, 0, root / "gallery")
    assert len(list((root / "gallery").glob("*.png"))) == 1
    ex["page"] = 2
    (root / "index.jsonl").write_text(json.dumps(ex))
    try:
        export(root, root, 0, root / "bad")
    except ValueError as err:
        assert "held-out" in str(err)
    else:
        raise AssertionError("invalid gallery")
    print("Training gallery sample accepted and held-out page rejected.")
    out = root / "out"
    key = make(root, root, 0, out, 3, 1)
    for name, row in key.items():
        for stage in ["before", "later", "revisit", "control"]:
            folder = out / stage / name
            assert "hidden" not in (folder / "input.json").read_text()
            for f in folder.glob("*.png"):
                pg, i = f.read_bytes()
                assert (pg != row["page"]) == (stage == "control")
                if stage == "later":
                    assert i > row["line"]
    answers = out / "a.json"
    save(answers, {k: {"text": "hidden answer", "evidence": ["demo"]} for k in key})
    result = score(out / "PRIVATE.json", answers)
    assert (
        result["errors_reader"] == 0
        and result["errors_baseline"] == 6
        and result["new_whole_lines"] == 3
        and result["alphabetic_tokens"]["outside_spellings_correct"] == 6
    )
    assert measure_words(
        ["a", "a", "b", "c"], ["a", "b"], ["a", "a,", "c", "x"], ["a b", "a b."]
    ) == {
        "gained_words": 2,
        "lost_words": 1,
        "outside_spellings_proposed": 2,
        "outside_spellings_correct": 1,
        "outside_spellings_available": 1,
    }
    save(answers, {})
    try:
        score(out / "PRIVATE.json", answers)
    except ValueError:
        pass
    else:
        raise AssertionError("partial response incorrectly accepted")
    print(
        "Fixture packets exclude gold fields, controls come from other pages, scoring rejects incomplete responses."
    )


if __name__ == "__main__":
    test_chain()
    with tempfile.TemporaryDirectory() as td:
        test_packet(Path(td))
