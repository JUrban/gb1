"""Audit frozen readings for phrases that could be two presentations of the same writing."""

import argparse
import itertools
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

from reconstruct import ROOT, mapping

sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
from score1927 import row_text, words


def tokens(text):
    return words(re.sub(r"⟨[^⟩]*⟩", " ", text))


def repeated(a, b):
    # These are spans of scored words. Open words and formula marks have no letters.
    matches = SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()
    hits = [
        m for m in matches if m.size >= 2 and sum(map(len, a[m.a : m.a + m.size])) >= 9
    ]
    return max(hits, key=lambda m: m.size, default=None)


def audit(text, layout):
    risk = {tuple(pair["rows"]): pair["owned"] for pair in layout["pairs"]}
    hyp = {i: tokens(v) for i, v in text.items()}
    for i, j in itertools.combinations(sorted(text), 2):
        assigned = risk.get((i, j))
        if not assigned and j - i > 3:
            continue
        a, b = hyp[i], hyp[j]
        m = repeated(a, b)
        if not m:
            continue
        yield {
            "rows": [i, j],
            "owned": assigned,
            "starts": [m.a, m.b],
            "shared": m.size,
            "lengths": [len(a), len(b)],
            "entire": m.size == min(len(a), len(b)),
            "closed": all("⟨" not in text[k] and "¤" not in text[k] for k in (i, j)),
        }


def load_rows(folder, sub, group):
    pages = json.loads(Path(__file__).with_name("results.json").read_text())
    names = mapping()
    out = {}
    for p, s in pages.items():
        name = names[int(p)]
        if (group == "early") != (int(p) <= 11):
            continue
        js = json.loads((folder / sub / (name + ".json")).read_text())
        rows = {int(r["line"]): row_text(r) for r in js["lines"]}
        if list(rows) != list(range(s["rows"])) or len(rows) != len(js["lines"]):
            raise ValueError(f"rows disagree at {name}")
        out[int(p)] = (rows, list(audit(rows, s)))
    return out


def run(folder, sub, group):
    return {p: log for p, (_, log) in load_rows(folder, sub, group).items()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "frozen_run",
        type=Path,
        help="directory containing readings/ by photograph name",
    )
    ap.add_argument("--sub", default="readings")
    ap.add_argument("--group", choices=["early", "four"], required=True)
    opt = ap.parse_args()
    print(json.dumps(run(opt.frozen_run, opt.sub, opt.group), indent=2))
