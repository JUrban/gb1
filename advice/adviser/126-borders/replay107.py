"""Check both H107 repairs in both renderings, using the H100 candidates."""
import json

import score126 as s

AFTER = "8106f63f6afbf692977e0962d1a81c24ae59181a"


def pieces(item):
    short, long = item["first"], item["second"]
    if item["id"] == 12:
        prefix = short[:-1] + ", "
        if not long.startswith(prefix):
            raise ValueError("unexpected extension")
        neighbor = "$" + long[len(prefix):]
        old = f"[{long}?] {s.GAP} [{neighbor}?]"
        new = f"{short} {s.GAP} {neighbor}"
        repeated = neighbor[1:-1]
    elif item["id"] == 19:
        label = long[1:].removesuffix(short[1:]).strip()
        if label != "a)":
            raise ValueError("unexpected label")
        old, new, repeated = f"{label} [{long}?]", f"{label} {short}", label
    else:
        raise ValueError("unexpected case")
    return old, new, short[1:-1], repeated


def sections(rev, page):
    name = f"p{page:03}.md"
    german = s.edition(rev, name).split("## Running German text", 1)[1]
    link = f"[page image {page}]({name})"
    book = s.edition(rev, "text.md").split(link, 1)[1].split("\n## ", 1)[0]
    return {"page": german, "book": book}


def check_pair(old, new, needles):
    before, after = [tuple(text.count(x) for x in needles) for text in (old, new)]
    if before != (1, 0, 1, 2) or after != (0, 1, 1, 1):
        raise ValueError("wrong number of prints or missing context")
    if old.replace(needles[0], needles[1]) != new:
        raise ValueError("unrelated change in running text")


def check():
    items = json.loads((s.b.H100 / "outcome.json").read_text())["places"]
    items = [x for x in items if x["id"] in (12, 19)]
    if sorted(x["id"] for x in items) != [12, 19]:
        raise ValueError("wrong candidate inventory")
    for item in items:
        page = item["page"]
        old, new = (sections(rev, page) for rev in (s.BASE, AFTER))
        for kind in old:
            check_pair(old[kind], new[kind], pieces(item))
            print("H100", item["id"], kind, "whole section reproduced")


if __name__ == "__main__":
    check()
