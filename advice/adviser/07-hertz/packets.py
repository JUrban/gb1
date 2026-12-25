"""Prepare small shuffled first-look sets on the worker's machine. No network or edits."""

import argparse
import csv
import json
import random
import shutil
from pathlib import Path

# Each key includes targets, comparison rows and distractors. No candidate words in reader folders.
PACKS = {
    "proof": {
        37: [21, 22],
        39: [1, 2, 4, 7, 9, 10, 11, 12, 19, 20],
        40: [2, 3, 4, 6, 7, 12, 13],
        43: [20],
        6: [7],
        89: [12],
        105: [22, 23],
        104: [22],
        53: [20],
        56: [19],
    },
    "transfer": {
        8: [3, 4, 5, 19, 25, 26],
        10: [10],
        42: [4, 6, 8],
        55: [3],
        92: [20],
        119: [21],
        1: [4, 6],
        46: [1],
        117: [5],
        120: [13, 14, 15, 16],
        121: [12, 13],
        124: [3, 16, 17],
        125: [16],
        60: [6],
    },
    "order": {
        86: [5, 14, 20, 22, 23, 24],
        87: [3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 23],
        6: [16, 17],
        7: [17, 18],
        8: [5],
        88: [8, 12],
        89: [18],
    },
}
GUIDE = """Read these anonymous rows of German mathematical shorthand. Do not seek external text. Work from the ink first. Give the ID, visible signs with their locations, proposed reading, alternative or unclear, and flag damage, insertion or cancellation. Spell out each tiny number and premise of a formula. Keep what is visible separate from any reconstruction. Then group recurring outlines even if you cannot name them. Report how the members differ, and which remaining readings could be separated by one better image. Freeze the first answers before any contextual comparison.
"""


def path(root, p, i):
    for sub, suffix in [("linecrops", "jpg"), ("lines", "png")]:
        f = root / "data" / sub / f"p{p:03}" / f"l{i:02}.{suffix}"
        if f.is_file():
            return f
    return None


def make(root, out, pack, seed, plan):
    rows = [(p, i) for p, ids in PACKS[pack].items() for i in ids]
    assert len(set(rows)) == len(rows)
    excluded = set(
        json.loads((root / "config/folds.json").read_text())["test_pages_excluded"]
    )
    assert not excluded.intersection(PACKS[pack])
    filenames = {k: path(root, *k) for k in rows}
    missing = [k for k, v in filenames.items() if not v]
    if missing and not plan:
        raise SystemExit(f"No files written. Missing row images {missing}.")
    rand = random.Random(seed)
    rand.shuffle(rows)
    out.mkdir(parents=True, exist_ok=False)
    if not plan:
        reader = out / "reader"
        reader.mkdir()
        (reader / "INSTRUCTIONS.md").write_text(GUIDE)
    with (out / "PRIVATE-key.tsv").open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["id", "page", "row"])
        for n, (p, i) in enumerate(rows):
            key = f"cut{n + 1:03}"
            writer.writerow([key, p, i])
            if not plan:
                src = filenames[(p, i)]
                shutil.copyfile(src, reader / (key + src.suffix))
    print(pack, len(rows), "rows", "plan only" if plan else "prepared")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("pack", choices=PACKS)
    parser.add_argument("--seed", type=int, default=4039)
    parser.add_argument(
        "--plan",
        action="store_true",
        help="write the organizer key only, with no images",
    )
    args = parser.parse_args()
    make(args.repo, args.out, args.pack, args.seed, args.plan)
