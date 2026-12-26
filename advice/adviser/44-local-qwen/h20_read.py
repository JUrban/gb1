"""Use the unaltered H19 prompt on a distinct packet with independent caches."""
from argparse import ArgumentParser
from pathlib import Path

from h19_read import run

PACKET = "1e89a0c6841f9e8cb5bb00bed6dcf794d4e0f37637e9ddbf0c975366e3d8a0af"


def study(packet, out, mode):
    return run(packet, out, mode, expected=PACKET, count=81)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("prepare", "read", "replay"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--packet", type=Path, required=True)
    study(**vars(p.parse_args()))
