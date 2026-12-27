"""Read frozen edge labels and compare review queues at equal cost."""

import csv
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


def report(rows):
    pilot = [r for r in rows if r["page"] == 28]
    rest = [r for r in rows if r["page"] != 28]
    ranked = queues(rest)

    def describe(data):
        freq = Counter(r["label"] for r in data)
        return " ".join(f"{k}={freq[k]}" for k in TAGS)

    print("Pilot excluded", [(r["edge"], r["label"], r["pixels"]) for r in pilot])
    print("Other edges", len(rest), describe(rest))
    for edge in ("top", "bottom"):
        part = [r for r in rest if r["edge"] == edge]
        print(edge, len(part), describe(part))
    for name, ordered in ranked.items():
        batch = ordered[:BUDGET]
        print(name, len(batch), describe(batch))
        print(" ".join(f"{r['page']}{r['edge'][0]}={r['label']}" for r in batch))
    print("page edge strip tag gap score row-rank extra-rank")
    for r in rest:
        if r["label"] != "none":
            print(
                r["page"],
                r["edge"],
                r["id"],
                r["label"],
                r["gap"],
                r["pixels"],
                *(v.index(r) + 1 for v in ranked.values()),
            )
    for field in ("valid", "pixels", "gap"):
        print(field, "zero", sum(r[field] == 0 for r in rest))
    print("Scores over zero", describe([r for r in rest if r["pixels"] > 0]))


if __name__ == "__main__":
    report(load())
