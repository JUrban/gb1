"""Evaluator only. Run after the readers have finished. No pictures or new readings."""

import argparse
import json
import sys
from pathlib import Path

from echoes import load_rows, words
from order_cost import bounds

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
from score1927 import infix, not_found

MODES = ("original", "text", "overlap", "order20")


def sequence(p, rows, log, mode):
    order = sorted(rows)
    if mode == "order20" and p == 20:
        order = [i for i in order if i not in (2, 4)]
        k = order.index(5) + 1
        order[k:k] = [4, 2]
    skip = set()
    if mode in ("text", "overlap"):
        # Hypothetical deletion only. Count gains, losses and words not found separately.
        for pair in log:
            if not pair["entire"] or (mode == "overlap" and pair["owned"] is None):
                continue
            i, j = pair["rows"]
            x, y = pair["lengths"]
            skip.add(i if x < y else j)
    return [w for i in order if i not in skip for w in words(rows[i])]


def evaluate(data, key, early, layout=None):
    blocks = {r["page"]: words(r["text"]) for r in key}
    if early:
        win = {
            1: [1],
            2: [2],
            3: [3],
            4: [4, 5],
            6: [6],
            7: [7],
            8: [8],
            9: [9],
            10: [10, 11],
        }
        # def872a removes two heading tokens in block 1 or 20, respectively.
        targets = (2207, 2209)
    else:
        win = {p: [p] for p in (13, 20, 21, 90)}
        targets = (573, 575)
    if sum(len(blocks[k]) for k in win) not in targets:
        raise ValueError("different key, check the frozen reference and page map")
    out = {}
    for k, pages in win.items():
        ref = blocks[k]
        scores = {}
        for mode in MODES:
            if mode == "order20" and k != 20:
                continue
            hyp = [w for p in pages for w in sequence(p, *data[p], mode)]
            scores[mode] = [len(hyp), infix(ref, hyp)[0], not_found(ref, hyp)]
        out[k] = {"n": len(ref), "scores": scores}
        if layout is not None:
            detail = {
                p: {
                    "tokens": {i: words(t) for i, t in data[p][0].items()},
                    "pairs": [d["rows"] for d in layout[str(p)]["pairs"]],
                }
                for p in pages
            }
            tests = bounds(ref, detail, pages)
            if tests["in_order"] != scores["original"][1:]:
                raise ValueError("baseline disagrees with scorer")
            out[k]["bounds"] = tests
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("frozen_run", type=Path)
    ap.add_argument(
        "reference", type=Path, help="existing reference.json, evaluator only"
    )
    ap.add_argument("--sub", default="readings")
    ap.add_argument("--group", choices=["early", "four"], required=True)
    opt = ap.parse_args()
    data = load_rows(opt.frozen_run, opt.sub, opt.group)
    key = json.loads(opt.reference.read_text())
    print(
        json.dumps(
            evaluate(
                data,
                key,
                opt.group == "early",
                json.loads(Path(__file__).with_name("results.json").read_text()),
            ),
            indent=2,
        )
    )
