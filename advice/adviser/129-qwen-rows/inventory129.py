"""Assemble a development inventory from the two raw typing passes, independently of the draft."""
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "126-borders"))
import bands126 as b
from formulas import fnorm

pool = b.pool106


def entries(base):
    out = {}
    for entry, folder in pool.folders(base):
        name, page = entry["name"], int(entry["number"])
        if b.eligible(page, name) and (folder / "edits.tsv").exists():
            if name in out or int(entry["pid"].removeprefix("page")) != page:
                raise ValueError("unexpected page label")
            out[name] = (page, folder / "edits.tsv")
    return out


def rows(path):
    result = defaultdict(list)
    for line in path.read_text().splitlines():
        fields = line.split("\t")
        if len(fields) >= 2 and re.fullmatch(r"r\d+", fields[0]):
            result[int(fields[0][1:])].append(fields[1:])
    return result


def single(edits):
    formulas = [e for e in edits if e[0] == "formula"]
    if len(formulas) != 1 or any(e[0] in ("move", "new", "insert", "struck", "delete")
                                or e[0] != "formula" and "$" in "".join(e) for e in edits):
        return None
    e, = formulas
    if len(e) < 4 or not e[1].isdigit() or not e[3].isdigit() or int(e[3]) < 80:
        return None
    if not re.fullmatch(r"\$[^$]+\$", e[2]):
        return None
    return int(e[1]), tuple(fnorm(e[2]) or [])


def cases():
    a, b2 = entries(pool.FIRST), entries(pool.SECOND)
    for name in sorted(a.keys() & b2.keys()):
        page, f = a[name]
        other, g = b2[name]
        if page != other or not b.eligible(page, name):
            raise ValueError("page labels disagree or are excluded")
        first, second = rows(f), rows(g)
        for row in sorted(first.keys() & second.keys()):
            x, y = single(first[row]), single(second[row])
            if x and x == y and len(x[1]) >= 4:
                yield (name, row), x[1]
