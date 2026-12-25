"""Reshuffle the published development sheets without the README, source IDs or keys."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parents[3]
REV = "d0217f2180ce06aa734835ee6352fffabc161587"
TREE = "3f9f7e9d1dac108f9a923a8517ab347ec4a3322e"
SHEETS = "annotations/outline_judge"
FOLDERS = tuple(f"set_{s}/judge_{j}{n}" for s, j in (("a", "r"), ("c", "p")) for n in range(3))
IDS = tuple(f"{n:02}" for n in range(1, 23))


def digest(raw):
    return sha256(raw).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def scope(manifest):
    banned = {25, 45, 64, 85, 91, 113, 30, 53, 89, 118}
    require(set(manifest) == {"set_a", "set_c"}, "Unexpected set")
    for item in manifest.values():
        require(item["places"] == 66 and item["gallery_crops"] > 0 and
                item["gallery_source_prefixes"] == {"Hs973-212": item["gallery_crops"]}, "Wrong corpus")
        for field in ("target_pages", "gallery_pages"):
            pages = item[field]
            require(pages and pages == sorted(set(pages)) and
                    all(type(p) is int and 1 <= p <= 125 and p not in banned for p in pages), "Excluded page")
        require(set(item["folds"]) == {"1", "2"} and sorted(item["folds"]["1"]+item["folds"]["2"]) ==
                item["target_pages"], "Unexpected target roster")
        for flag in ("targets_on_test_pages", "gallery_crops_on_test_pages",
                     "gallery_crops_on_dev_pages_30_53_89_118", "gallery_crops_from_the_target_own_page"):
            expected = [] if flag.startswith("gallery_crops_on_") else 0
            require(item[flag] == expected, "Excluded source")


def resources():
    require(git("rev-parse", REV+":"+SHEETS).decode().strip() == TREE, "Unexpected input tree")
    scope(json.loads(git("show", REV+":"+SHEETS+"/MANIFEST.json")))
    rows = {}
    for folder in FOLDERS:
        table = git("show", REV+":"+SHEETS+"/"+folder+"/items.tsv").decode()
        entries = [line.split("\t") for line in table.splitlines()]
        require(sorted(r[0] for r in entries) == list(IDS), "Unexpected sheet identifiers")
        for i, a, b in entries:
            require(a and b and a != b and a == a.strip() and b == b.strip(), "Invalid candidates")
            path = folder+"/items/"+i+".png"
            rows[path] = a, b
    return rows


def order(rows):
    return sorted(rows, key=lambda x: digest(("H19-mix-v1/"+x).encode()))


def prepare(out):
    rows = resources()
    folder = out/"reader"
    out.mkdir(mode=0o700)
    folder.mkdir(mode=0o700)
    (folder/"items").mkdir(mode=0o700)
    (folder/"BRIEF.md").write_bytes(git("show", REV+":"+SHEETS+"/BRIEF.md"))
    table, links = [], {}
    for n, path in enumerate(order(rows), 1):
        key = f"{n:03}"
        table.append("\t".join((key, *rows[path]))+"\n")
        raw = git("show", REV+":"+SHEETS+"/"+path)
        require(raw.startswith(b"\x89PNG\r\n\x1a\n"), "Expected PNG")
        (folder/"items"/(key+".png")).write_bytes(raw)
        links[key] = dict(path=path, sha256=digest(raw))
    (folder/"items.tsv").write_text("".join(table), encoding="utf-8")
    inputs = {p.name: digest(p.read_bytes()) for p in (folder/"BRIEF.md", folder/"items.tsv")}
    manifest = dict(revision=REV, inputs=inputs, sheets=links)
    encoded = (json.dumps(manifest, indent=2, sort_keys=True)+"\n").encode()
    (out/"map.json").write_bytes(encoded)
    print("Prepared", len(links), "sheets. Map digest", digest(encoded))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    prepare(p.parse_args().out)
