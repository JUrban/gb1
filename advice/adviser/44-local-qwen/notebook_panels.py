"""Fixed physical-position panels. Only geometry and count tables, no answer files."""
from collections import Counter
import json
from pathlib import Path
from argparse import ArgumentParser

from geometry_roster import roster, summarize
from paired_regions import require

REPEATED = frozenset({22, 23, 24, 26, 27})
H14 = frozenset({46, 47, 50, 51})
FIRST_OMISSIONS = frozenset({24, 26, 27, 50, 51})
OMIT = {"all": frozenset(), "without_b024": frozenset({24}), "without_repeats": REPEATED,
        "alice_61": frozenset({24, 42}), "outside_all_repeats": REPEATED | H14,
        "first_views": FIRST_OMISSIONS, "first_views_no_blank": FIRST_OMISSIONS | {42}}
AUDIT = {"A": ("A052", "A036", "A005"), "B": ("B062", "B021", "B038")}


def positions(skip):
    return [i for i in range(1, 64) if i not in skip]


def geometry(run):
    records = roster(run)
    require(len(records) == 63, "different 1934 manifest")
    # Include physical positions in each subset hash, even for equal or empty row lists.
    def select(index):
        return summarize([[records[i-1][0], i, records[i-1][1]] for i in index])
    return {**{k: select(positions(skip)) for k, skip in OMIT.items()},
            "repeated_positions": select(sorted(REPEATED))}


def panels(pages):
    """Use physical IDs throughout. The caller must supply the entire original manifest."""
    from transfer import order
    require(set(pages) == set(order()) and len(pages) == 173, "changed page set")
    selection = {"1927": [k for k in order() if k.startswith("A")],
                 "1927_audit": AUDIT["A"], "1934_audit": AUDIT["B"]}
    for name, skip in OMIT.items():
        key = "1934" if name == "all" else "1934_"+name
        selection[key] = [f"B{i:03d}" for i in positions(skip)]
    return selection


def pool(results):
    """Sum matched-page counts. Never average rates or compare across photographs."""
    sections = ("all", "single", "supplemental", "layout")
    require(all(set(v) == set(sections) for v in results.values()), "different summaries")
    totals = {}
    for name, keys in panels(results).items():
        sums = {part: Counter() for part in sections}
        for k in keys:
            for part in sections:
                row = results[k][part]
                require(all(type(v) is int and v >= 0 for v in row.values()), "invalid count")
                sums[part].update(row)
        totals[name] = dict(pages=len(keys), **sums)
    return totals


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path, help="directory with the original 63-position 1934 manifest")
    print(json.dumps(geometry(p.parse_args().run), indent=2))
