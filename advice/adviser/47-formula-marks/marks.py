"""Synthetic numbered marks only. No packets, images, manuscripts or key."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import nullcontext
from unittest.mock import patch
import itertools
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts/ms1927"))
import formula_check as F

X, Y = "$a+b=c$", "$a+b=d$"


def apply(values):
    base = [dict(pg="P", row=3, k=i, text="¤", struck=False) for i in range(1, len(values)+1)]
    edits = [dict(row=3, op="formula" if text else "delete", where=str(i), text=text, cert=98)
             for i, text in enumerate(values, 1)]
    tokens, skipped = F.C.apply(base, edits, rows=[3], page="P")
    if skipped or [(t["k"], t["text"]) for t in tokens] != [(i, s) for i, s in enumerate(values, 1) if s]:
        raise ValueError("Address or content changed while applying the test")
    return tokens


def inspect(first, second):
    a, b = apply(first), apply(second)
    _, extra = F.compare(a, b, "P")
    expected = {i: (second[i-1] or None, v == second[i-1]) for i, v in enumerate(first, 1) if v}
    observed = {t["k"]: (t["second"]["text"], t["second"]["same"]) for t in a}
    wanted_extra = [w for v, w in zip(first, second, strict=True) if w and not v]
    if set(expected) != set(observed):
        raise ValueError("Lost first-reader position")
    return expected, observed, wanted_extra, [e["text"] for e in extra]


def census(n):
    rows = list(itertools.product(("", X, Y), repeat=n))
    counts = Counter()
    for a, b in itertools.product(rows, repeat=2):
        ideal, found, extras, kept = inspect(a, b)
        misplaced = sum(ideal[k][0] != found[k][0] for k in ideal)
        false = sum(not ideal[k][1] and found[k][1] for k in ideal)
        missed = sum(ideal[k][1] and not found[k][1] for k in ideal)
        no_deletes = "" not in a+b
        counts.update(row_pairs=1, first_formulas=len(ideal), second_text_changed=misplaced,
                      false_same=false, missed_same=missed,
                      rows_with_false_same=int(false > 0), rows_with_missed_same=int(missed > 0),
                      rows_with_different_extras=int(extras != kept), rows_without_deletions=int(no_deletes),
                      affected_without_deletions=int(no_deletes and bool(misplaced or extras != kept)))
    return counts


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", action="store_true", help="use the original within-row pairing")
    opt = parser.parse_args()
    with patch.object(F, "pair_by_mark", F.pair) if opt.legacy else nullcontext():
        print(json.dumps({n: census(n) for n in (1, 2, 3)}, indent=2))
