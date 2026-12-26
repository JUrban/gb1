"""Commit to the already frozen prefixes without parsing any page or opening a comparison."""
from argparse import ArgumentParser
import json
from pathlib import Path

import notebook_receipts as nr
from reader_ledger import checked, receipt, verify
from transfer import order, require, sha

LIMITS = {"first": (99, 63), "optical": (110, 63), "replies": (51, 51), "strict": (51, 51), "best": (51, 51)}


def prefix(pages):
    units = {"packet-prep": ["batch"]}
    for index, (year, letter) in enumerate(((1927, "A"), (1934, "B"))):
        keys = [k for k in pages if k[0] == letter]
        for stage, counts in LIMITS.items():
            n = counts[index]
            run = nr.stages(year)[stage]
            require(len(keys) >= n and len(set(keys)) == len(keys), "Wrong registered pages")
            units[run] = (["settings"] if stage == "optical" else []) + keys[:n]
    return units


def initial_1934(pages):
    keys = [k for k in pages if k[0] == "B"]
    require(keys == [f"B{i:03}" for i in range(1, 64)], "Wrong 1934 manifest")
    names = nr.stages(1934)
    units = {"packet-prep": ["batch"]}
    for stage in LIMITS:
        units[names[stage]] = (["settings"] if stage == "optical" else []) + keys
    return units


def initial_qwen(pages):
    """Both optical settings and every optical, call, strict and best page in queue order."""
    pages = list(pages)
    require(pages == order(), "Wrong transfer manifest")
    units = {}
    for year, letter in ((1927, "A"), (1934, "B")):
        keys = [k for k in pages if k[0] == letter]
        names = nr.stages(year)
        for stage in ("optical", "replies", "strict", "best"):
            units[names[stage]] = (["settings"] if stage == "optical" else []) + keys
    return units


def initial_all(pages):
    """All 173 physical units in both first passes, with no revision or audit-map dependency."""
    pages = list(pages)
    units = {"packet-prep": ["batch"], **initial_qwen(pages)}
    for year, letter in ((1927,"A"),(1934,"B")):
        units[nr.stages(year)["first"]] = [k for k in pages if k[0] == letter]
    return units


def complete(pages):
    """All six layers. Commit to the two contextual rosters without reading their content."""
    pages = list(pages)
    units = initial_all(pages)
    for year, letter in ((1927,"A"),(1934,"B")):
        units[nr.stages(year)["context"]] = [k for k in pages if k[0] == letter]
    require({k+"/"+u for k,ids in units.items() for u in ids} == set(nr.graph(pages)[0]),
            "Incomplete checkpoint graph")
    return units


def summary(units, hashes):
    records = {}
    for run, keys in units.items():
        labels = [run+"/"+key for key in keys]
        require(set(labels) <= hashes.keys(), "Waiting for a prefix receipt")
        data = "".join(f"{hashes[lab]}  {lab}.json\n" for lab in labels)
        records[run] = dict(receipts=len(keys), sha256=sha(data.encode()))
    return dict(format=1, runs=records)


def snapshot(root, ledger, *, only_1934=False, only_qwen=False, all_first=False, final=False):
    pages = order()
    require(sum((only_1934, only_qwen, all_first, final)) <= 1, "Choose one checkpoint")
    select = initial_qwen if only_qwen else initial_1934 if only_1934 else prefix
    units = complete(pages) if final else initial_all(pages) if all_first else select(pages)
    hashes = nr.inventory(ledger, nr.expected(), pages)
    report = summary(units, hashes)
    for run, keys in units.items():
        for key in keys:
            verify(root, ledger, run, key)
            require(sha(checked(ledger, receipt(run, key)).read_bytes()) == hashes[run+"/"+key],
                    "Receipt changed during check")
    return report


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--ledger", type=Path, required=True)
    p.add_argument("--check", type=Path)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--complete", action="store_true", help="both notebooks including all contextual reviews")
    modes.add_argument("--all-first", action="store_true", help="both first passes without contextual revisions")
    modes.add_argument("--initial-qwen", action="store_true", help="entire A1c and Qwen transfer on both notebooks")
    modes.add_argument("--initial-1934", action="store_true", help="all 63 initial pages, excluding contextual review")
    a = p.parse_args()
    result = snapshot(a.root, a.ledger, only_1934=a.initial_1934, only_qwen=a.initial_qwen,
                      all_first=a.all_first, final=a.complete)
    if a.check:
        require(json.loads(a.check.read_bytes()) == result, "Checkpoint mismatch")
        print("Verified", sum(row["receipts"] for row in result["runs"].values()), "receipts")
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
