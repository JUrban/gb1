"""Build development contests from the two readings alone, with a separate evaluator."""

import argparse
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from dataclasses import astuple, dataclass
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(ROOT / "scripts"),
    str(ROOT / "src"),
    str(HERE.parent / "13-choices"),
]
import two_readings as tr
from compare import folds_data

EXCLUDE = {25, 45, 64, 85, 91, 113, 30, 53, 89, 118, 32, 33, 58, 59}
PANELS = ("a1", "a1_01", "sonnet")


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def tokens(text):
    if "$" in text:
        raise ValueError("expected archive marks")
    return tuple(t for word in text.split() if (t := tr.core(word)))


def archive(scoring=False):
    spec = json.loads((ROOT / "config/folds.json").read_text())
    fold_of = {p: f["fold"] for f in spec["folds"] for p in f["pages"]}
    if set(spec["test_pages_excluded"]) != {25, 45, 64, 85, 91, 113}:
        raise ValueError("exclusions")
    readings = {}
    refs = {}
    for fold, rows in folds_data():
        for raw, look, other in rows:
            page, line = raw["key"]
            if page in EXCLUDE or (page, line) == (22, 20):
                continue
            key = (fold, page, line)
            if fold_of[page] != fold or key in readings:
                raise ValueError("duplicate or mismatched archive")
            readings[key] = {
                "chain": tokens(look["strict"]),
                "a1": tokens(raw["first"]),
            }
            if fold < 2:
                readings[key]["sonnet"] = tokens(other["strict"])
            if scoring:
                refs[key] = tokens(raw["ref"])
    if Counter(f for f, _, _ in readings) != {0: 169, 1: 160, 2: 189}:
        raise ValueError("unexpected row count")
    return readings, refs


@dataclass(frozen=True)
class Pair:
    row: tuple
    i: int
    j: int


@lru_cache(None)
def singles(a, b):
    return {i: j for i, u, j, v in tr.forced(a, b) if (u, v) == (i + 1, j + 1)}


def page_edges(rows, keys, other):
    def side(name):
        return [(x, key, i) for key in keys for i, x in enumerate(rows[key][name])]

    left, right = side("chain"), side(other)
    a, b = tuple(x for x, *_ in left), tuple(y for y, *_ in right)
    required = singles(a, b)
    for op, i, _, j, _ in tr.align(a, b):
        if op not in ("S", "="):
            continue
        x, r, u = left[i]
        y, s, v = right[j]
        kind = tr.pair_class(x, y)
        if kind not in (tr.DIFF, tr.PART, tr.SAME):
            continue
        group = "same" if kind == tr.SAME else "dispute"
        case = None
        if required.get(i) != j:
            tag = "tie"
        elif not (x.isalpha() and y.isalpha() and min(len(x), len(y)) >= 2):
            tag = "short_or_nonalpha"
        elif r != s:
            tag = "different_rows"
        elif singles(rows[r]["chain"], rows[r][other]).get(u) != v:
            tag = "not_forced_in_row"
        else:
            tag = "kept"
            case = Pair(r, u, v)
        yield group, tag, case


def arm(panel):
    if panel not in PANELS:
        raise ValueError("panel")
    return "sonnet" if panel == "sonnet" else "a1"


def select(rows, panel):
    other = arm(panel)
    pages = defaultdict(list)
    for key in sorted(rows):
        if panel == "a1" or key[0] < 2:
            pages[key[1]].append(key)
    groups = {"same": [], "dispute": []}
    details = {k: Counter() for k in groups}
    for ids in pages.values():
        for kind, tag, case in page_edges(rows, ids, other):
            details[kind][tag] += 1
            if case is not None:
                groups[kind].append(case)
    report = {"rows": sum(map(len, pages.values())), "pages": len(pages)}
    for k, cases in groups.items():
        if len(cases) != len(set(cases)) or len(cases) != details[k]["kept"]:
            raise ValueError("selection")
        report[k] = dict(
            details[k],
            total=sum(details[k].values()),
            ids=digest([astuple(q) for q in cases]),
        )
    return groups, report


def key_data(rows, panel, cases):
    """No reference or place_word. Give only rendered reader material to a judge."""
    other = arm(panel)
    rng = random.Random(55)
    queries = []
    for q in cases:
        a = rows[q.row]["chain"]
        b = rows[q.row][other]
        fold, page, line = q.row
        options = [("chain", a[q.i]), (other, b[q.j])]
        if tr.pair_class(options[0][1], options[1][1]) not in (tr.DIFF, tr.PART):
            raise ValueError("not a disputed pair")
        rng.shuffle(options)
        ctx = list(a)
        ctx[q.i] = "____"
        queries.append(
            {
                "fold": fold,
                "page": page,
                "row": line,
                "nth": q.i + 1,
                "of": len(a),
                "sent": " ".join(ctx),
                "cand": {s: d[1] for s, d in zip("AB", options, strict=True)},
                "role": {s: d[0] for s, d in zip("AB", options, strict=True)},
            }
        )
    rng.shuffle(queries)
    folders = max(1, (len(queries) + 19) // 20)
    for i, d in enumerate(queries):
        d["id"] = f"v{i % folders}-{i // folders + 1:02d}"
    return queries


def freeze(rows):
    output = {}
    for panel in PANELS:
        groups, info = select(rows, panel)
        q = key_data(rows, panel, groups["dispute"])
        info["key_digest"] = digest(q)
        info["readings"] = digest(
            [
                [k, v["chain"], v[arm(panel)]]
                for k, v in sorted(rows.items())
                if panel == "a1" or k[0] < 2
            ]
        )
        output[panel] = info
    return output


def write_key(path, data):
    if path.resolve().is_relative_to(ROOT):
        raise ValueError("choose a new file outside the checkout")
    with path.open("x", encoding="utf-8") as out:
        json.dump(data, out, ensure_ascii=False, indent=1)
        out.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--panel", choices=PANELS, default="a1")
    parser.add_argument("--private-key", type=Path)
    args = parser.parse_args()
    readings, _ = archive()
    result = freeze(readings)
    if args.private_key:
        if result != json.loads((HERE / "selected.json").read_text()):
            raise ValueError("changed inputs")
        pairs, _ = select(readings, args.panel)
        write_key(args.private_key, key_data(readings, args.panel, pairs["dispute"]))
    print(json.dumps(result, sort_keys=True, indent=2))
