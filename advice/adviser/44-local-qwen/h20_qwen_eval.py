"""Reconcile both orders of the two Qwen set B conditions after replay."""
from argparse import ArgumentParser
import json
from pathlib import Path

from h20_packet import order
from h20_read import study
from h20_score import truth
from h20_summary import CLASSES
from outline_eval import sealed, quality


def evaluate(packet, out):
    items, usage = sealed(packet, out, study, 81, 320)
    labels, _ = truth()
    return dict(usage=usage, scores=quality(items, labels, order(labels), CLASSES))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
