"""Replay all gallery splits. Counts on paired sites are kept separate from query costs."""

from collections import Counter, defaultdict

import numpy as np

import letters143 as r


def evaluate(t, labels, rows, other_rows):
    y = labels[t.ids]
    keep = r.recipients(t, rows, other_rows)
    right = t.baseline == y
    new = ~np.isin(y, labels[t.gallery])
    repeated = t.requests["recurring"] == t.requests["unfamiliar"]
    counts = Counter(
        calls=1,
        same=int(repeated),
        sites=int(keep.sum()),
        old=int(right[keep].sum()),
        unseen=int(new[keep].sum()),
    )
    for name, q in t.requests.items():
        updated = r.teach(t, q, y[q])
        correct = updated == y
        fix = keep & ~right & correct
        harm = keep & right & ~correct
        counts[name, "fix"] = int(fix.sum())
        counts[name, "harm"] = int(harm.sum())
        counts[name, "new"] = int((fix & new).sum())
        counts[name, "new_request"] = int(new[q])
        counts[name, "net"] = int(fix.sum() - harm.sum())
        counts[name, "shuffle"] = r.shuffled_net(
            t.score[keep], t.local[keep, q], right[keep], y[keep] == y[q]
        )
        counts[name, "own"] = int(correct.sum() - right.sum())
    counts["delta"] = counts["recurring", "net"] - counts["unfamiliar", "net"]
    counts["uniform"] = float(
        np.mean(
            [int((r.teach(t, i, v) == y).sum() - right.sum()) for i, v in enumerate(y)]
        )
    )
    return counts


def summarize(sites, labels, sim, full, other_rows):
    photos = defaultdict(Counter)
    total = Counter()
    for photo, _, t in r.trials(sites, sim, labels, full):
        rows = np.array([sites[i].row for i in t.ids])
        counts = evaluate(t, labels, rows, other_rows)
        photos[photo].update(counts)
        total.update(counts)
    return total, photos


def display(sites, y, sim):
    for full in (False, True):
        for other in (False, True):
            print("full", full, "other rows", other)
            total, photos = summarize(sites, y, sim, full, other)
            print({k: round(v, 4) for k, v in total.items()})
            print(
                "pages, sites, old, net recurring, net unfamiliar, delta, shuffled recurring, shuffled unfamiliar"
            )
            for photo, x in photos.items():
                print(
                    ",".join(
                        map(str, sorted({s.page for s in sites if s.photo == photo}))
                    ),
                    x["sites"],
                    x["old"],
                    x["recurring", "net"],
                    x["unfamiliar", "net"],
                    x["delta"],
                    round(x["recurring", "shuffle"], 3),
                    round(x["unfamiliar", "shuffle"], 3),
                )
            print(
                "photo W/T/L",
                Counter(
                    int(np.sign(x["delta"])) for x in photos.values() if x["sites"]
                ),
            )
            print(
                "vs shuffle",
                Counter(
                    int(np.sign(x["recurring", "net"] - x["recurring", "shuffle"]))
                    for x in photos.values()
                    if x["sites"]
                ),
            )


def main():
    sites, y = r.inventory()
    x = r.crops(sites)
    sim = r.optical.similarity(x, x)
    if not np.all(np.diag(sim) == r.optical.reader.SCALE):
        raise ValueError("unexpected self score")
    display(sites, y, sim)


if __name__ == "__main__":
    main()
