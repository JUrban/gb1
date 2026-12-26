"""Count each archived alphabetic word once, never crossing a gap in the archive."""

import json
import sys
from collections import Counter
from itertools import groupby

import numpy as np

from geometry71 import folds, plain, predict
from learn71 import choose, fit, samples
from score71 import KNOWN, distance, key, lexical, material


def runs(addresses):
    # Break at page changes, absent rows and rows with no keyed alphabetic words.
    for _, group in groupby(
        enumerate(sorted(addresses)), lambda v: (v[1][0], v[1][1] - v[0])
    ):
        yield [address for _, address in group]


def apply(seq, paths):
    out = []
    used = set()
    for i, row in enumerate(seq):
        if i in paths:
            if i in used:
                raise ValueError("two nontrivial moves consume the same row")
            used.update([i, i + 1])
            out.extend(seq[i + s][j] for s, j in paths[i])
        elif i not in used:
            out.extend(row)
    assert Counter(out) == Counter(w for row in seq for w in row)
    return out


def replay(data, *, replace_panel=None, observe=None):
    blocks, panel, refs = material()
    if replace_panel is not None:
        panel = replace_panel(panel, refs)
    rows = list(samples(data))
    idx = {(e.page, e.line): e for e in rows}
    test = {p: f for p, f in folds().items() if p not in KNOWN}
    keys = {p: key(p, blocks[p]) for p in test}
    eligible = {(p, i) for p, i in panel if p in test and i in keys[p]}
    models = {
        (f, h): fit([e for e in rows if e.fold != f], h)
        for f in set(test.values())
        for h in (False, True)
    }
    result = Counter()
    changes = {}
    for run in runs(eligible):
        result.update(runs=1, rows=len(run))
        f = test[run[0][0]]
        key_words = [
            (ix, w)
            for p, i in run
            for ix, w in zip(
                keys[p][i][0], lexical(refs[panel[p, i].address]), strict=True
            )
        ]
        assert len({ix for ix, _ in key_words}) == len(key_words)
        ref = [w for _, w in sorted(key_words)]
        result.update(words=len(ref))
        tag = f"{run[0][0]}.{run[0][1]:02}-{run[-1][1]:02}"
        for arm in ("first", "text", "final"):
            seq = [lexical(getattr(panel[address], arm)) for address in run]
            base = distance(ref, apply(seq, {}))
            result[arm + "_physical"] += base
            for method in ("fixed", "x", "xy"):
                paths = {}
                for j, address in enumerate(run[:-1]):
                    profile = idx[address].profile
                    n, m = len(seq[j]), len(seq[j + 1])
                    if method == "fixed":
                        mass = (
                            (profile[0].mass, profile[1].mass, profile[2])
                            if profile
                            else None
                        )
                        order = predict(mass, n, m)
                    else:
                        height = method == "xy"
                        order = choose(models[f, height], profile, n, m, height)
                    if order != plain(n, m):
                        paths[j] = order
                new = distance(ref, apply(seq, paths))
                result[arm + "_" + method] += new
                if observe is not None:
                    observe(run[0][0], arm, method, bool(paths), base, new)
                if paths and arm == "final":
                    changes.setdefault(tag, {})[method] = [base, new]
    return {
        "counts": result,
        "final_moves": changes,
        "pages": len({p for p, i in eligible}),
    }


if __name__ == "__main__":
    with np.load(sys.argv[1], allow_pickle=False) as archive:
        print(json.dumps(replay(archive), indent=2, sort_keys=True))
