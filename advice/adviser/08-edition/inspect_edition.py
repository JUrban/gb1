"""Public checks on the two-pass edition. No training data or images required."""

import argparse
import csv
import json
import re
import subprocess
import tarfile
from collections import Counter, defaultdict
from io import StringIO
from pathlib import Path

TSV = "transcription/machine_readings.tsv"
# Formal roles from the proof, incl. hypothetical truth in the indirect argument.
# The grouping of rows and token slots is a retrospective human alignment.
# Deliberately keep the end of row 13 and the two words of row 24 separate.
ROLES = {
    (86, 14): "FT",  # false consequent, true antecedent
    (86, 22): "TF",  # 12 true, 21 false
    (86, 23): "T",  # 2,n2
    (86, 24): "TT",  # 23 and 3,n3
    (87, 3): "F",  # r,1 ... r,r
    (87, 4): "T",  # r,s
    (87, 5): "T",  # r,r+1
    (87, 6): "F",  # r+1,r
    (87, 7): "F",  # r+1,r-1
    (87, 10): "T",  # displayed transitivity clause must be true
    (87, 11): "T",  # would imply r+1,r true
    (87, 13): "FT",  # false, else would be true
    (87, 14): "F",  # r+1,1 ... r+1,r+1
    (87, 15): "F",  # k,1 ... k,k
}


def read(s):
    data = {}
    for row in csv.DictReader(StringIO(s), delimiter="\t"):
        key = int(row["page"]), int(row["line"])
        if key in data:
            raise ValueError(f"duplicate {key}")
        data[key] = row
    return data


def extract(s):
    return "".join(
        {"wahr": "T", "falsch": "F"}[w]
        for w in re.findall(r"\b(?:wahr|falsch)\b", s.lower())
    )


def distance(x, y):
    prev = list(range(len(y) + 1))
    for i, a in enumerate(x, 1):
        col = [i]
        for j, b in enumerate(y, 1):
            col.append(min(prev[j] + 1, col[j - 1] + 1, prev[j - 1] + int(a != b)))
        prev = col
    return prev[-1]


def role_summary(data):
    obs = {k: extract(data.get(k, {}).get("proposal", "")) for k in ROLES}
    return {
        "rows": len(ROLES),
        "slots": sum(map(len, ROLES.values())),
        "exact_rows": sum(s == obs[k] for k, s in ROLES.items()),
        "edits": sum(distance(s, obs[k]) for k, s in ROLES.items()),
        "mismatches": {
            f"{k[0]}.{k[1]:02}": [s, obs[k]] for k, s in ROLES.items() if s != obs[k]
        },
    }


def evidence(root, rows):
    table = defaultdict(Counter)
    nonlex = defaultdict(Counter)
    cells = Counter()
    for path in sorted((root / "edition/pages").glob("p[0-9][0-9][0-9].md")):
        for t in path.read_text().splitlines():
            if not (
                m := re.match(r"^\| l(\d+) \| (.*?) \| ([HMLU]) \| \d+\.\d+ \|", t)
            ):
                continue
            key = int(path.stem[1:]), int(m[1])
            token, grade = m[2], m[3]
            table[key][grade] += 1
            if token == "¤":
                nonlex[key][grade] += 1
            if "¤" in token:
                cells[token] += 1
    claimed = {
        k: Counter(
            {name: int(n) for name, n in re.findall(r"([HMLU]):(\d+)", r["classes"])}
        )
        for k, r in rows.items()
    }
    if table != claimed:
        raise ValueError(
            "Block G word counts by row and class differ from machine_readings.tsv"
        )
    total = sum(table.values(), Counter())
    removed = sum(nonlex.values(), Counter())
    return {
        "n_rows": len(table),
        "words": sum(total.values()),
        "classes": dict(sorted(total.items())),
        "bare_formula_cells": sum(removed.values()),
        "affected_rows": len(nonlex),
        "affected_pages": len({k[0] for k in nonlex}),
        "only_placeholder_rows": [k for k in sorted(nonlex) if nonlex[k] == table[k]],
        "cells_with_placeholder": dict(sorted(cells.items())),
        "without_bare_placeholders": dict(sorted((total - removed).items())),
        "remaining": sum((total - removed).values()),
    }


def context(root):
    selected = []
    with tarfile.open(root / "reports/correct_a1_edition_v1.tar.gz") as arc:
        for page, line in [(39, 10), (39, 20), (106, 12), (124, 3)]:
            data = json.load(
                arc.extractfile(f"a1_edition/look_v1_opus/p{page:03d}.json")
            )
            row = data["rows"][f"{line:02d}"]
            for check in row["checks"]:
                if check["verdict"] == "unsure" or (page, line) in {(39, 20), (124, 3)}:
                    selected.append(
                        [page, line, row["final"], check["verdict"], check["seen"]]
                    )
    return selected


def report(root):
    old = subprocess.check_output(
        ["git", "-C", str(root), "show", f"b2d1714:{TSV}"], text=True
    )
    data = read((root / TSV).read_text())
    return {
        "edition": evidence(root, data),
        "proof_roles": {
            "b2d1714": role_summary(read(old)),
            "working_tree": role_summary(data),
        },
        "review_examples": context(root),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    print(json.dumps(report(parser.parse_args().repo), indent=2, ensure_ascii=False))
