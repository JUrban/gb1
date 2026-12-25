"""Regression tests on a temporary patched script, real public references and synthetic predictions."""

import argparse
import contextlib
import io
import itertools
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path
from unittest.mock import patch

import numpy as np

from context_rows import build
from gap_replay import NAMES, distance, replay_page, summarize

HERE = Path(__file__).resolve().parent


def dummy():
    return {
        "cv": types.SimpleNamespace(fold=lambda k: [k]),
        "htr.data": types.SimpleNamespace(
            TEST_PAGES=[], DEV_PAGES=[], bernays_items=lambda **kwargs: []
        ),
        "autoalign": types.SimpleNamespace(line_logprobs=None, load_model=None),
        "editdistance": types.SimpleNamespace(eval=distance),
        "torch": types.SimpleNamespace(),
    }


def stress(repo):
    import re

    from alignfmt import line_text, load
    from htr.charset import normalize
    from texparse import parse

    cfg = json.loads((repo / "config/folds.json").read_text())
    blocks = {
        p: b for b in parse(str(repo / "PB-MathLog27-30.tex")) for p in b["pages"]
    }
    lines = {}
    for f in cfg["folds"][:2]:
        for p in f["pages"]:
            for i, a in load(p).items():
                if a["approx"] or not isinstance(a["spec"], list):
                    continue
                t = normalize(line_text(blocks[p], a["spec"]))
                if not t:
                    continue
                seen = set()
                kept = []
                for w in t.split():
                    c = re.sub(r"[^\wäöüß¤]", "", w.lower())
                    if re.search(r"[a-zäöüß]", c):
                        if c in seen:
                            continue
                        seen.add(c)
                    kept.append(w)
                h = " ".join(kept)
                lines[p, i] = {"text": t, "lm_text": h, "nbest": [{"text": h}]}
    assert len(lines) == 351
    return lines


