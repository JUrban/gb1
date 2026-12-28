"""Study 110's page-local request with a single diplomatic answer."""
from argparse import ArgumentParser
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "110-qwen-argument"))
import read110 as old  # noqa: E402

FIELDS = dict(argument=old.STR, rival=old.STR, answer=old.STR, certainty=old.FIELDS["certainty"])
SCHEMA = dict(type="object", required=list(FIELDS), properties=FIELDS, additionalProperties=False)
FORMAT = old.FORMAT.split("For choice formula")[0] + """In answer put exactly one of the following:
a single LaTeX expression between dollar signs, nothing, or not determined.
Give integer certainty from 0 to 100. Do not answer any other number."""


def request(packet, number):
    item = old.request(packet, number)
    old.check(item["system"] == packet[0] + old.FORMAT)
    return dict(item, system=packet[0] + FORMAT, schema=SCHEMA, tag="q4-formula123")


def run(dest, mode):
    return old.run(dest, mode, builder=request)


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    cli.add_argument("mode", choices=("plan", "read", "replay"))
    args = cli.parse_args()
    run(args.dest.resolve(), args.mode)
