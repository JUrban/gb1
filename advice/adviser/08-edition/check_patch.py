"""Regression test for the optional patch on the public edition with an import-only data fixture."""

import argparse
import csv
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from types import ModuleType
from unittest.mock import patch


def load_machine(path):
    spec = importlib.util.spec_from_file_location("machine_for_check", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m._CACHE["tc"] = {}
    m._CACHE["review"] = ({}, None)
    return m


def entry(tokens):
    return {
        "line": 5,
        "corrected": {
            "words": [{"tok": t, "cat": "image ?", "p": pr} for t, pr in tokens]
        },
    }


def run(root):
    sys.path.insert(0, str(root / "src"))
    # No dataset instantiated or cropped. Supply only the two import-time attributes
    # needed from torch-backed htr.data and the unused Ruess lookup.
    data = ModuleType("htr.data")
    data.DEV_PAGES = []
    data.TEST_PAGES = []
    lexicon = ModuleType("edition.lexicon")
    lexicon.ruess_ref = None
    sys.modules.update({"htr.data": data, "edition.lexicon": lexicon})
    source = Path("src/edition/machine.py")
    old = load_machine(root / source)
    with tempfile.TemporaryDirectory() as d:
        dst = Path(d) / source
        dst.parent.mkdir(parents=True)
        shutil.copyfile(root / source, dst)
        subprocess.run(
            [
                "git",
                "apply",
                "--no-index",
                str(Path(__file__).with_name("formula-counts.patch").resolve()),
            ],
            cwd=d,
            check=True,
        )
        new = load_machine(dst)
    for t in ("¤", "¤.", "¤,", "„¤“", "(„¤,", "¤.)", ","):
        assert new.proposal(entry([(t, 0.32)])) is None, t
    for t in ("¤-dinge", "¤falsch", "x", "1", "mit?"):
        assert new.proposal(entry([(t, 0.32)]))["n_words"] == 1, t
    sample = entry([("mit", 0.32), ("¤.", 0.32), ("wort", 0.95)])
    assert old.proposal(sample)["n_words"] == 3
    r = new.proposal(sample)
    assert r["n_words"] == 2 and r["classes"] == {"L": 1, "H": 1}
    assert abs(r["mean_p"] - 0.635) < 1e-8 and "¤" not in r["alts"]
    assert r["for_mt"] == old.proposal(sample)["for_mt"]
    with patch.object(new, "load_page", return_value=({5: sample}, "fixture")):
        page = new.page_report(48, {5: "U"})
        assert len([s for s in page["g"] if s.startswith("| l05 |")]) == 2
        assert "¤" in page["e"][0]
    # Replay every text token with fixture grades. Counts and unchanged output do not
    # require the original per-token probabilities, which are not in the TSV.
    before = after = rows = 0
    affected = Counter()
    with (root / "transcription/machine_readings.tsv").open() as f:
        for record in csv.DictReader(f, delimiter="\t"):
            tokens = []
            for w in record["proposal"].split():
                m = re.fullmatch(r"\[(.*)\?\]", w)
                tokens.append((m[1], 0.32) if m else (w, 0.79))
            row = entry(tokens)
            a, b = old.proposal(row), new.proposal(row)
            assert a and b and a["text"] == b["text"] and a["for_mt"] == b["for_mt"], (
                record["id"]
            )
            assert a["n_words"] == sum(
                map(int, re.findall(r":(\d+)", record["classes"]))
            ), record["id"]
            before += a["n_words"]
            after += b["n_words"]
            rows += 1
            if a["n_words"] != b["n_words"]:
                affected[record["id"]] = a["n_words"] - b["n_words"]
    assert (rows, before, after, len(affected)) == (597, 3308, 3264, 40)
    print(
        f"{rows} public rows, {before} -> {after} counted tokens, {len(affected)} affected rows"
    )
    print(
        "Mock probabilities, same proposal and MT text before and after. Synthetic alternatives, table and mean checks passed."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    run(parser.parse_args().repo.resolve())
