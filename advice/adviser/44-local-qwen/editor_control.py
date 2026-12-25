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


def with_coverage(pages):
    """Count locations or explicitly grouped events once across overlapping windows."""
    base = control([{k: v for k, v in p.items() if k != "events"} for p in pages])
    size = seen = items = found = 0
    expected = 0.
    for p in pages:
        n, bad = p["n"], set(p["bad"])
        covered = {j for a, b in p["windows"] for j in range(a, b)}
        events = p.get("events", [[i] for i in bad])
        if (not all(events) or any(type(j) is not int for event in events for j in event)
                or {j for event in events for j in event} != bad):
            raise ValueError("Events must be nonempty lists whose union equals the mask")
        size += len(bad)
        seen += len(covered & bad)
        items += len(events)
        for event in events:
            found += bool(set(event) & covered)
            # All distinct circular offsets under which this event would touch a mark.
            expected += len({(i - j) % n for i in event for j in covered}) / n
    base["coverage"] = dict(positions=size, covered_positions=seen, events=items, covered_events=found,
                            recall=found/items if items else None, expected_events=expected,
                            expected_recall=expected/items if items else None)
    return base


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--masks", type=Path, help="private list of page records, see h-review.md")
    parser.add_argument("--coverage", action="store_true", help="include all pages, even those without marks")
    args = parser.parse_args()
    if args.masks:
        method = with_coverage if args.coverage else control
        print(json.dumps(method(json.loads(args.masks.read_bytes())), indent=2))
    else:
        for width in (1, 3, 5, 7, 9):
            print(f"{width} positions: {1 - (1-.145)**width:.2%} under independent Bernoulli(.145)")
