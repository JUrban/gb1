"""Score the saved predictions against the worker's published H26b account."""

import ast
import json
import statistics
import subprocess
from collections import Counter, defaultdict
from itertools import combinations

from forecast58 import HERE, ROOT, candidates, sym

RESULT = "82750238aec17c58c69bd788a63247a95ee3a517"
# Manual extraction of the four non-keeps in the 31 from notes/NOTEBOOK.md.
# Keys here and in the worker's SIGN are formula occurrences, not third-list IDs.
SWITCH = {(39, 17, 1), (66, 17, 2), (104, 15, 1)}
OTHER = {(12, 15, 1)}


def worker(path):
    return subprocess.check_output(
        ["git", "show", f"{RESULT}:{path}"], cwd=ROOT
    ).decode()


def table():
    account = worker("notes/NOTEBOOK.md").split("## H26b result:", 1)[1]
    assert (
        "| second and third reader alike, printed formula another | 31 | 27 | 3 | | | 1 | |"
        in account
    )
    assert all(
        s in account
        for s in (
            "German D for N on page 104",
            "German B(b) for C(b) on page 66",
            "index 7/8 on page 39",
            "page 12; block G only",
        )
    )
    sign = ast.literal_eval(
        worker("scripts/scholar_counts.py").split("SIGN = ", 1)[1].splitlines()[0]
    )
    data = json.loads((HERE / "forecasts.json").read_text())
    exact = json.loads((HERE / "blocks.json").read_text())["exact"]
    locations = {
        k: ids for k, ids, (a, b, c) in candidates() if b and sym(b) == sym(c) != sym(a)
    }
    out = {}
    for row in data["forecasts"]:
        p, r, i = row["id"]
        (j,) = row["possible_occurrences"]
        assert locations.pop((p, r, i)) == [j]
        k = p, r, j
        assert k not in out
        out[k] = dict(
            row,
            verdict="switch" if k in SWITCH else "other" if k in OTHER else "keep",
            exact=any(
                b["page"] == p and b["rows"][0] <= r <= b["rows"][1] for b in exact
            ),
            worker_sign=k in sign,
        )
    assert not locations and SWITCH | OTHER | sign <= out.keys() and len(out) == 31
    return out


def score(records, column):
    counts = defaultdict(Counter)
    rows = defaultdict(set)
    for k, v in records.items():
        side = v["rotations"][column] if isinstance(column, int) else v[column]
        counts[side][v["verdict"]] += 1
        counts[side]["places"] += 1
        rows[side].add(k[:2])
    for side in ("rival", "print", "tie"):
        counts[side]["rows"] = len(rows[side])

    def rate(s):
        return counts[s]["switch"] / counts[s]["places"]

    diff = rate("rival") - rate("print") if rows["rival"] and rows["print"] else None
    return {
        "counts": counts,
        "both_sides_same_row": len(rows["rival"] & rows["print"]),
        "difference": diff,
    }


def report():
    data = table()
    trials = [
        score(data, i) for i in range(len(next(iter(data.values()))["rotations"]))
    ]
    diffs = [v["difference"] for v in trials if v["difference"] is not None]
    primary = score(data, "prediction")
    residual = {k: v for k, v in data.items() if not v["exact"]}
    signs = {k: v for k, v in data.items() if v["worker_sign"]}
    # A small, post hoc page-level baseline. Three distinct positive pages,
    # each with at least one positive forecast (not necessarily the right site).
    pages = {k[0] for k in data}
    nominated = {k[0] for k, v in data.items() if v["prediction"] == "rival"}
    triples = list(combinations(sorted(pages), 3))
    return {
        "all": primary,
        "earlier": score(data, "earlier"),
        "later": score(data, "later"),
        "no_singletons": score(data, "no_singletons"),
        "non_identical": score(residual, "prediction"),
        "worker_sign": score(signs, "prediction"),
        "worker_sign_in_exact": [k for k, v in signs.items() if v["exact"]],
        "shifts": {
            "median": statistics.median(diffs),
            "at_least_primary": sum(d >= primary["difference"] for d in diffs),
            "defined": len(diffs),
            "rates": [
                [
                    v["counts"][g][m]
                    for g in ("rival", "print")
                    for m in ("switch", "places")
                ]
                for v in trials
            ],
        },
        "page_check": {
            "nominated": sorted(nominated),
            "pages": len(pages),
            "triples_covered": sum(set(t) <= nominated for t in triples),
            "triples": len(triples),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
