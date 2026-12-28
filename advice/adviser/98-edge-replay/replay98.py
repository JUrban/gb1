"""Reconcile a complete 1929/30 H88 scan with the earlier top/bottom survey."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

KEY = Path(__file__).resolve().parents[1] / "88-margins"
PAGES = set(range(1, 126)) - {25, 45, 64, 85, 91, 113}
ENDS = ("top", "bottom")
SIDES = ENDS + ("left", "right")
LABELS = Counter(text=14, unsure=2, folio=10, tip=18)


def read(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def index(rows, key):
    result = {}
    for row in rows:
        k = key(row)
        if k in result:
            raise ValueError("duplicate key")
        result[k] = row
    return result


def compare(scan, survey, reviews, earlier):
    pages = {f"p{p:03d}": p for p in PAGES}
    if any(r["name"] not in pages for r in scan):
        raise ValueError("unexpected page")
    cells = index(scan, lambda r: (pages[r["name"]], r["edge"]))
    if cells.keys() != {(p, e) for p in PAGES for e in SIDES}:
        raise ValueError("need four edges of every development page")
    ids = index(survey, lambda r: r["id"])
    by_id = {i: (int(r["page"]), r["edge"]) for i, r in ids.items()}
    expected = {(p, e) for p in PAGES for e in ENDS}
    if set(by_id.values()) != expected or len(by_id) != len(expected):
        raise ValueError("incomplete or duplicated survey")
    labels = index(reviews, lambda r: r["id"])
    old = index(earlier, lambda r: r["id"])
    if old.keys() != ids.keys() or not labels.keys() <= ids.keys():
        raise ValueError("unmatched survey ids")
    if Counter(r["label"] for r in reviews) != LABELS:
        raise ValueError("unexpected review labels")
    key = {by_id[i]: r["label"] for i, r in labels.items()}
    a = {by_id[i]: int(r["crossing"]) for i, r in old.items()}
    b = {k: int(r["crossing"]) for k, r in cells.items()}
    whole = {k: int(r["whole"]) for k, r in cells.items()}
    if min(*a.values(), *b.values(), *whole.values()) < 0:
        raise ValueError("negative area or count")

    def counts(keys):
        return dict(total=len(keys), labels=Counter(key.get(k, "none") for k in keys))

    def panel(keys):
        left = {k for k in keys if a[k]}
        right = {k for k in keys if b[k]}
        extended = {k for k in keys if whole[k]}
        text = {k for k in keys if key.get(k) == "text"}

        def queue(score):
            return sorted(keys, key=lambda k: (-score[k], k[0], ENDS.index(k[1])))

        def worst_rank(score):
            cutoff = min(score[k] for k in text)
            return sum(score[k] >= cutoff for k in keys)

        first, second = queue(a)[:12], queue(b)[:12]
        return dict(edges=len(keys), text=len(text), earlier=counts(left),
                    h88=counts(right), earlier_only=counts(left - right),
                    h88_only=counts(right - left), whole_only=counts(extended - right),
                    top12_overlap=len(set(first) & set(second)),
                    top12_text=[len(text.intersection(q)) for q in (first, second)],
                    last_text_including_ties=[worst_rank(s) for s in (a, b)])

    full = panel(expected)
    return dict(pages=len(PAGES), scanned=len(cells), all_ends=full,
                without_pilot=panel({k for k in expected if k[0] != 28}),
                passes=full["h88"]["labels"].get("text", 0) >= 12 and full["h88"]["total"] <= 40)


def replay(scan):
    return compare(scan, read(KEY / "survey.tsv"), read(KEY / "review.tsv"),
                   read(KEY / "crossing.tsv"))


if __name__ == "__main__":
    print(json.dumps(replay(read(sys.argv[1])), indent=2, sort_keys=True))
