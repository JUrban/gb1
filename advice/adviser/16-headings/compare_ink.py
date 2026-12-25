"""Reproduce the two private-sheet comparisons as text, plus a broader retrieval check."""

import argparse
import json
from pathlib import Path

import numpy as np

from wider import main_parts


def tag(key):
    return ".".join(map(str, key))


def profile(mask):
    """Report heights, with 0 at top and 1 at bottom of the largest ink component."""
    a = main_parts(mask, 1)
    h, w = a.shape
    x = np.arange(w) / (w - 1)
    top = np.argmax(a, axis=0) / (h - 1)

    def bands(i, j):
        cols = (x >= i) & (x <= j)
        return round(float(np.median(np.nonzero(a[:, cols])[0]) / (h - 1)), 3), round(
            float(np.median(top[cols])), 3
        )

    return [bands(*b) for b in [(0.05, 0.25), (0.4, 0.65), (0.55, 0.75)]]


def results(packet, path):
    key = json.loads((packet / "key.json").read_text())
    cuts = np.load(packet / "masks.npz")
    archive = np.load(path)
    k = archive["keys"]
    names = archive["names"].tolist()
    ids = [tag(a) for a in k]
    # Match the two equally weighted cosine views. Score 1 is identity.
    x = archive["x"]
    order = {tuple(r): i for i, r in enumerate(k)}
    code = {order[tuple(r["id"])]: c for c, r in key.items()}
    if len(code) != len(key):
        raise ValueError("duplicate example")
    scores = {g: [0, 0, 0, 0] for g in ["all", "none", "one", "two_plus"]}

    def tally(g, r):
        b = scores[g]
        b[0] += 1
        b[1] += int(r == 1)
        b[2] += int(r <= 5)
        b[3] += int(r <= 10)

    pages = k[:, 0]
    cases = {}
    for start in range(0, len(ids), 128):
        dots = x[start : start + 128] @ x.T / 2
        for i, v in enumerate(dots, start):
            rank = np.argsort(-v, kind="stable")
            rank = rank[pages[rank] != pages[i]]
            words = [names[j] for j in rank]
            support = words.count(names[i])
            distinct = list(dict.fromkeys(words))
            r = 1 + distinct.index(names[i]) if support else np.inf
            tally("all", r)
            tally("none" if not support else "one" if support == 1 else "two_plus", r)
            if i not in code:
                continue
            c = code[i]

            def example(j, v=v):
                return [ids[j], names[j], round(float(v[j]), 4)]

            if key[c]["index"] != names[i]:
                raise ValueError("stale packet")
            comp = [code[j] for j in rank if j in code and code[j][0] == c[0]]
            cases[c] = {
                "query": ids[i],
                "label": names[i],
                "other_page_examples": support,
                "spelling_rank": r if support else None,
                "within": comp[:3],
                "nearest": [example(j) for j in rank[:5]],
            }
            if c[0] == "D":
                cases[c]["y"] = profile(cuts[c])
            if ids[i] in ("22.16.0", "22.20.10", "8.25.3", "8.26.3"):
                cases[c]["candidates"] = {
                    w: [1 + distinct.index(w), example(rank[words.index(w)])]
                    for w in (
                        "vorteil",
                        "folgen",
                        "form",
                        "sinn",
                        "ziel",
                        "fordert",
                        "vor",
                        "vorhanden",
                        "distributiven",
                        "disjunktiven",
                        "konjunktiven",
                    )
                    if w in distinct and (w.endswith("tiven") == (c[0] == "D"))
                }
    return {
        "pages": len(set(pages)),
        "eligible": int(archive["total"]),
        "used": len(k),
        "spellings": len(set(names)),
        "counts_N_top1_top5_top10": scores,
        "cases": cases,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("packet", type=Path)
    ap.add_argument("search", type=Path)
    args = ap.parse_args()
    print(
        json.dumps(
            results(args.packet, args.search),
            ensure_ascii=False,
            sort_keys=True,
            indent=2,
        )
    )
