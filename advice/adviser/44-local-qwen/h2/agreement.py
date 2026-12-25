"""Agreement on freely located expressions. Pair positions before scoring."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
import json
from pathlib import Path
import sys

from evaluate import ROOT, references, verify
from primer import ARMS, TARGET, PAGES, study
from symbols import align, tokens


def lengths(a, b):
    """LCS length for every pair of prefixes, forbidding empty placeholders."""
    grid = [[0] * (len(b)+1) for _ in range(len(a)+1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            grid[i+1][j+1] = max(grid[i][j+1], grid[i+1][j], grid[i][j]+int(bool(x) and x == y))
    return grid


def required(a, b):
    """A pair is forced exactly when it is the only possible pair at its rank."""
    front, back = lengths(a, b), lengths(a[::-1], b[::-1])
    maximum = front[-1][-1]
    ranks = [[] for _ in range(maximum)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if x and x == y and front[i][j]+1+back[len(a)-1-i][len(b)-1-j] == maximum:
                ranks[front[i][j]].append((i, j))
    if not all(ranks):
        raise ValueError("Incomplete matching")
    return [edges[0] for edges in ranks if len(edges) == 1]


def clean(s):
    seq = tokens(s)
    return () if seq == ("?",) else seq


def select(a, b):
    retained = [a[i] for i, _ in required(a, b)]
    return dict(forced=retained, identical=a if a and a == b and all(a) else [])


def pair(rows):
    """Make all predictions for physical rows without access to the key."""
    keys = [(p, i) for p in TARGET for i in range(PAGES[p])]
    indexed = {(r["page"], r["row"], r["arm"]): r for r in rows}
    if len(indexed) != len(rows) or set(indexed) != {(*k, a) for k in keys for a in (*ARMS, "large")}:
        raise ValueError("Repeated or missing input")
    if any(len({indexed[p, i, a]["digest"] for a in (*ARMS, "large")}) != 1 for p, i in keys):
        raise ValueError("Unpaired source image")
    readings = {k: list(map(clean, row["expressions"])) for k, row in indexed.items()}
    predictions = {}
    for second in ("large", "illustrated"):
        for shift in (0, 1):
            name = second + ("_shift" if shift else "")
            predictions[name] = {
                (p, i): select(readings[p, i, "text"], readings[p, (i+shift) % PAGES[p], second])
                for p, i in keys}
    return predictions


BANDS = {"all": (1, None), "1-3": (1, 3), "4-10": (4, 10), "11+": (11, None), "4+": (4, None)}


def measure(ref, hyp, limits):
    low, high = limits
    r, h = ([x for x in group if low <= len(x) and (high is None or len(x) <= high)] for group in (ref, hyp))
    exact = align(r, h)["exact"]
    return Counter(reference=len(r), retained=len(h), exact=exact, wrong=len(h)-exact)


def tabulate(rows, refs, rule):
    if not set(refs) <= set(rows):
        raise ValueError("Missing scored row")
    counts, pages = defaultdict(Counter), defaultdict(Counter)
    for (p, i), ref in refs.items():
        hyp = rows[p, i][rule]
        if not all(ref) or not all(hyp):
            raise ValueError("Blank matching candidate")
        for label, limits in BANDS.items():
            c = measure(ref, hyp, limits)
            counts[label].update(c)
            if label in ("all", "4+"):
                pages[f"{p:03d}/{label}"].update(c)
        if not ref:
            counts["empty"].update(rows=1, retained=len(hyp))
    return dict(bands=counts, pages=pages)


def accepted(result, control):
    c = result["bands"]["4+"]
    n = sum(key.endswith("/4+") and v["exact"] > 0 for key, v in result["pages"].items())
    return (c["exact"] >= 10 and n >= 3 and c["exact"]*10 >= 9*c["retained"]
            and c["exact"] >= control["bands"]["4+"]["exact"] + 5)


def score(data, out, large):
    if sha256((out / "frozen.json").read_bytes()).hexdigest() != (out / "answers.sha256").read_text().split()[0]:
        raise ValueError("Changed guide data")
    with redirect_stdout(sys.stderr):
        rows = study(data, out, "replay")
    old = verify(data, large)
    if {r["arm"] for r in old} != {"large"}:
        raise ValueError("Wrong baseline")
    predictions = pair(rows + [r for r in old if r["page"] in TARGET])
    refs = {k: list(map(tokens, v[2])) for k, v in references(ROOT / "annotations/formulas", TARGET).items()}
    if len(refs) != 96 or sum(map(len, refs.values())) != 125:
        raise ValueError("Changed references")
    results = {}
    for rule in ("forced", "identical"):
        tables = {name: tabulate(group, refs, rule) for name, group in predictions.items()}
        for name in ("large", "illustrated"):
            tables[name]["qualified"] = accepted(tables[name], tables[name+"_shift"])
        for name, table in tables.items():
            if name != "large" or rule != "forced":
                del table["pages"]
        results[rule] = tables
    return results


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for key in ("data", "out", "large"):
        p.add_argument("--"+key, type=Path, required=True)
    opt = p.parse_args()
    print(json.dumps(score(opt.data, opt.out, opt.large), indent=2, sort_keys=True))
