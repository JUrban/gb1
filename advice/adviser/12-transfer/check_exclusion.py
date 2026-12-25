"""Apply the optional patch to fresh temporary sources, test with invented sentinel tokens."""

import contextlib
import io
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from exposure import sampler


def make_fixture(repo, base):
    files = ["src/htr/train.py", "src/htr/synth.py", "src/lm/build.py"]
    for name in files:
        target = base / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repo / name, target)
    optional = Path(__file__).resolve().with_name("exclude-1927.patch")
    subprocess.run(["git", "apply", str(optional)], cwd=base, check=True)
    for name in files:
        compile((base / name).read_text(), name, "exec")
    folder = base / "data/lm"
    folder.mkdir(parents=True)
    # A two-page block sharing even one held-out page must disappear altogether.
    records = [
        {"pages": [1], "text": "ein anker da."},
        {"pages": [2, 30], "text": "zeilensperre hier."},
    ]
    (folder / "bernays_2930.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in records)
    )
    (base / "data/ext/freq").mkdir(parents=True)
    (base / "data/ext/freq/de_full.txt").write_text("ein 1\n")
    (base / "extra").mkdir()
    (base / "extra/source.txt").write_text("nebenwort nebenwort.")
    return folder


def inspect_bank(base, folder, exclude):
    fn = sampler(base / "src/htr/synth.py", folder, deny=exclude)
    mod = fn.__globals__
    expected = [["ein", "anker", "da."]]
    if not exclude:
        expected.append(["zielprobe", "da."])
    assert fn([30], exclude_1927=exclude) == expected

    # Intercept the iterable at the boundary where real sampling would need images.
    class Captured(Exception):
        pass

    def capture(bank, sequences, *a, **kw):
        assert sequences == expected
        raise Captured

    mod["torch"].utils.data.get_worker_info = lambda: None
    modules = {"htr.data": SimpleNamespace(collate=None)}
    values = {"SynthLines": lambda **kw: object(), "BankLines": capture}
    with patch.dict(sys.modules, modules), patch.dict(mod, values):
        batch = mod["SynthBatches"](bank="fixture", heldout=(30,), exclude_1927=exclude)
        try:
            next(iter(batch))
        except Captured:
            return
        raise AssertionError("bank was skipped")


def inspect_lm(base, exclude, weights=None):
    from lm.ngram import KN, Mix

    # Stand in for the two page constants in htr.data. All builder and LM code is real.
    with patch.dict(
        sys.modules, {"htr.data": SimpleNamespace(DEV_PAGES=[30], TEST_PAGES=[])}
    ):
        main = runpy.run_path(str(base / "src/lm/build.py"))["main"]
    main.__globals__["ROOT"] = str(base)
    out = base / ("lm" + str(exclude) + str(bool(weights)))
    params = ["build.py", "--out", str(out), "--more", "other:extra"]
    if exclude:
        params.append("--exclude-1927")
    if weights:
        params.extend(["--weights-from", str(weights)])
    with patch.object(sys, "argv", params), contextlib.redirect_stdout(io.StringIO()):
        main()
    info = json.loads((out / "info.json").read_text())
    lex = json.loads((out / "lexicon.json").read_text())
    assert info["exclude_1927"] == exclude and info["heldout"] == [30]
    assert "zeilensperre" not in lex and lex["anker"] == ["b2930"]
    assert lex["nebenwort"] == ["other"]
    assert lex.get("zielprobe") == (None if exclude else ["b1927"])
    # Only read the file created above by this test in its own temporary directory.
    mix = Mix.load(out / "lm.pkl")
    expected = [["ein", "anker", "da", "."]] + (
        [] if exclude else [["zielprobe", "da", "."]]
    )
    assert mix.models[0].c == KN(3).train(expected).c
    return out / "info.json"


def check(repo):
    sys.path.insert(0, str(repo / "src"))
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        folder = make_fixture(repo, base)
        inspect_bank(base, folder, True)
        frozen = inspect_lm(base, True)
        inspect_lm(base, True, frozen)
        print("No target file available. Excluded bank, tuned LM, fixed-weight LM OK.")
        (folder / "bernays_1927.txt").write_text("zielprobe da.\n")
        for exclude in [False, True]:
            inspect_bank(base, folder, exclude)
            info = inspect_lm(base, exclude)
            inspect_lm(base, exclude, info)
        print(
            "Sentinel included by default and absent on request from bank templates, lexical sources and all domain counts."
        )


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
