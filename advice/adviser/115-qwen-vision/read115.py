"""Repeat native images with an explicit positive instruction and ten missing-image controls."""
from argparse import ArgumentParser
import os
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "109-qwen-signs"))
import read109 as prior  # noqa: E402

PACKET = "9bc2a125724f3543b37a9e91a37dc140956024d4fcac86482193592396df16ea"
ADD = " If you can see an image, set image to seen even when the letter or its neighbours are unclear."


def jobs(cards):
    representatives = {}
    for i, card in enumerate(cards):
        representatives.setdefault(card["letter"], i)
    prior.check(len(cards) == 101 and len(representatives) == 10)
    order = [(i, 1) for i in range(len(cards))]
    order += [(i, 0) for i in representatives.values()]
    random.Random(1151927).shuffle(order)

    def get(job):
        i, image = job
        req = prior.request(cards[i], 1)
        req["system"] += ADD
        if not image:
            req["images"] = []
        return req

    return order, get


def run(dest, mode):
    prior.check(prior.digest((dest / "packet.json").read_bytes()) == PACKET)
    return prior.run(dest, mode, make_jobs=jobs)


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    cli.add_argument("mode", choices=("plan", "read", "replay"))
    args = cli.parse_args()
    run(args.dest.resolve(), args.mode)
