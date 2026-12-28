"""Post hoc. Does the H94 calibration check the case of the letters at issue?"""

import csv
import json
import re
from collections import Counter

import examples113 as src

from join112 import H94, check94  # isort: skip
from formulas import differ_in  # isort: skip


def costs(xs, ys, free_x, free_y):
    """Unit edit cost with optionally free leading omissions from one side."""
    d = [[0 if free_y else j for j in range(len(ys) + 1)]]
    for i, x in enumerate(xs, 1):
        row = [0 if free_x else i]
        for j, y in enumerate(ys, 1):
            row.append(min(d[-1][j] + 1, row[-1] + 1, d[-1][j - 1] + (x != y)))
        d.append(row)
    return d


def possible(left, right, free=False):
    """Every destination of each source position over all best style-blind alignments.

    A gap, including a position beyond either free end, has destination None.
    """
    xs, ys = map(src.plain_letters, (left, right))
    n, m = len(xs), len(ys)
    if n != len(left) or m != len(right):
        raise ValueError("style removal changed positions")
    if free and n > m:
        # Positions in the free overhang are also possible deletions.
        a = costs(xs, ys, True, False)
        b = costs(xs[::-1], ys[::-1], True, False)
        best = min(row[m] for row in a)
    else:
        ends = free and n < m
        a = costs(xs, ys, False, ends)
        b = costs(xs[::-1], ys[::-1], False, ends)
        best = min(a[n]) if ends else a[n][m]
    result = []
    for i, x in enumerate(xs):
        dest = set()
        for j in range(m + 1):
            if a[i][j] + 1 + b[n - i - 1][m - j] == best:
                dest.add(None)
            if j < m and a[i][j] + (x != ys[j]) + b[n - i - 1][m - j - 1] == best:
                dest.add(j)
        if (
            free
            and n > m
            and (
                any(a[k][m] == best for k in range(i + 1))
                or any(b[k][m] == best for k in range(n - i))
            )
        ):
            dest.add(None)
        if not dest:
            raise ValueError("missing position")
        result.append(dest)
    return result


def kind(left, right, i, dest):
    """Even with several destinations, all must say the same thing."""
    if None in dest:
        return "unclear"
    values = {right[j] for j in dest}
    if values == {left[i]}:
        return "same"
    if values == {left[i][-1]}:
        return "latin"
    return "unclear"


def fraktur(tex):
    seq = src.fnorm(tex)
    indices = [i for i, t in enumerate(seq) if re.fullmatch("FR[A-Za-z]", t)]
    raw = re.findall(r"\\(?:mathfrak|frak|mathfr)\s*\{?\s*([a-zA-Z])", tex)
    if [seq[i][-1] for i in indices] != raw:
        raise ValueError("check command parsing")
    return seq, indices


def controls(rows, free):
    out = Counter()
    for r in rows:
        key, positions = fraktur(r["first reading or key"])
        answer, _ = fraktur(r["third typing"])
        aligned = possible(key, answer, free)
        for case, fn in (("lower", str.islower), ("upper", str.isupper)):
            selected = [i for i in positions if fn(key[i][-1])]
            if selected:
                out[case + "_controls"] += 1
                out[case + "_exact_formula"] += int(r["outcome"] == "right")
            for i in selected:
                out[case + "_" + kind(key, answer, i, aligned[i])] += 1
                out[case + "_unique"] += int(
                    len(aligned[i]) == 1 and None not in aligned[i]
                )
    return out


def assess(item, free):
    first, pos = fraktur(item["first"])
    second, _ = fraktur(item["second"])
    third, _ = fraktur(item["third"])
    links = possible(first, second, True)
    indices = [i for i in pos if kind(first, second, i, links[i]) == "latin"]
    if not indices:
        raise ValueError("no common style contrast")
    case = (
        "lower"
        if all(first[i][-1].islower() for i in indices)
        else "upper"
        if all(first[i][-1].isupper() for i in indices)
        else "mixed"
    )
    aligned = possible(first, third, free)
    choices = {kind(first, third, i, aligned[i]) for i in indices}
    return (
        case,
        (choices.pop() if len(choices) == 1 else "unclear"),
        {first[i][-1] for i in indices},
    )


def audit():
    items = list(check94().values())
    rows = [
        r
        for r in csv.DictReader(
            (H94 / "places.tsv").read_text().splitlines(), delimiter="\t"
        )
        if r["kind"] == "control"
    ]
    if len(rows) != 12:
        raise ValueError("H94 control inventory changed")
    lower = {
        z[-1]
        for r in rows
        for z in fraktur(r["first reading or key"])[0]
        if re.fullmatch("FR[a-z]", z)
    }
    out = {"lower_control_bases": len(lower)}
    for label, free in (("global", False), ("free_ends", True)):
        counts = Counter()
        for r in items:
            group = differ_in(r["first"], r["second"])[0]
            if group in ("style", "ends and style"):
                case, reading, bases = assess(r, free)
                if lower & bases:
                    counts["shares_lower_control_base"] += 1
                    counts["shared_base_" + reading] += 1
                    counts["shared_base_exact_second"] += int(r["outcome"] == "second")
                counts[f"{group}_{case}_{reading}"] += 1
                if r["decision"] == "doubt mark off":
                    counts[f"cleared_{case}"] += 1
        out[label] = dict(controls=controls(rows, free), disputes=counts)
    out["formula_gate_errors"] = sum(
        src.plain_letters(src.fnorm(r["first reading or key"]))
        == src.plain_letters(src.fnorm(r["third typing"]))
        and r["outcome"] != "right"
        for r in rows
    )
    return out


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
