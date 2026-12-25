"""Exploratory. Remove frequent spelling families from fitting and scoring together."""

import argparse
import json
from pathlib import Path

import numpy as np

from endings41 import compare, folds_of, menu, summarize
from marks41 import pairs


def run(cache):
    with np.load(cache) as a:
        keys, names, x = a["keys"].tolist(), a["names"].tolist(), a["x"]
    pages = [q[0] for q in keys]
    folds = folds_of(pages)
    ind = menu(names, keys)
    out = {}
    for letter, omit in [
        ("n", ("formel",)),
        ("n", ("formel", "regel")),
        ("e", ("ein",)),
        ("s", ("eine", "das")),
        ("r", ("eine", "diese")),
    ]:
        group = [p for p in pairs(names, letter) if not p[0].endswith(omit)]
        out[letter + "_without_" + "_".join(omit)] = summarize(
            [compare(group, p, ind, pages, folds, x) for p in group]
        )
    return out


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("cache", type=Path)
    print(json.dumps(run(args.parse_args().cache), indent=2))
