"""Rebind 56 set N development items for an independent context, without revealing the experiment."""
from argparse import ArgumentParser
import json
from pathlib import Path

from h20_packet import SHEETS, digest, git, pairs, require, stage

REV = "613deaa5551804c6123be92892f483a4d9cb78aa"
TREE = "50fa9e9b1dc3d7df27d649c9870691ec2fa1ffd5"
FOLDERS = {f"set_n/judge_n{n}": length for n, length in enumerate((19, 19, 18))}
EXCLUDED = {25, 45, 64, 85, 91, 113, 30, 53, 89, 118}


def read(name):
    return git("show", REV+":"+SHEETS+"/"+name)


def resources():
    require(git("rev-parse", REV+":"+SHEETS).decode().strip() == TREE, "Unexpected release")
    manifest = json.loads(read("MANIFEST.json"))
    info = manifest["set_n"]
    require(info["places"] == 56 and info["targets_on_test_pages"] == 0 and
            info["gallery_crops_on_test_pages"] == [] and info["gallery_crops_from_the_target_own_page"] == 0,
            "Source exclusions")
    for pages in (info["target_pages"], info["gallery_pages_of_the_32"], manifest["set_c"]["gallery_pages"]):
        require(pages and pages == sorted(set(pages)) and
                all(type(p) is int and 1 <= p <= 125 and p not in EXCLUDED for p in pages), "Excluded page")
    return pairs(FOLDERS, read)


def order(rows):
    return sorted(rows, key=lambda x: digest(("H25-mix-v1/"+x).encode()))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    stage(p.parse_args().out, resources(), REV, read, order)
