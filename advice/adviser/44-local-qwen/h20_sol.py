"""Rebind Sol's set B answers to the original public item locations."""
from argparse import ArgumentParser
from pathlib import Path

from h19_sol import remap, export
from h20_packet import FOLDERS, REV, order, resources

MAP = "ba72edd9868ca5c7e2751ad02b478823cb9c327e6868d7b3199e1d47c39cc81f"


def restore(root, digest, out):
    answers = remap(root, digest, MAP, REV, FOLDERS, order(resources()))
    roster = {f: [f"{i:02}" for i in range(1, count+1)] for f, count in FOLDERS.items()}
    return export(answers, out, roster)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--digest", required=True)
    p.add_argument("--out", type=Path, required=True)
    print("Combined digest", restore(**vars(p.parse_args())))
