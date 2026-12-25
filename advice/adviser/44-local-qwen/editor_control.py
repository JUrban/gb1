"""Exact within-page rotations for precomputed binary disagreement masks. No words needed."""
from argparse import ArgumentParser
from collections import Counter
import json
from math import prod
from pathlib import Path


def distribution(n, bad, windows):
    """Each window includes any neighbour tolerance. Hold it fixed and rotate the mask."""
    if type(n) is not int or n < 1:
        raise ValueError("Invalid page length")
    bits = [0] * n
    for i in bad:
        if type(i) is not int or not 0 <= i < n or bits[i]:
            raise ValueError("Invalid or repeated disagreement location")
        bits[i] = 1
    for a, b in windows:
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= n:
            raise ValueError("Use zero-based half-open windows clipped at page edges")
    prefix = [0]
    for v in bits * 2:
        prefix.append(prefix[-1] + v)
    return [sum(prefix[b+k] > prefix[a+k] for a, b in windows) for k in range(n)]


def control(pages):
    counts, observed, marks = Counter({0: 1}), 0, 0
    for page in pages:
        scores = distribution(**page)
        marks += len(page["windows"])
        observed += scores[0]
        updated = Counter()
        for a, weight in counts.items():
            for b, times in Counter(scores).items():
                updated[a+b] += weight * times
        counts = updated
    if not marks:
        raise ValueError("No editor marks supplied")
    total = sum(counts.values())
    if total != prod(p["n"] for p in pages):
        raise AssertionError("Lost rotation")
    return dict(pages=len(pages), marks=marks, hits=observed, hit_rate=observed/marks,
                expected_hits=sum(k*v for k, v in counts.items())/total,
                expected_rate=sum(k*v for k, v in counts.items())/total/marks,
                fraction_at_least_observed=sum(v for k, v in counts.items() if k >= observed)/total)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--masks", type=Path, help="private list of page records, see h-review.md")
    args = parser.parse_args()
    if args.masks:
        print(json.dumps(control(json.loads(args.masks.read_bytes())), indent=2))
    else:
        for width in (1, 3, 5, 7, 9):
            print(f"{width} positions: {1 - (1-.145)**width:.2%} under independent Bernoulli(.145)")
