"""Hertz rules up to the start of the two-column proofs, with all names hidden."""

import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "150-renamings"))
import find150 as f


@dataclass(frozen=True)
class Line:
    width: int
    bar: bool
    layer: str


@dataclass(frozen=True)
class Block:
    page: int
    upper: tuple[int, ...]
    lower: int
    result: int

    @property
    def address(self):
        return f"{self.page}.{self.result:02}"


def material():
    layout = {}
    key = {}
    rows = f.rows(range(31, 36))
    for k, (layer, line) in rows.items():
        if line.count("$") != 2 or "~~" in line:
            continue
        s, names = f.mask(line.split("$")[1])
        s = s.replace(r"\,", "")
        bar = s.startswith(r"\underline{") and s.endswith("}")
        if bar:
            s = s[11:-1]
        if re.fullmatch(r"□+→□", s):
            layout[k] = Line(s.count("□") - 1, bar, layer)
            key[k] = names
    return layout, set(rows), key


def blocks(layout, occupied):
    for (p, n), line in sorted(layout.items()):
        # A standalone separator occupies a missing edition row.
        result = n + 1 if line.bar and (p, n + 1) in layout else n + 2
        if (p, result) not in layout or result == n + 2 and (p, n + 1) in layout:
            continue
        if result == n + 2 and not line.bar and (p, n + 1) in occupied:
            continue
        upper = []
        j = n - 1
        while (p, j) in layout and not layout[p, j].bar:
            upper.append(j)
            j -= 1
        if upper:
            yield Block(p, tuple(reversed(upper)), n, result)


def manifest(layout, occupied):
    lines = []
    for b in blocks(layout, occupied):
        widths = " ".join(f"{i}/{layout[b.page, i].width}" for i in b.upper)
        lines.append(
            f"{b.address}\t{widths}\t{b.lower}/{layout[b.page, b.lower].width}\t{b.result}/{layout[b.page, b.result].width}"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(manifest(*material()[:2]), end="")
