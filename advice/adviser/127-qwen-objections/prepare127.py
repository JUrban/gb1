"""Project the existing machine readings onto independent row-review requests."""
from argparse import ArgumentParser
from collections import defaultdict, Counter
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("125-rivals", "110-qwen-argument")]
from read110 import ROOT, lock, check  # noqa: E402
import rivals125 as source  # noqa: E402


def row_card(rows, key, positions):
    p, line = key
    check(p not in source.c.a.RESERVED)
    context = []
    for i in range(-2, 3):
        value = rows.get((p, line + i))
        context.append(list(value.final) if value is not None else None)
    check(context[2] and positions == sorted(set(positions)))
    check(all(0 <= k < len(context[2]) for k in positions))
    return dict(rows=context, eligible=[i + 1 for i in positions])


def build():
    rows = source.inputs()
    targets = defaultdict(list)
    for p, r, i in source.agreements(rows):
        targets[p, r].append(i)
    keys = sorted(targets)
    cards = [row_card(rows, key, targets[key]) for key in keys]
    count = sum(len(c["eligible"]) for c in cards)
    check((len(rows), len(cards), count, len({p for p, _ in keys})) == (540, 396, 1198, 69))
    return cards, keys, rows


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    dest = opt.dest.resolve()
    check(not dest.is_relative_to(ROOT))
    cards, _, _ = build()
    print("Visible adjacent rows", sorted(Counter(
        sum(x is not None for x in card["rows"]) - 1 for card in cards).items()))
    print("Packet", lock(dest / "packet.json", cards, True))
