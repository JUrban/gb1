"""Local symbol retrieval before any scholar answers. No model calls or private runs."""

import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src"))
from formulas import expand, fnorm, macros_of

BASE = "e5d9d7d2ee8182d1eeb2d58c653bf7085fbdf359"
DIR = "annotations/gaps2930"
PAGES = set(range(1, 126)) - {25, 45, 64, 85, 91, 113}
MATH = re.compile(r"\$[^$]+\$")


@lru_cache(None)
def files():
    raw = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", BASE, DIR, "edition/pages"],
        cwd=ROOT,
        text=True,
    )
    return set(raw.splitlines())


@lru_cache(None)
def source(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT).decode()


@lru_cache(None)
def macros():
    return macros_of(source("PB-MathLog27-30.tex").split(r"\begin{document}", 1)[0])


def sym(tex):
    return tuple(fnorm(tex)) if tex is not None else ()


def spans(text):
    return [m.group() for m in MATH.finditer(re.sub(r"~~.*?~~", "", text))]


@lru_cache(None)
def gap(p):
    if p not in PAGES:
        raise ValueError("outside development pages")
    return json.loads(source(f"{DIR}/p{p:03}.json"))


@lru_cache(None)
def page(p):
    rows = {int(k): spans(v["text"]) for k, v in gap(p)["rows"].items()}
    block = (
        source(f"edition/pages/p{p:03}.md")
        .split("## C. Formulas\n", 1)[1]
        .split("## D.", 1)[0]
    )
    refs = defaultdict(list)
    for r, t in re.findall(r"^\| l(\d+) \| `(.+)` \| *$", block, re.MULTILINE):
        refs[int(r)].append(expand(t, macros()))
    return {**refs, **rows}


def positions(tokens, selected):
    """All placements of the ordered entries into the live symbols of a row."""
    return [
        idx
        for idx in combinations(range(len(tokens)), len(selected))
        if [tokens[i] for i in idx] == selected
    ]


def candidates():
    for p in sorted(PAGES):
        if f"{DIR}/p{p:03}.json" not in files():
            continue
        by_row = defaultdict(list)
        for line in gap(p).get("third", []):
            if not line.startswith("| l"):
                continue
            row, first, second, third, _ = line[2:-2].split(" | ")
            by_row[int(row[1:])].append(
                (
                    first,
                    second if "$" in second else None,
                    third if "$" in third else None,
                )
            )
        for r, entries in by_row.items():
            printed = [sym(t) for t in page(p)[r]]
            ways = positions(printed, [sym(v[0]) for v in entries])
            for j, triplet in enumerate(entries):
                ids = sorted({w[j] + 1 for w in ways})
                yield (p, r, j + 1), ids, triplet


def grams(symbols):
    return {
        symbols[i : i + n] for n in range(1, 6) for i in range(len(symbols) - n + 1)
    }


@lru_cache(None)
def inventory(p):
    return {
        r: set().union(*(grams(sym(t)) for t in pieces))
        for r, pieces in page(p).items()
    }


def support(p, r, pair, direction=0):
    pool = set().union(
        *(
            v
            for row, v in inventory(p).items()
            if row != r and (not direction or direction * (row - r) > 0)
        )
    )
    a, b = pair
    return tuple(max(map(len, diff & pool), default=0) for diff in (a - b, b - a))


def decision(hit, minimum=1):
    a, b = (v if v >= minimum else 0 for v in hit)
    return "rival" if b > a else "print" if a > b else "tie"


def report():
    records = []
    counts = Counter()
    for k, ids, (a, b, c) in candidates():
        counts["listed"] += 1
        if len(ids) != 1:
            counts["ambiguous" if ids else "missing"] += 1
        if b is None or sym(a) == sym(b) or sym(c) not in (sym(a), sym(b)):
            continue
        side = "rival" if sym(b) == sym(c) else "print"
        records.append((k, ids, (grams(sym(a)), grams(sym(b))), side))
    pages = sorted({k[0] for k, _, _, side in records if side == "rival"})
    forecasts = []
    diagnostic = defaultdict(Counter)
    for k, ids, pair, side in records:
        p, r, _ = k
        hit = support(p, r, pair)
        pick = decision(hit)
        diagnostic[side][pick] += 1
        if side == "rival":
            start = pages.index(p)
            controls = [
                decision(support(pages[(start + j) % len(pages)], r, pair))
                for j in range(1, len(pages))
            ]
            forecasts.append(
                {
                    "id": k,
                    "possible_occurrences": ids,
                    "support": hit,
                    "prediction": pick,
                    "earlier": decision(support(p, r, pair, -1)),
                    "later": decision(support(p, r, pair, 1)),
                    "no_singletons": decision(hit, 2),
                    "rotations": controls,
                }
            )
    return {
        "counts": counts,
        "pages": pages,
        "third_vs_prediction": diagnostic,
        "forecasts": forecasts,
    }


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, indent=2, sort_keys=True))
