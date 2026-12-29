"""Replay the visible H108 changes from the two public Git trees. No private chain."""
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
H108 = "df5b4da7f24b7ff750e2edc6f7845c4701a418ed"
BASE = H108 + "^"
RECORDS = "annotations/gaps2930"
EDITION = "edition/pages"
PAGES = ("p035", "p038", "p046", "p055", "p058", "p061")
RESERVED = {"p025", "p045", "p064", "p085", "p091", "p113"}
WRAPPED = re.compile(r"\[(\$[^$\n]+\$)\?\]")


def require(ok):
    if not ok:
        raise ValueError("unexpected H108 change")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True)


def pair(path, parse=json.loads):
    return tuple(parse(git("show", f"{rev}:{path}")) for rev in (BASE, H108))


def mark(old, new):
    # A row may contain other doubtful formulas. Find a unique substitution.
    require(old.keys() == new.keys())
    found = [m for m in WRAPPED.finditer(old["text"])
             if old["text"][:m.start()] + m[1] + old["text"][m.end():] == new["text"]]
    require(len(found) == 1)
    require(dict(old, text=new["text"], doubtful_formulas=old["doubtful_formulas"] - 1) == new)
    return found[0][0], found[0][1]


def verify_render(old, new, edits):
    def sections(text):
        # Stop just before the apparatus. Keep headings and physical line breaks.
        main, delim, _ = text.partition("\n## G.")
        require(delim and re.findall(r"^## ([A-Z])\. ", main, re.M) == list("ABCDEF"))
        return re.split(r"(?m)(?=^## [DEF]\. )", main)
    a, b = sections(old), sections(new)
    require(len(a) == len(b) == 4 and a[0] == b[0])
    for body, result in zip(a[1:], b[1:], strict=True):
        for wrapped, formula in edits:
            require(body.count(wrapped) == 1)
            body = body.replace(wrapped, formula)
        require(body == result)


def tables():
    old, new = pair(RECORDS + "/answers/third/third_readings.json")
    require(old["by"] == new["by"])
    def rows(table):
        require(not RESERVED.intersection(table["pages"]))
        return {(p, i): r for p, page in table["pages"].items() for i, r in page.items()}
    a, b = rows(old), rows(new)
    require(b.keys() <= a.keys() and all(a[k] == v for k, v in b.items()))
    gone = a.keys() - b.keys()
    require({k[0] for k in gone} <= set(PAGES))
    lost = [x for k in gone for x in a[k]]
    counts = (sum(map(len, a.values())), sum(map(len, b.values())),
              len(gone), len(lost), sum(bool(x.get("third")) for x in lost))
    require(counts == (135, 120, 13, 15, 14))
    print("Third table before, after, rows removed, entries removed, with typing", *counts)


def check():
    require(not RESERVED.intersection(PAGES))
    for root, suffix in ((RECORDS, "json"), (EDITION, "md")):
        paths = git("diff", "--name-only", BASE, H108, "--", f"{root}/p*.{suffix}")
        require(paths.splitlines() == [f"{root}/{p}.{suffix}" for p in PAGES])
    removed = set()
    for page in PAGES:
        a, b = pair(f"{RECORDS}/{page}.json")
        require(dict(a, **{k: b[k] for k in ("second", "third", "rows")}) == b)
        require(a["rows"].keys() == b["rows"].keys())
        edits = []
        for i, before in a["rows"].items():
            after = b["rows"][i]
            if before != after:
                edits.append(mark(before, after))
                removed.add((page, int(i)))
        verify_render(*pair(f"{EDITION}/{page}.md", str), edits)
    require(removed == {("p035", 11), ("p035", 16), ("p046", 24)})
    print("Changed page pairs, marks removed, matching renderings", len(PAGES), len(removed), 3 * len(PAGES))
    tables()


if __name__ == "__main__":
    check()
