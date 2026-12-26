"""Check that H63's 1929/30 lookup copy agrees with the reader's own unit text.

Host-side, read-only. Assumes the full public row file. No logging of page text.
"""

import argparse
import json
import re
from pathlib import Path

ALLOWED = set(range(1, 126)) - {25, 45, 64, 85, 91, 113}
ROW = re.compile(r"(r\d+)\s*\|\s*(\S+)\s*\|\s*(.*)$")


def clean(s):
    return " ".join(s.split())


def add(out, page, row, layer, text):
    if page not in ALLOWED:
        raise ValueError("unexpected page")
    if (page, row) in out:
        raise ValueError("duplicate address")
    out[page, row] = (layer, clean(text))


def local(files):
    out = {}
    for path in files:
        n = int(path.parent.name.removeprefix("page"))
        if n not in ALLOWED:
            raise ValueError("unexpected page")
        for line in path.read_text().splitlines():
            m = ROW.match(line)
            if m and clean(m[3]) not in ("", "(not text)"):
                add(out, n, *m.groups())
    if not out:
        raise ValueError("no unit rows")
    return out


def check(folder):
    rows = local(folder.glob("units/*/page*/text.md"))
    index = {}
    for line in (folder / "tools/lecture_rows.tsv").read_text().splitlines():
        if line == "unit\tpage\trow\tlayer\ttext":
            continue
        _, n, row, layer, t = line.split("\t")
        add(index, int(n), row, layer, t)
    pages = {n for n, _ in rows}
    keys = set(rows) | {k for k in index if k[0] in pages}
    return dict(
        unit_pages=len(pages),
        checked=len(keys),
        disagreements=sum(rows.get(k) != index.get(k) for k in keys),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reader", type=Path)
    result = check(parser.parse_args().reader)
    print(json.dumps(result))
    raise SystemExit(int(result["disagreements"] != 0))
