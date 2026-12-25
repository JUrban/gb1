"""Private follow-up set. Point a fresh reader at reader/ only, outside the checkout."""

import argparse
from pathlib import Path

import packet

GROUP = [
    (22, 16, 0),
    (9, 3, 0),
    (11, 18, 3),
    (12, 2, 1),
    (17, 6, 2),
    (81, 20, 0),
    (90, 15, 1),
    (90, 25, 0),
    (92, 8, 0),
    (120, 9, 0),
    (121, 2, 0),
    (118, 1, 2),
    (17, 7, 2),
    (16, 5, 2),
    (62, 19, 4),
    (87, 27, 1),
    (37, 3, 12),
    (37, 22, 12),
    (57, 12, 0),
    (5, 17, 1),
]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--jobs", type=int, default=1)
    packet.GROUPS = {"F": GROUP}
    packet.render(ap.parse_args())
