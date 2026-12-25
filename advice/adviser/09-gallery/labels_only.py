"""Make a control from a blind Bernays G8 packet. No access to references needed."""

import argparse
import json
import re
import shutil
from pathlib import Path

SOURCE_PAGES = {3, 5, 6, 7, 8, 9, 10, 11}
QUERY_PAGES = {41, 42, 43}


def unique(kvs):
    data = {}
    for k, v in kvs:
        if k in data:
            raise ValueError(f"duplicate key {k!r}")
        data[k] = v
    return data


def gallery_index(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    names = set()
    pages = set()
    for word, entries in data.items():
        if not (
            re.fullmatch("[a-zäöü]+", word)
            and isinstance(entries, list)
            and 1 <= len(entries) <= 4
        ):
            raise ValueError("Invalid G8 entry")
        for entry in entries:
            m = re.fullmatch(r"Hs973-212_p(\d{3})_l\d{2}_w\d{2}\.png", entry)
            if not m or entry in names:
                raise ValueError("Invalid or duplicate gallery file name")
            names.add(entry)
            pages.add(int(m[1]))
    if pages != SOURCE_PAGES or len(names) != 459 or len(data) != 273:
        raise ValueError(
            "Expected 273 spellings and 459 examples from the eight G8 pages"
        )
    return data


def build(source, dest, config):
    source, dest = source.resolve(), dest.resolve()
    if source in dest.parents or (source / "pages").exists():
        raise ValueError("Use the blind G8 packet and a separate, new directory")
    index = source / "gallery/index.json"
    gallery_index(index)
    brief = (source / "INSTRUCTIONS.md").read_text(encoding="utf-8")
    expected = re.sub(
        r"\d+ spellings", "273 spellings", config.read_text(encoding="utf-8")
    )
    if brief != expected:
        raise ValueError("Input must use the blind config/eye.md brief")
    i, j = brief.index("- `gallery/`"), brief.index("\n## How the script works")
    brief = (
        brief[:i]
        + (
            "- `gallery/index.json` lists 273 spellings from other pages of these notes. Each spelling has\n"
            "  up to four example identifiers. Only the list is available. The examples cannot be opened.\n"
            "  Words outside the list are possible too. Check every guess against the ink of the rows.\n"
        )
        + brief[j:]
    )
    brief = brief.replace(
        "are worth learning first from\n   the gallery: they are most",
        "are worth settling first.\n   They are most",
    )
    brief = brief.replace(
        "So a gallery outline with the same beginning is useful evidence",
        "So an outline you have already read with the same beginning is useful evidence",
    )
    if brief.count("gallery") != 1:
        raise ValueError("Check the brief for instructions to look up missing pictures")
    images = []
    for page in sorted(QUERY_PAGES):
        for folder, pattern in [
            (source / "rows" / f"p{page:03d}", r"r\d{2}\.jpg"),
            (source / "sheets", rf"p{page:03d}_rows\d{{2}}-\d{{2}}\.jpg"),
        ]:
            group = [f for f in folder.iterdir() if re.fullmatch(pattern, f.name)]
            if not group or any(
                f.is_symlink() or not f.is_file() or source not in f.resolve().parents
                for f in group
            ):
                raise ValueError(f"Missing or invalid image set for page {page}")
            images.extend(group)
    dest.mkdir(mode=0o700)
    for f in [index, *images]:
        target = dest / f.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, target)
    for name in ["answers", "work"]:
        (dest / name).mkdir()
    (dest / "INSTRUCTIONS.md").write_text(brief, encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("g8", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--config", type=Path, default=Path("config/eye.md"))
    args = p.parse_args()
    build(args.g8, args.out, args.config)
