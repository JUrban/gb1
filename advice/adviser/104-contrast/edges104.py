"""Which sign actually differs? Only aggregate results leave this evaluator."""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "103-rows"))
import audit103 as rows  # noqa: E402
from formulas import dist  # noqa: E402
from optics103 import Page, nearest  # noqa: E402

h = rows.archive
a = h.copycheck


def table(x, y):
    """Unit-cost prefix edit distances."""
    t = [list(range(len(y) + 1))]
    for i, s in enumerate(x):
        line = [i + 1]
        for j, r in enumerate(y):
            line.append(min(t[i][j + 1] + 1, line[-1] + 1, t[i][j] + (s != r)))
        t.append(line)
    return t


def possible(x, y):
    """For each x sign, possible unchanged partners and whether any optimal path edits it."""
    left = table(x, y)
    right = table(x[::-1], y[::-1])
    d = left[-1][-1]
    if d != dist(x, y):
        raise ValueError("distance mismatch")
    out = []
    for i, s in enumerate(x):
        matches = set()
        changed = False
        for j in range(len(y) + 1):
            rest = right[len(x) - i - 1]
            if left[i][j] + 1 + rest[len(y) - j] == d:
                changed = True
            if j < len(y) and left[i][j] + (s != y[j]) + rest[len(y) - j - 1] == d:
                if s == y[j]:
                    matches.add(j)
                else:
                    changed = True
        out.append((matches, changed))
    return out


def status(choices, position):
    matches, changed = choices
    if not matches:
        return "must_edit"
    if changed:
        return "may_edit"
    return "fixed_edge" if matches == {position} else "kept"


def edge(x, y, side):
    """Compare the outer sign of the first reading to the second, in reading order."""
    if not x or not y or side not in (0, 1):
        raise ValueError("two nonempty readings and one end required")
    if side:
        x, y = x[::-1], y[::-1]
    state = status(possible(x, y)[0], 0)
    return Counter(
        {state: 1},
        drop_helps=int(dist(x[1:], y) < dist(x, y)),
        same_sign=int(x[0] == y[0]),
        one_sign_explains=int(x[1:] == y or y[1:] == x),
        one_run_explains=int(
            len(x) != len(y) and x[-min(len(x), len(y)) :] == y[-min(len(x), len(y)) :]
        ),
    )


def terminal_pair(x, y):
    return bool(
        x
        and re.fullmatch(r"[A-Za-z]", x[-1])
        and tuple(y) == (*x[:-1], "(", x[-1], ")")
    )


def summary(pairs):
    total = Counter()
    ends = [Counter(), Counter()]
    for x, y in pairs:
        if x == y:
            raise ValueError("expected a disagreement")
        b = [edge(x, y, k) for k in range(2)]
        for t, r in zip(ends, b, strict=True):
            t.update(r)
        total.update(
            n=1,
            one_run_either=int(any(r["one_run_explains"] for r in b)),
            fixed_both=int(all(r["fixed_edge"] for r in b)),
            must_edit_interior=int(
                any(not matches for matches, _ in possible(x, y)[1:-1])
            ),
            equal_length=int(len(x) == len(y)),
            single_edit=int(dist(x, y) == 1),
            wraps_final_letter=int(terminal_pair(x, y)),
            swaps_first_letter=int(
                x[1:] == y[1:] and x[0].isalpha() and y[0].isalpha()
            ),
            shorter_proposal=int(len(y) < len(x)),
            longer_proposal=int(len(y) > len(x)),
        )
    return dict(totals=total, left=ends[0], right=ends[1])


def candidates():
    """First side is the common H90 answer, or the hidden formula on controls."""
    for source in (h.H90, h.H91):
        h.verify(source)
    real = {}
    for m in a.load(h.H91)["marks"]:
        if m["blind"] != "printed as doubtful":
            continue
        kind, y = a.ma.kind_of(m["argument"]["opus"]["answer"])
        (x,) = {a.signs(v["answer"]) for v in m["answers"].values()}
        if kind == "formula" and x != y:
            if not x or not y or m["decision"] != "the mark stays":
                raise ValueError("unexpected decision")
            real[m["name"]] = (x, y)
    controls = []
    replies = a.ma.read_answers(h.H91 / "opus/answers.tsv")
    with (h.H91 / "places.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["kind"] == "formula taken out":
                kind, y = a.ma.kind_of(replies[int(r["number"])][0])
                x = a.lm.norm(r["key"])
                if kind == "formula" and x != y:
                    controls.append((x, y))
    if (len(real), len(controls)) != (3, 4):
        raise ValueError("disagreement totals changed")
    return real, controls


def displaced(keys):
    """Recover the affected end without publishing reader positions or sign strings."""
    bands = rows.bounds()
    margin = h.marks.M
    found = []
    checked = 0
    for r, _, boxes in h.packet_rows():
        if r["name"] not in keys:
            continue
        rgb = h.wide(r["photo side"])
        p = Page(np.ascontiguousarray(rgb[margin:-margin, margin:-margin]))
        i = int(r["row"])
        if (p.rows[i].y0 + margin, p.rows[i].y1 + margin) != bands[r["name"]]:
            raise ValueError("wrong image frame")
        checked += 1
        displaced_ends = []
        for reader, box in enumerate(boxes):
            pts = rows.points(box, margin)
            if len(pts) != 2:
                raise ValueError("expected a range")
            for side, (x, y) in enumerate(pts):
                q = p.probe(i, x, y)
                if q["hit"] or not q["adjacent"]:
                    continue
                label, pixels, _ = nearest(p.seg, x, y)
                owner = p.owner[label]
                if abs(i - owner) != 1 or not p.strip(owner).remove(*pixels).hit:
                    raise ValueError("could not reproduce assignment")
                displaced_ends.append((reader, side, label))
        if displaced_ends:
            if (
                len(displaced_ends) != 2
                or len({t[0] for t in displaced_ends}) != 2
                or len({t[1:] for t in displaced_ends}) != 1
            ):
                raise ValueError("not the same endpoint and component for both readers")
            found.append((r["name"], displaced_ends[0][1]))
    if checked != 3 or len(found) != 1:
        raise ValueError("expected a single affected pair")
    return found[0]


def audit():
    cv2.setNumThreads(1)
    real, controls = candidates()
    case, k = displaced(real)
    x, y = real[case]
    return dict(
        real=summary(real.values()),
        controls=summary(controls),
        affected=dict(
            ink_end=edge(x, y, k),
            argument_end=edge(y, x, k),
            other_ink_end=edge(x, y, 1 - k),
            paired=summary([(x, y)])["totals"],
        ),
    )


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
