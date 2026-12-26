"""Restore public item IDs to a sealed five-field Sol reading. No reference key."""
from argparse import ArgumentParser
from pathlib import Path
import json
import re

from h19_packet import FOLDERS, IDS, REV, digest, order, require, resources

MAP = "cbb76c34709a099cb680cc029d35c56b19e484a4ce185558738b8804883221a0"


def parse(lines):
    rows = {}
    for n, line in enumerate(lines, 1):
        key, pick, confidence, own, remark = line.split("\t")
        require(key == f"{n:03}" and pick in ("A", "B", "same", "neither", "lost"), "Invalid address or label")
        require(re.fullmatch(r"[0-9]{1,3}", confidence) and int(confidence) <= 100, "Invalid certainty")
        require(remark.strip() and all(c.isprintable() for c in own+remark), "Expected one printable reason")
        text = f"Proposed reading {own}. {remark}" if own.strip() else remark
        rows[key] = (pick, confidence, text)
    return rows


def convert(root, expected):
    return remap(root, expected, MAP, REV, FOLDERS, order(resources()))


def remap(root, expected, map_sha, revision, folders, originals):
    raw = (root/"map.json").read_bytes()
    require(digest(raw) == map_sha, "Unexpected packet map")
    mapping = json.loads(raw)
    require(mapping["revision"] == revision, "Unexpected source revision")
    folder = root/"reader"
    for name, value in mapping["inputs"].items():
        require(digest((folder/name).read_bytes()) == value, "Reader input changed")
    raw = (folder/"answers.tsv").read_bytes()
    require(digest(raw) == expected, "Unexpected reader digest")
    rows = parse(raw.decode().splitlines())
    require(len(rows) == len(originals) == len(mapping["sheets"]), "Incomplete reading")
    result = {k: {} for k in folders}
    for key, values in rows.items():
        item = mapping["sheets"][key]
        path = item["path"]
        require(originals[int(key)-1] == path, "Address mismatch")
        require(digest((folder/"items"/(key+".png")).read_bytes()) == item["sha256"], "Sheet changed")
        parent, name = path.split("/items/")
        result[parent][Path(name).stem] = values
    return result


def export(result, out, roster=None):
    if roster is None:
        roster = {folder: IDS for folder in FOLDERS}
    require(result.keys() == roster.keys(), "Different folders")
    hashes = []
    for key, ids in roster.items():
        answers = result[key]
        require(sorted(answers) == list(ids), "Unexpected roster")
        payload = "".join("\t".join((i, *answers[i]))+"\n" for i in ids).encode()
        target = out/key/"answers.tsv"
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            with target.open("xb") as f:
                f.write(payload)
        require(target.read_bytes() == payload, "Conflicting output")
        hashes.append(digest(payload)+"  "+key+"/answers.tsv\n")
    return digest("".join(hashes).encode())


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--digest", required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    print("Combined digest", export(convert(a.root, a.digest), a.out))
