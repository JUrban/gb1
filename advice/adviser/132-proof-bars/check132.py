"""Report planned results and stress tests. Outputs contain counts and addresses only."""

import json
from collections import Counter
from itertools import combinations, permutations
from random import Random

import ink132 as ink
import logic132 as logic

IMPORT = {"50.20b": ("+A",), "50.24": ("+P",)}


def compare(graph, signs, key):
    return {
        "parents_exact": sum(graph.get(k) == v for k, v in key.items()),
        "spurious_steps": len(graph.keys() - key.keys()),
        **{
            name: logic.tally(signs, logic.predict(signs, graph, future, extra))
            for name, future, extra in [
                ("earlier", False, {}),
                ("both_directions", True, {}),
                ("with_import", True, IMPORT),
            ]
        },
    }


def flipped(s):
    a, b = logic.alternatives(s)
    return b if s == a else a


def choices(signs, graph, target, uncertain=None):
    """Projection onto target of all consistent completions at up to two positions."""
    available = set()
    neighbors = logic.alternatives(signs[uncertain]) if uncertain else [None]
    for other in neighbors:
        s = signs if other is None else signs | {uncertain: other}
        for value in logic.alternatives(signs[target]):
            if not logic.fits(s, graph, target, value, True, IMPORT):
                continue
            if other is None or logic.fits(
                s | {target: value}, graph, uncertain, other, True, IMPORT
            ):
                available.add(value)
    return available


def pair_stress(signs, graph):
    counts = Counter()
    by_target = Counter()
    for child, parents in graph.items():
        for target, other in permutations(sorted({child, *parents}), 2):
            noisy = signs | {other: flipped(signs[other])}
            fixed = choices(noisy, graph, target)
            joint = choices(noisy, graph, target, other)
            if signs[target] not in joint:
                raise ValueError("the known proof failed")
            status = (
                "neither"
                if not fixed
                else "both"
                if len(fixed) > 1
                else "right"
                if signs[target] in fixed
                else "wrong"
            )
            counts[status] += 1
            counts["joint_unique" if len(joint) == 1 else "joint_ambiguous"] += 1
            if status == "wrong":
                by_target[target] += 1
    return {**counts, "distinct_targets_with_wrong_decision": len(by_target)}


def repairs(signs, graph):
    """Without a target address, find ALL one-sign repairs of a broken proof."""

    def broken(s):
        return any(
            not logic.valid(
                tuple(sorted(s[k] for k in parents)) + IMPORT.get(child, ()), s[child]
            )
            for child, parents in graph.items()
        )

    if not broken(signs):
        return None
    return [k for k in sorted(signs) if not broken(signs | {k: flipped(signs[k])})]


def blind_stress(signs, graph, number):
    # All single flips, or all unordered pairs within one step.
    trials = (
        {(k,) for k in signs}
        if number == 1
        else {
            pair
            for c, ps in graph.items()
            for pair in combinations(sorted({c, *ps}), 2)
        }
    )
    counts = Counter()
    for trial in sorted(trials):
        noisy = signs | {k: flipped(signs[k]) for k in trial}
        options = repairs(noisy, graph)
        if options is None:
            counts["undetected"] += 1
        elif not options:
            counts["no_single_repair"] += 1
        elif len(options) > 1:
            counts["ambiguous"] += 1
        elif options[0] in trial:
            counts["unique_improves"] += 1
        else:
            counts["unique_harms"] += 1
    return dict(counts)


def jitter(coords, signs, key, images, radius):
    totals = Counter()
    with_errors = 0
    for seed in range(132000, 132100):
        rng = Random(seed)
        moved = {
            k: (p, x + rng.randint(-radius, radius), y + rng.randint(-radius, radius))
            for k, (p, x, y) in coords.items()
        }
        evidence = {k: ink.evidence(images[p], x, y) for k, (p, x, y) in moved.items()}
        graph = logic.links(moved, ink.detected(evidence))
        totals["parents_exact"] += sum(graph.get(k) == v for k, v in key.items())
        totals["spurious_steps"] += len(graph.keys() - key.keys())
        counts = logic.tally(signs, logic.predict(signs, graph, True))
        totals.update(counts)
        with_errors += counts["wrong"] > 0
    return {
        "draws_with_errors": with_errors,
        "means": {k: v / 100 for k, v in totals.items()},
    }


def page51(coords, signs, detected):
    result = {}
    for omit in [False, True]:
        points = {
            k: v for k, v in coords.items() if not (omit and k.startswith("51.03"))
        }
        readings = {k: signs[k] for k in points}
        links = logic.links(points, detected)
        guesses = logic.predict(readings, links, True)
        result["premises_removed" if omit else "premises_present"] = {
            k: guesses[k] for k in ("51.04a", "51.04b")
        }
    return result


def main():
    coords, signs, key = logic.read()
    images = ink.images(coords)
    hits = {k: ink.evidence(images[p], x, y) for k, (p, x, y) in coords.items()}
    detected = ink.detected(hits)
    photo = logic.links(coords, detected)
    result = {
        "positions": len(signs),
        "steps": len(key),
        "extra_strokes": sorted(detected - key.keys()),
        "missed_strokes": sorted(key.keys() - detected),
        "no_ink": compare(logic.links(coords), signs, key),
        "photo": compare(photo, signs, key),
        "hand": compare(key, signs, key),
        "photo_abstentions": {
            k: v
            for k, v in logic.predict(signs, photo, True).items()
            if v in ("both", "neither")
        },
        "page51": page51(coords, signs, detected),
        "sign_stress": pair_stress(signs, key),
        "unlocated_single": blind_stress(signs, photo, 1),
        "unlocated_double": blind_stress(signs, photo, 2),
        "coordinate_stress": {
            str(r): jitter(coords, signs, key, images, r) for r in (5, 10)
        },
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
