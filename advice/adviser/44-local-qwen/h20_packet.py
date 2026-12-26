"""One new address space for the remaining blind development outlines."""
from argparse import ArgumentParser
import json
from pathlib import Path

from h19_packet import SHEETS, digest, git, require

REV = "326f182191f5e0fe9edd8dfb7443d0c126e4f4fe"
TREE = "ffa2e0a154648ea1bbf8cc890514df69a7941064"
FOLDERS = {f"set_b/judge_h{n}": 21 if n == 0 else 20 for n in range(4)}


def read(name):
    return git("show", REV+":"+SHEETS+"/"+name)


def resources():
    require(git("rev-parse", REV+":"+SHEETS).decode().strip() == TREE, "Unexpected source tree")
    info = json.loads(read("MANIFEST.json"))["set_b"]
    require(info["places"] == 81 and info["gallery_crops"] == 397, "Unexpected roster")
    for field in ("target_pages", "gallery_pages"):
        pages = info[field]
        require(pages and pages == sorted(set(pages)) and
                all(type(p) is int and 1 <= p <= 125 and p not in {25, 45, 64, 85, 91, 113} for p in pages),
                "Excluded source")
    for flag in ("targets_on_test_pages", "gallery_crops_on_test_pages", "gallery_crops_from_the_target_own_page"):
        require(info[flag] == ([] if flag == "gallery_crops_on_test_pages" else 0), "Excluded location")
    return pairs(FOLDERS, read)


def pairs(folders, read):
    rows = {}
    for folder, n in folders.items():
        table = read(folder+"/items.tsv").decode()
        entries = [line.split("\t") for line in table.splitlines()]
        require(sorted(r[0] for r in entries) == [f"{i:02}" for i in range(1, n+1)], "Unexpected item IDs")
        for i, a, b in entries:
            require(a and b and a != b and a == a.strip() and b == b.strip(), "Invalid candidates")
            rows[folder+"/items/"+i+".png"] = a, b
    return rows


def order(rows):
    return sorted(rows, key=lambda x: digest(("H20-mix-v1/"+x).encode()))


def prepare(out):
    return stage(out, resources(), REV, read, order)


def stage(out, rows, revision, read, order):
    folder = out/"reader"
    out.mkdir(mode=0o700)
    folder.mkdir(mode=0o700)
    (folder/"items").mkdir(mode=0o700)
    (folder/"BRIEF.md").write_bytes(read("BRIEF.md"))
    table, links = [], {}
    for n, path in enumerate(order(rows), 1):
        key = f"{n:03}"
        table.append("\t".join((key, *rows[path]))+"\n")
        raw = read(path)
        require(raw.startswith(b"\x89PNG\r\n\x1a\n"), "Expected PNG")
        (folder/"items"/(key+".png")).write_bytes(raw)
        links[key] = dict(path=path, sha256=digest(raw))
    (folder/"items.tsv").write_text("".join(table), encoding="utf-8")
    inputs = {p.name: digest(p.read_bytes()) for p in (folder/"BRIEF.md", folder/"items.tsv")}
    manifest = dict(revision=revision, inputs=inputs, sheets=links)
    encoded = (json.dumps(manifest, indent=2, sort_keys=True)+"\n").encode()
    (out/"map.json").write_bytes(encoded)
    print("Prepared", len(links), "sheets. Map digest", digest(encoded))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    prepare(p.parse_args().out)
