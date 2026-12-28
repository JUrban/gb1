"""Interpolate hidden letter centres from marks and the printed formula structure."""

import json
import re
from collections import Counter, defaultdict
from statistics import median

from edges104 import h

BLANK = re.compile(r"□(\d+)")
LOC = h.prev.LOC


def parse(text, n):
    """Keep numbered slots distinct through normalization. Track formula boundaries separately."""
    from formulas import fnorm

    ids = list(map(int, BLANK.findall(text)))
    if ids != list(range(1, n + 1)) or text.count("$") % 2:
        raise ValueError("invalid skeleton")
    markers = {i: chr(0xE000 + i) for i in ids}
    tokens = fnorm(BLANK.sub(lambda m: markers[int(m[1])], text))
    result = {}
    for hit in BLANK.finditer(text):
        i = int(hit[1])
        marker = markers[i]
        if tokens.count(marker) != 1:
            raise ValueError("lost blank")
        offset = tokens.index(marker)
        math = text[: hit.start()].count("$")
        left = text[: hit.start()].rstrip().endswith("(")
        right = text[hit.end() :].lstrip().startswith(")")
        result[i] = (offset, math, left, right)
    return result


def inventory():
    rows = {}
    for f in sorted(LOC.glob("*/rows.md")):
        if f.parent.name not in {"p122", "p123"} and not f.parent.name.startswith(
            ("h78_", "h79_", "h80_", "h81_", "h82_")
        ):
            continue
        for section in f.read_text().split("## ")[1:]:
            tag = section.splitlines()[0]
            (text,) = re.findall(r"^    (.*□.*)", section, re.M)
            if tag in rows:
                raise ValueError("duplicate row")
            rows[tag] = text
    for page, groups in h.prev.sites().items():
        for tag, line, n in groups:
            yield page, line, parse(rows.pop(tag), n)
    if rows:
        raise ValueError("unmatched rows")


def interpolate(p, q, w):
    return tuple((1 - w) * u + w * v for u, v in zip(p[:2], q[:2], strict=True))


def panel(data):
    tally = Counter()
    errors = defaultdict(list)
    for a, b, c in data:
        tally["n"] += 1
        for label, q in (("order", a), ("structure", b)):
            dx, dy = abs(q[0] - c[0]), abs(q[1] - c[1])
            errors[label].append(dx)
            hit = dx <= 25 + 1e-9 and dy <= 35 + 1e-9
            tally[label] += int(hit)
            if label == "order":
                prior = hit
            else:
                tally["fix"] += int(hit and not prior)
                tally["harm"] += int(prior and not hit)
    for k, v in errors.items():
        tally["median_x_" + k] = round(median(v), 2)
    return tally


def audit():
    inventory_counts = defaultdict(Counter)
    store = defaultdict(list)
    for page, line, slots in inventory():
        hand = page in (122, 123)
        source = "hand" if hand else "agreement"
        counts = inventory_counts[source]
        counts.update(rows=1, centres=len(line), targets=max(0, len(line) - 2))
        for i in range(1, len(line) - 1):
            n, _, _, target = line[i]
            for extent, (j, k) in (
                ("local", (i - 1, i + 1)),
                ("outer", (0, len(line) - 1)),
            ):
                lower, _, lp, lt = line[j]
                upper, _, rp, rt = line[k]
                if not lower < n < upper or not lt[0] < target[0] < rt[0]:
                    raise ValueError("anchors unordered")
                same = slots[lower][1] == slots[upper][1] and slots[lower][1] % 2 == 1
                a = (n - lower) / (upper - lower)
                b = (slots[n][0] - slots[lower][0]) / (
                    slots[upper][0] - slots[lower][0]
                )
                anchors = [(source, lt, rt)]
                if hand:
                    anchors.extend(zip(h.READERS, lp, rp, strict=True))
                for label, p, q in anchors:
                    if p is None or q is None or p[0] >= q[0]:
                        counts["excluded_" + label + "_" + extent] += 1
                        continue
                    example = (interpolate(p, q, a), interpolate(p, q, b), target)
                    store[extent + "/" + label].append(example)
                    if same:
                        store[extent + "/" + label + "/one_formula"].append(example)
    return dict(
        inventory=inventory_counts, scores={k: panel(v) for k, v in store.items()}
    )


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
