"""Write one original-camera strip with the old coordinates preserved."""

import argparse
from pathlib import Path

import margins88 as m


def recover(page, edge, target):
    if target.resolve().is_relative_to(m.ROOT):
        raise ValueError("choose a new PNG outside the checkout")
    if page not in m.inventory() or edge not in m.EDGES:
        raise ValueError("expected a development page and top or bottom")
    rgb, valid = m.extend(m.inventory()[page])
    image = m.strip(rgb, valid, edge)
    with target.open("xb") as stream:
        image.save(stream, format="PNG", compress_level=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("page", type=int)
    ap.add_argument("edge", choices=m.EDGES)
    ap.add_argument("new_png", type=Path)
    args = ap.parse_args()
    recover(args.page, args.edge, args.new_png)
