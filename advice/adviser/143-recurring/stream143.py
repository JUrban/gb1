"""Read the manuscript in order with a fixed budget of one example per photo."""

import json
import re
from collections import Counter

import numpy as np

import letters143 as r
from score143 import summarize


def alternatives(sites, y):
    """Match the two judges' independent card orders to the requested blank IDs."""
    by_point = {(s.page, s.x, s.y): i for i, s in enumerate(sites)}
    positions = {
        (tag, n): by_point.get((page, *point[:2]))
        for page, groups in r.locations.h.prev.sites().items()
        for tag, line, _ in groups
        for n, _, _, point in line
    }
    out = y.copy()
    requests = set()
    for folder in ("p123_r10", "h78_abc", "h78_xy"):
        root = r.HERE.parents[2] / "annotations/letter_check" / folder
        asked = {
            (tag, int(n))
            for line in (root / "uses.tsv").read_text().splitlines()
            for tag, n, role in [line.split()]
            if role == "asked"
        }
        key = json.loads((root / "key.json").read_text())["judges"]
        choices = []
        for judge in ("opus", "sonnet"):
            answers = {
                int(line.split()[0]): line.split()[1]
                for line in (root / f"answers_{judge}.tsv").read_text().splitlines()
                if line.strip()
            }
            labels = {}
            for num, (card, known) in key[judge].items():
                if known is not None:
                    continue
                row, page, n = re.fullmatch(r"r(\d+) (p\d+)?b(\d+)", card).groups()
                tag = f"{page or 'p123'}_r{int(row):02d}"
                labels[tag, int(n)] = answers[int(num)]
            if set(labels) != asked:
                raise ValueError("unexpected card IDs")
            choices.append(labels)
        if choices[0] != choices[1] or asked & requests:
            raise ValueError("need unique, concordant readings")
        requests.update(asked)
        for k, letter in choices[0].items():
            idx = positions.get(k)
            if idx is not None:
                out[idx] = letter
    if len(requests) != 7:
        raise ValueError("expected H77 and H78 questions")
    return out


def read(sim, labels, archive, ids):
    if not archive:
        return np.full(len(ids), ""), np.zeros(len(ids), dtype=np.int64)
    block = sim[np.ix_(ids, archive)]
    nearest = np.array(archive)[block.argmax(1)]
    return labels[nearest], block.max(1)


POLICIES = ("recurring", "unfamiliar")


def pass_once(sim, labels, order, policy):
    archive = []
    before = np.full(len(labels), "")
    after = before.copy()
    for ids in order:
        old, scores = read(sim, labels, archive, ids)
        before[ids] = old
        requests = r.select(scores, sim[np.ix_(ids, ids)])
        q = requests[policy if archive else "recurring"]
        archive.append(int(ids[q]))
        after[ids] = read(sim, labels, archive, ids)[0]
    final = read(sim, labels, archive, np.arange(len(labels)))[0]
    return archive, before, after, final


def indexed(sites):
    photo = np.array([s.photo for s in sites])
    order = list(dict.fromkeys(s.photo for s in sorted(sites, key=lambda a: a.page)))
    return [np.flatnonzero(photo == key) for key in order]


def compare(sim, y, order):
    runs = {p: pass_once(sim, y, order, p) for p in POLICIES}
    mask = np.ones(len(y), bool)
    for archive, *_ in runs.values():
        mask[archive] = False
    result = {}
    for policy, (archive, *stages) in runs.items():
        right = np.stack([s[mask] == y[mask] for s in stages])
        result[policy] = {
            "n": int(mask.sum()),
            "alphabet": len(set(y[archive])),
            "covered": int(np.isin(y[mask], y[archive]).sum()),
            "scores": right.sum(1).tolist(),
            "fixes": (~right[:-1] & right[1:]).sum(1).tolist(),
            "harms": (right[:-1] & ~right[1:]).sum(1).tolist(),
        }
    return result


def rotations(sim, y, order):
    rows = [compare(sim, y, order[i:] + order[:i]) for i in range(len(order))]
    for k in ("scores", "alphabet", "covered"):
        delta = np.array([d["recurring"][k] for d in rows]) - np.array(
            [d["unfamiliar"][k] for d in rows]
        )
        print(
            k,
            "wins/ties/losses",
            *(np.sum(t, 0) for t in (delta > 0, delta == 0, delta < 0)),
            "min/mean/max",
            delta.min(0),
            delta.mean(0),
            delta.max(0),
        )


def p66(sites, y, sim):
    calls = Counter()
    for photo, _, t in r.trials(sites, sim, y, False):
        if sites[t.ids[0]].page != 66:
            continue
        for policy, n in t.requests.items():
            i = t.ids[n]
            calls[policy, sites[i].x, sites[i].y, str(y[i])] += 1
    print("66 requests", calls)


def main():
    sites, y = r.inventory()
    x = r.crops(sites)
    sim = r.optical.similarity(x, x)
    order = indexed(sites)
    alt = alternatives(sites, y)
    print(
        "alternative labels",
        Counter(s.page for s, a, b in zip(sites, y, alt, strict=True) if a != b),
    )
    for label, ref in [("typed", y), ("alternative", alt)]:
        print(label)
        print("sequential", compare(sim, ref, order))
        for full in (False, True):
            total, photos = summarize(sites, ref, sim, full, False)
            for title, counts in (
                ("all", total),
                ("66", photos[next(s.photo for s in sites if s.page == 66)]),
            ):
                print(
                    "full",
                    full,
                    title,
                    "sites,old,net recurring,net unfamiliar",
                    counts["sites"],
                    counts["old"],
                    *[counts[p, "net"] for p in POLICIES],
                )
    p66(sites, y, sim)
    rotations(sim, y, order)


if __name__ == "__main__":
    main()
