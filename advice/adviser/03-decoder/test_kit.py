"""Run regression and fixture checks on temporary copies. Requires NumPy and git."""

import argparse
import contextlib
import importlib.util
import io
import itertools
import json
import math
import shutil
import subprocess
import sys
import tempfile
import types
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

import numpy as np

from check_replay import dist, verify
from profile_folds import analyze

HERE = Path(__file__).resolve().parent


def module(file, name):
    spec = importlib.util.spec_from_file_location(name, file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Flat:
    def logp(self, *args):
        return 0.0


def run_decoder(root):
    import htr.decode as old
    from htr.charset import ITOS, STOI, VOCAB

    new = module(root / "src/htr/decode.py", "temp_decoder")
    rng = np.random.default_rng(42)
    a, b = STOI["a"], STOI["b"]

    def read(m, lp, **opts):
        return m.Decoder(
            Flat(), m.Lexicon([]), oov_base=0.0, oov_char=0.0, beta=0.0, **opts
        ).decode(lp, nbest=1000)

    # Exact equality at old settings, including a nontrivial lexicon and finite pruning.
    class LM:
        def logp(self, w, ctx):
            return -1.0 if w == "a" else -2.5

    for i in range(24):
        x = rng.normal(size=(10, VOCAB)).astype(np.float32) * 3
        lp = x - np.logaddexp.reduce(x, axis=1, keepdims=True)

        def trial(m, i=i, lp=lp):
            return m.Decoder(
                LM(),
                m.Lexicon(["a", "bb", "abc"]),
                beam=12,
                lookahead=True,
                temp=[0.5, 0.6, 1.0][i % 3],
                final_space=False,
            ).decode(lp)

        assert trial(old) == trial(new)
    print("Default behaviour identical on 24 synthetic lines.")

    def power(x, t):
        z = x * t
        return z - np.logaddexp.reduce(z, axis=1, keepdims=True)

    tested = 0
    for tlen in range(1, 6):
        x = np.full((tlen, VOCAB), -100.0)
        x[:, [0, a, b]] = rng.normal(size=(tlen, 3)) * 1.6
        lp = power(x, 1.0)
        for t, g, s in itertools.product((0.5, 1.0), (0.5, 1.0), (0.5, 1.0)):
            fl = math.log(0.08)
            p, gate = power(lp, t), power(lp, g)
            exact = defaultdict(float)
            for path in itertools.product((0, a, b), repeat=tlen):
                st = ""
                for j, v in enumerate(path):
                    if v and (j == 0 or path[j - 1] != v):
                        if gate[j, v] <= fl:
                            break
                        st += ITOS[v]
                else:
                    exact[st] += math.exp(sum(p[j, v] for j, v in enumerate(path)))
            result = read(
                new,
                lp,
                beam=4096,
                char_floor=fl,
                max_chars=2,
                temp=t,
                gate_temp=g,
                outer_power=s,
            )
            got = {r["text"]: r["am"] for r in result}
            assert got.keys() == exact.keys()
            for word, mass in exact.items():
                assert abs(got[word] - s * math.log(mass)) < 1e-10
            tested += 1
    print("All", tested, "small CTC tests agree with exhaustive path sums.")
    x = np.full((4, VOCAB), -100.0)
    x[0, b] = x[1, 0] = 0
    x[2:, 0] = math.log(0.75)
    x[2:, a] = math.log(0.25)
    choices = [
        read(new, x, temp=t, outer_power=s, gate_temp=0.5, max_chars=2)[0]["text"]
        for t, s in [(0.5, 1.0), (1.0, 0.5)]
    ]
    assert choices == ["ba", "b"]
    print(
        "Same gate and LM, winner with frame power 0.5 =",
        choices[0],
        ", with post-sum power 0.5 =",
        choices[1],
    )


def run_tune(root):
    import htr

    class LP:
        def cpu(self):
            return self

        def numpy(self):
            return np.array([0.0])

    calls = []

    def estimate(model, imgs):
        calls.append(len(imgs))
        return [LP() for _ in imgs]

    def lines(p):
        return [
            {"line": i, "spec": s, "img": str(i), "text": t, "approx": a}
            for i, (s, t, a) in enumerate(
                [
                    ("X", None, False),
                    ("T", "nicth", False),
                    ("F", None, False),
                    ("U", None, False),
                    ("T", "a", True),
                    ("T", "b", False),
                ]
            )
        ]

    scheme = (None, False)

    class Pool:
        def __init__(self, n, initializer, initargs):
            assert initargs[-1] == scheme

        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def map(self, fn, items):
            assert [len(v[0]) for v in items] == [6]
            return [[[{"text": w}] for w in ["", "nicht", "", "", "a", "b"]]]

    mods = {
        "cv": types.SimpleNamespace(
            fold=lambda k: [104], sha=lambda s: s, code_sha=lambda: {"test": "1"}
        ),
        "autoalign": types.SimpleNamespace(
            line_logprobs=estimate,
            load_model=lambda p: None,
            scheme_of=lambda p: scheme,
        ),
        "editdistance": types.SimpleNamespace(eval=dist),
        "htr.evaluate": types.SimpleNamespace(_init=None, _decode_page=None),
        "htr.read_pages": types.SimpleNamespace(page_lines=lines),
    }
    with (
        patch.dict(sys.modules, mods),
        patch.object(htr, "evaluate", mods["htr.evaluate"], create=True),
        patch.object(sys, "path", list(sys.path)),
    ):
        m = module(root / "scripts/cv_tune.py", "temp_tune")
        m.ROOT = str(root)
        m.Pool = Pool
        for ck in ("X", "X", "Y"):
            rows, sc = m.fold_lps("_test", 0, override=ck)
            out = m.decode_fold(rows, "dummy", {}, 1, sc)
            assert [(r["line"], r["ref"], r["err"]) for r in out] == [
                (1, "nicth", 1),
                (5, "b", 0),
            ]
        assert calls == [6, 6]
    print(
        "Mocked replay passes all six rows to the decoder, scores two and refreshes the cache on model change."
    )


def run_fixture(root, repo):
    import alignfmt
    import texparse
    from htr.charset import normalize

    cfg = json.loads((repo / "config/folds.json").read_text())
    f = cfg["folds"][0]
    blocks = {
        p: b
        for b in texparse.parse(str(repo / "PB-MathLog27-30.tex"))
        for p in b["pages"]
    }
    rows = []
    for p in f["pages"]:
        lines = []
        for i, v in alignfmt.load(p).items():
            t = (
                normalize(alignfmt.line_text(blocks[p], v["spec"]))
                if isinstance(v["spec"], list)
                else None
            )
            lines.append(
                {
                    "line": i,
                    "text": t,
                    "approx": v["approx"],
                    "lm_text": "",
                    "nbest": [{"text": ""}],
                }
            )
            if t and not v["approx"]:
                rows.append(
                    {
                        "page": p,
                        "line": i,
                        "hyp": "",
                        "ref": t,
                        "n": len(t.split()),
                        "nc": len(t),
                        "err": len(t.split()),
                        "cerr": len(t),
                        "orc": len(t.split()),
                    }
                )
        (root / f"p{p:03d}.json").write_text(
            json.dumps(
                {
                    "page": f"p{p:03d}",
                    "blind": True,
                    "heldout": f["pages"] + cfg["test_pages_excluded"],
                    "lines": lines,
                }
            )
        )
    path = root / "tune.json"

    def save():
        path.write_text(
            json.dumps({"sets": {"config": {}}, "lines": {"config": {"0": rows}}})
        )

    save()
    with contextlib.redirect_stdout(io.StringIO()):
        stats = verify(repo, root, path, [0])
        assert stats["config"]["errors"] == 1076
        rows[0]["hyp"] = "extra"
        save()
        try:
            verify(repo, root, path, [0])
        except ValueError as ex:
            assert "mismatches" in str(ex)
        else:
            raise AssertionError("invalid replay accepted")
    d = analyze(repo, root, {0})["blind_donor_diagnostic"][0]
    assert (
        d["unseen_missed_by_20"] == 130
        and d["outside_own_20_found_in_chunk_first"] == 0
    )
    # Controlled, deliberately perfect fake donor readings on another line.
    for p in f["pages"]:
        file = root / f"p{p:03d}.json"
        data = json.loads(file.read_text())
        for row in data["lines"]:
            row["nbest"].append({"text": row["text"] or ""})
        file.write_text(json.dumps(data))
    d = analyze(repo, root, {0})["blind_donor_diagnostic"][0]
    assert (
        d["unseen_other_top20_hit"] == 130
        and d["in_own_20_found_in_chunk_best20"] == 29
    )
    print(
        "Synthetic fold 0 passes replay, rejects a changed hypothesis and recovers the 29 planted repeat opportunities."
    )


def run_rescore(root):
    mods = {
        "editdistance": types.SimpleNamespace(eval=dist),
        "htr.rescore": types.SimpleNamespace(rerank=lambda l, g, d: l["nbest"]),
    }
    with (
        patch.dict(sys.modules, mods),
        patch.object(sys, "path", list(sys.path)),
        patch.object(
            sys, "argv", ["cv_rescore.py", "test", "--folds", "0,1", "--n", "20"]
        ),
    ):
        m = module(root / "scripts/cv_rescore.py", "temp_rescore")
        m.ROOT = str(root)
        (root / "config").mkdir()
        folder = root / "data/cv/test"
        folder.mkdir(parents=True)
        (root / "config/folds.json").write_text(
            json.dumps(
                {
                    "folds": [
                        {
                            "fold": k,
                            "pages": [k + 1],
                            "scored_tokens": 1,
                            "scored_lines": 1,
                        }
                        for k in range(2)
                    ]
                }
            )
        )

        def store(p, bad=False):
            name = f"p{p:03d}"
            nb = [{"text": "a", "llm": 1.0}, {"text": "b", "llm": 0.0}]
            if bad:
                del nb[-1]["llm"]
            (folder / f"{name}.json").write_text(
                json.dumps(
                    {
                        "page": name,
                        "blind": True,
                        "lines": [{"spec": "T", "line": 0, "text": "a", "nbest": nb}],
                    }
                )
            )

        def expect(text):
            try:
                m.main()
            except SystemExit as exc:
                assert text in str(exc)
            else:
                raise AssertionError(text)

        store(1)
        expect("missing reading")
        store(2, True)
        expect("incomplete scores")
        store(2)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            m.main()
        assert "groups: 2 (folds)" in out.getvalue()
    print(
        "Mocked nested scoring rejects missing files and incomplete LLM scores, accepts the two complete groups."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    repo = parser.parse_args().repo.resolve()
    sys.path.insert(0, str(repo / "src"))
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        for f in ["scripts/cv_tune.py", "src/htr/decode.py", "scripts/cv_rescore.py"]:
            (root / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(repo / f, root / f)
        subprocess.run(
            [
                "git",
                "apply",
                "--no-index",
                str(HERE / "cv-parity.patch"),
                str(HERE / "ctc-powers.patch"),
                str(HERE / "rescore-coverage.patch"),
            ],
            cwd=root,
            check=True,
        )
        run_decoder(root)
        run_tune(root)
        run_fixture(root, repo)
        run_rescore(root)


if __name__ == "__main__":
    main()