def check_errors(repo, td):
    import cv
    import htr.decode

    original = repo / "scripts/cv_errors.py"
    modified = td / "scripts/cv_errors.py"
    modified.parent.mkdir()
    shutil.copyfile(original, modified)
    subprocess.run(
        ["git", "apply", "--no-index", str(HERE / "aligned-errors.patch")],
        cwd=td,
        check=True,
    )

    def run(file, lines):
        cv.arm_lines = lambda name: {0: ({}, lines)}
        with (
            patch.object(sys, "argv", [str(file), "fixture"]),
            patch.object(htr.decode, "lexicon_words", lambda *a: []),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            return runpy.run_path(str(file), run_name="__main__")

    def misses(out):
        return sum(n - c for c, n in out["byfreq"].values())

    rows = stress(repo)
    a = run(original, rows)
    b = run(modified, rows)
    assert a["tot2"]["all lines"][:2] == [58, 2154]
    assert b["tot2"]["all lines"][:2] == [58, 2154]
    assert (
        misses(a) == 0
        and misses(b) == 58
        and b["offered"]["no aligned hit in 20"] == 58
    )
    print(
        "Repeated-word deletion stress test, folds 0+1: 58 actual deletions, frequency table misses before 0, after 58."
    )
    toy = {
        (1, 0): {
            "text": "die formel die",
            "lm_text": "die formel",
            "nbest": [{"text": "die formel"}, {"text": "die formel die"}],
        },
        (1, 1): {"text": "beweis.", "lm_text": "beweis", "nbest": [{"text": "beweis"}]},
        (1, 2): {"text": "beweis", "lm_text": "", "nbest": []},
    }
    d = run(modified, toy)
    assert misses(d) == 2 and d["tot"] == 3 and d["offered"]["aligned hit in 20"] == 1
    seq = [x for n in range(5) for x in itertools.product("ab", repeat=n)]
    for x, y in itertools.product(seq, repeat=2):
        pairs = d["pairs"](x, y)
        assert [i for i, j in pairs if i is not None] == list(range(len(x)))
        assert [j for i, j in pairs if j is not None] == list(range(len(y)))
        assert sum(
            i is None or j is None or x[i] != y[j] for i, j in pairs
        ) == distance(x, y)
    print(
        "961 short sequence pairs match minimum edit counts. Position, alternative, punctuation and empty-reading checks pass."
    )


def check_replay():
    import htr.evaluate as E
    from htr.charset import STOI, VOCAB
    from htr.decode import Decoder, Lexicon

    class LM:
        def logp(self, w, ctx):
            return 0 if w == ("b" if ctx and ctx[-1] in ("b", "¤") else "a") else -6

    dec = Decoder(
        LM(),
        Lexicon(["a", "b"]),
        alpha=1,
        beta=0,
        beam=10,
        max_chars=2,
        final_space=False,
    )
    E._DEC = dec
    sample = [
        ("T", "b"),
        ("T", "b"),
        ("U", None),
        ("U", None),
        ("X", None),
        ("F", None),
        ("U", None),
        ("T", "a"),
        ("U", None),
        ("T", "b."),
        ("U", None),
        ("T", "b"),
    ]

    def frame():
        lp = np.full((1, VOCAB), -45.0)
        lp[0, STOI["a"]] = lp[0, STOI["b"]] = np.log(0.5)
        return lp

    lps = [frame() for _ in sample]
    blind = E._decode_page((lps, 20))
    rows = [
        {
            "page": 1,
            "line": i,
            "lp": lps[i],
            "spec": s,
            "text": t,
            "score": s == "T",
            "stored": blind[i][0]["text"],
        }
        for i, (s, t) in enumerate(sample)
    ]
    rr = replay_page(dec, rows)
    known = [t for s, t in sample]
    for i, r in enumerate(rr):
        for name, d in zip(NAMES[1:5], [0, 1, 3, 7]):
            reveal = [t if j < i - d else None for j, t in enumerate(known)]
            ind = E._decode_page((lps[: i + 1], 20, reveal))
            assert r["hyps"][name] == ind[-1][0]["text"]
        before = rows[i]["text"]
        rows[i]["text"] = "a" if before == "b" else "b"
        assert replay_page(dec, rows)[i]["hyps"] == r["hyps"]
        rows[i]["text"] = before
    assert rr[1]["hyps"]["known"] == "b" and rr[1]["hyps"]["hide1"] == "a"
    assert rr[6]["hyps"]["known_roles"] == "b"
    report = summarize([rr])
    assert report["tables"]["U known vs blind"]["changed"] > 0
    assert "errors_variant" not in report["tables"]["U known vs blind"]
    rows[0]["stored"] = "mismatch"
    try:
        replay_page(dec, rows)
    except ValueError as ex:
        assert "Baseline differs" in str(ex)
    else:
        raise AssertionError("accepted stale baseline")
    print(
        "48 known/hidden-context outputs match independent prefix decodes with gb1's decoder. Target changes cannot affect their own predictions. Stale baseline rejected."
    )


def calibration():
    from htr import calibrate as C

    ws = C.line_words(
        {"greedy": "die formel", "nbest": [{"text": "die formel die", "score": 0.0}]}
    )
    assert [w["greedy_at"] for w in ws] == [True, True, False]
    c = {"method": "logistic", "w": [0] * 6 + [1]}
    assert C.apply_cal(c, ws[-1]) > 0.7
    assert C.apply_cal(dict(c, greedy="aligned"), ws[-1]) == 0.5
    print("Old and aligned greedy features work with their saved calibration formats.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    repo = ap.parse_args().repo.resolve()
    sys.path.insert(0, str(repo / "src"))
    stats = build(repo)
    assert stats == json.loads((HERE / "context.json").read_text())
    print("Public context profile reproduced.")
    with tempfile.TemporaryDirectory() as td, patch.dict(sys.modules, dummy()):
        check_errors(repo, Path(td))
        check_replay()
        calibration()


if __name__ == "__main__":
    main()
