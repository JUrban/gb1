"""Private paired audit of the 16 + 50 H19 A locations. Only counts leave the script."""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HEADER = ["id", "kind", "first", "n_ref", "n_alt", "off", "on"]
VOTES = "RXNU"
ORIGINS = "RXTU"


def tally(items):
    by = defaultdict(list)
    seen = set()
    kinds = Counter()
    for row in items:
        if len(row) != len(HEADER):
            raise ValueError("expected seven fields")
        key, kind, first, x, y, off, on = row
        if not key.strip() or key.strip() != key or key in seen:
            raise ValueError("missing or duplicate location")
        seen.add(key)
        if kind not in ("control", "dispute") or first not in list(ORIGINS):
            raise ValueError("bad role")
        if kind == "control" and first != "X":
            raise ValueError("a control's decoy must be first")
        if off not in list(VOTES) or on not in list(VOTES):
            raise ValueError("invalid decision")
        if not all(v.isascii() and v.isdecimal() and len(v) <= 4 for v in (x, y)):
            raise ValueError("need actual numbers of examples displayed")
        fewer = "R" if int(x) < int(y) else "X" if int(x) > int(y) else "="
        kinds[kind] += 1
        for k in {kind, kind + "_" + first}:
            by[k].append((fewer, off, on))
    if kinds != {"control": 16, "dispute": 50}:
        raise ValueError(
            "need all 66 unique positions, including undecided and missing"
        )

    def result(rows):
        def table(i, j):
            counts = Counter((r[i], r[j]) for r in rows)
            return [[counts[a, b] for b in VOTES] for a in ("RX=" if i == 0 else VOTES)]

        return {
            "locations": len(rows),
            "fewer_x_off": table(0, 1),
            "fewer_x_on": table(0, 2),
            "off_x_on": table(1, 2),
        }

    return {
        k: result(by[k])
        for k in ("control", "dispute", *("dispute_" + r for r in ORIGINS))
    }


def from_qwen(metadata, decisions):
    """Extend kit 44's official aggregate after the private join. No words required."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "44-local-qwen"))
    import h19_decisions as h

    if metadata.keys() != decisions.keys():
        raise ValueError("unpaired keys")
    rows = []
    matrices = {}
    for kind in ("control", "dispute"):
        labels = {i: m[1] for i, m in metadata.items() if m[0] == kind}
        data = {i: decisions[i] for i in labels}
        d = h.group(labels, data, controls=kind == "control")
        order = [0, 1, 2, 3] if kind == "control" else [1, 0, 2, 3]
        matrices[kind] = [[d["both"]["matrix"][a][b] for b in order] for a in order]
        for i, label in labels.items():
            _, _, first, x, y = metadata[i]
            votes = []
            for arm in h.ARMS:
                unit = data[i][arm]
                answer = h.cell(h.agree(unit["forward"], unit["reverse"]), label)
                votes.append(VOTES[order.index(h.CELLS.index(answer))])
            rows.append([i, kind, first, str(x), str(y), *votes])
    out = tally(rows)
    if len(rows) != len(metadata) or any(
        out[k]["off_x_on"] != matrices[k] for k in matrices
    ):
        raise ValueError("inconsistent aggregation")
    return out


if __name__ == "__main__":
    reader = csv.reader(sys.stdin, delimiter="\t")
    if next(reader, None) != HEADER:
        raise ValueError("wrong header")
    print(json.dumps(tally(reader), indent=2))
