"""Rebuild both pages of the worked example from original development scans."""

import argparse
import sys
from pathlib import Path

import numpy as np

from cases55 import HERE

sys.path.insert(0, str(HERE.parent / "32-avoidance"))
from inventory import manifest, page


def check(path):
    counts = {}
    with np.load(path, allow_pickle=False) as saved:
        keys, x = saved["keys"], saved["x"]
    for rec in manifest():
        p = rec["page"]
        if p not in (41, 42):
            continue
        _, items, _ = page(rec)
        addresses, descriptors = zip(*items, strict=True)
        idx = keys[:, 0] == p
        for original, new in (
            (keys[idx], np.asarray(addresses)),
            (x[idx], np.stack(descriptors)),
        ):
            if (
                original.dtype != new.dtype
                or original.shape != new.shape
                or original.tobytes() != new.tobytes()
            ):
                raise ValueError(f"rebuild differs on {p}")
        counts[p] = len(items)
    if set(counts) != {41, 42} or sum(counts.values()) != 1074:
        raise ValueError("unexpected coverage")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("inventory", type=Path)
    print(check(parser.parse_args().inventory))
