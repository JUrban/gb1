"""Read frozen edge labels and compare review queues at equal cost."""

import csv
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAGS = ("text", "unsure", "tip", "folio", "rule", "none")
BUDGET = 12


def load():
    with (HERE / "survey.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        for key in ("id", "page", "gap", "valid", "possible", "pieces", "pixels"):
            r[key] = int(r[key])
    with (HERE / "review.tsv").open() as f:
        labels = list(csv.DictReader(f, delimiter="\t"))
    by_id = {int(r["id"]): r["label"] for r in labels}
    if len(by_id) != len(labels) or by_id.keys() - {r["id"] for r in rows}:
        raise ValueError("duplicate or unknown strip")
    if set(by_id.values()) - set(TAGS[:-1]):
        raise ValueError("unknown tag")
    for r in rows:
        r["label"] = by_id.get(r["id"], "none")
    with (HERE / "crossing.tsv").open() as f:
        more = list(csv.DictReader(f, delimiter="\t"))
    for r, extra in zip(rows, more, strict=True):
        r["crossing"] = int(extra["crossing"])
        if int(extra["id"]) != r["id"] or not 0 <= r["crossing"] <= r["pixels"]:
            raise ValueError("bad crossing table")
    return rows


def queues(rows):
    if any(r["page"] == 28 for r in rows):
        raise ValueError("remove pilot first")

    def order(row):
        return row["page"], int(row["edge"] == "bottom")

    return {
        "row": sorted(rows, key=lambda r: (r["gap"], *order(r))),
        "extra": sorted(rows, key=lambda r: (-r["pixels"], *order(r))),
    }


def compare_notes(rest):
    """A descriptive cross-check against comments written before the audit."""
    groups = {"mentioned": [], "unmentioned": [], "no file": []}
    for r in rest:
        if r["edge"] != "bottom":
            continue
        path = HERE.parents[2] / "annotations" / "align" / f"p{r['page']:03}.txt"
        key = "no file"
        if path.is_file():
            line = path.read_text().strip().splitlines()[-1]
            key = (
                "mentioned"
                if re.search(r"\b(?:edge|bottom)\b", line, re.I)
                else "unmentioned"
            )
        groups[key].append(r)
    for k, group in groups.items():
        print(
            k, len(group), "useful", [r["page"] for r in group if r["label"] == "text"]
        )


def report(rows):
    pilot = [r for r in rows if r["page"] == 28]
    rest = [r for r in rows if r["page"] != 28]
    ranked = queues(rest)
    ranked["crossing"] = sorted(
        rest, key=lambda r: (-r["crossing"], r["page"], r["edge"] == "bottom")
    )

    def describe(data):
        freq = Counter(r["label"] for r in data)
        return " ".join(f"{k}={freq[k]}" for k in TAGS)

    print(
        "Pilot excluded",
        [(r["edge"], r["label"], r["pixels"], r["crossing"]) for r in pilot],
    )
    print("Other edges", len(rest), describe(rest))
    for edge in ("top", "bottom"):
        part = [r for r in rest if r["edge"] == edge]
        print(edge, len(part), describe(part))
    for name, ordered in ranked.items():
        batch = ordered[:BUDGET]
        print(name, len(batch), describe(batch))
        print(" ".join(f"{r['page']}{r['edge'][0]}={r['label']}" for r in batch))
    tied = [r for r in rest if r["gap"] == 0]
    print("Zero gap", len(tied), describe(tied))
    print(
        "Expected hits with uniform tie breaking",
        BUDGET * sum(r["label"] == "text" for r in tied) / len(tied),
    )
    for name, field in (("extra", "pixels"), ("crossing", "crossing")):
        ordered = ranked[name]
        nonzero = [r for r in ordered if r[field]]
        print(name, "nonzero", len(nonzero), describe(nonzero))
        print(
            name,
            "last included and next score",
            ordered[BUDGET - 1][field],
            ordered[BUDGET][field],
        )
    print("page edge strip tag gap score crossing row-rank extra-rank crossing-rank")
    for r in rest:
        if r["label"] != "none":
            print(
                r["page"],
                r["edge"],
                r["id"],
                r["label"],
                r["gap"],
                r["pixels"],
                r["crossing"],
                *(v.index(r) + 1 for v in ranked.values()),
            )
    compare_notes(rest)
    print("Incomplete extension", sum(r["valid"] < r["possible"] for r in rest))
    for field in ("valid", "pixels", "gap"):
        print(field, "zero", sum(r[field] == 0 for r in rest))


if __name__ == "__main__":
    report(load())
