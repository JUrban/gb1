"""Evaluator only. Enumerate tied edit statistics without exposing words."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KITS = ROOT / "advice/adviser"
sys.path[:0] = [
    str(ROOT / "scripts/ms1927"),
    str(KITS / "22-selftraining"),
    str(KITS / "33-echoes"),
    str(KITS / "13-choices"),
]
import confidence as cf
from experiment import folds_data, keep, score
from ties import bounds, worker


def contribution(op, i, j):
    return (int(op == "="), int(op == "x"), int(op == "d"), int(op in ("d", "x")))


def assess(ref, hyp, infix=True):
    """Lower C27 upper. Optimise the sum directly rather than adding the marginal optima."""
    e, spans = bounds(ref, hyp, contribution, infix)
    matched, extra, _missing, gaps = spans
    if infix:
        err, s, t, v, lack = cf.path_of(ref, hyp)
        if e != err or e != score.infix(ref, hyp)[0]:
            raise ValueError("inconsistent word score")
        n = sum(bool(x) for x in v)
        x = sum(q is cf.EXTRA for q in v)
        if (
            n != matched[2]
            or x != extra[2]
            or x + lack + sum(q is False for q in v) != e
        ):
            raise ValueError("inconsistent secondary optimum")
        # Hold both boundaries fixed to separate internal ambiguity.
        fixed_e, fixed = bounds(ref, hyp[s:t], contribution, False)
        if fixed_e != e or x + lack != fixed[-1][-1]:
            raise ValueError("inconsistent window")
        stable = fixed[-1][0]
        middle = [n, x, lack, x + lack]
    else:
        stable = gaps[0]
        middle = [z[-1] for z in spans]
    if not gaps[0] <= stable <= middle[-1] <= gaps[2]:
        raise ValueError("invalid path range")
    return {
        "ref": len(ref),
        "errors": e,
        "fewest_gaps_in_chosen_window": stable,
        **{
            name: [z[0], m, z[2]]
            for name, z, m in zip(
                ["matched", "extra", "missing", "combined"], spans, middle, strict=True
            )
        },
    }


def total(rows):
    if not rows:
        raise ValueError("empty set")
    return {
        "units": len(rows),
        "variable_units": sum(r["combined"][0] != r["combined"][2] for r in rows),
        **{
            k: sum(r[k] for r in rows)
            for k in ["ref", "errors", "fewest_gaps_in_chosen_window"]
        },
        **{
            k: [sum(r[k][j] for r in rows) for j in range(3)]
            for k in ("matched", "extra", "missing", "combined")
        },
    }


def archive():
    samples = {}
    for _, rows in folds_data():
        for r, last, _ in rows:
            key = tuple(r["key"])
            if keep(key):
                if key in samples:
                    raise ValueError("duplicate")
                samples[key] = score.words(r["ref"]), score.words(last["strict"])
    if len(samples) != 532:
        raise ValueError("check archive")
    # Post hoc sensitivity to cutting the archive on every row boundary.
    pages = {}
    for (p, _), (ref, hyp) in sorted(samples.items()):
        r, h = pages.setdefault(p, ([], []))
        r.extend(ref)
        h.extend(hyp)
    return {
        prefix + mode: total(
            [assess(r, h, mode == "infix") for r, h in sample.values()]
        )
        for prefix, sample in [("", samples), ("page_", pages)]
        for mode in ["global", "infix"]
    }


def replay(run, sub):
    """Run only on the evaluator's private frozen 1927 data. No word output."""
    want = {12, 13, 14, 16, 20, 21}
    blocks = worker.load_blocks([run], sub, want)
    if {b for b, _, _ in blocks} != want or len(blocks) != len(want):
        raise ValueError("missing or duplicate block")
    return summarize_run([(b, r, h[run]) for b, r, h in blocks])


def summarize_run(blocks):
    results = {str(k): assess(r, h) for k, r, h in blocks}
    agg = total(list(results.values()))
    return {
        "blocks": results,
        "total": agg,
        "strict_majority_for_all": 2 * agg["combined"][0] > agg["errors"],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--private-run", choices=["C10_TL2"])
    p.add_argument(
        "--sub",
        choices=[
            "readings_corrected_layout_layers",
            "readings_corrected_layout_survive",
        ],
        default="readings_corrected_layout_layers",
    )
    a = p.parse_args()
    print(
        json.dumps(
            replay(a.private_run, a.sub) if a.private_run else archive(), indent=2
        )
    )
