"""Post-score controls. Which differences need the photograph, and which need a reread?"""

from itertools import product

import numpy as np

from cases134 import FOUR, best, options, read
from score134 import SCALE, locations, measurements, reference, stats


def ask(choices, scores):
    """Rank sites by best score gap to a legal reading reversing that site.
    Return two hypothetical answers per site. No gap text available here.
    """
    pred, _ = read(choices, scores)
    for start, group in ((0, FOUR), (8, FOUR), (16, choices)):
        end = start + group.shape[1]
        evidence = scores[start:end]
        top = pred[start:end] @ evidence
        for j in range(group.shape[1]):
            mask = group[:, j] != pred[start + j]
            rival = best(group[mask], evidence)[0]
            changed = pred.copy()
            changed[start:end] = rival
            margin = int(top - evidence @ rival)
            answers = (changed, pred) if pred[start + j] else (pred, changed)
            yield margin, start + j, answers


def prefer_second(values, i, j):
    return -1 if values[i] == values[j] else int(values[i] < values[j])


def main():
    sites = locations()
    scores, peak = measurements(sites)
    stages = options()
    ref = reference(sites)[:44]
    print("Always plain", stats(np.zeros_like(ref), ref))
    for k in ("local", "swap"):
        pred, ties = read(stages[k], np.zeros_like(scores))
        print("No ink, plain first", k, stats(pred, ref), ties)
    pred, _ = read(stages["swap"], scores)
    independent = scores > 0
    print(
        "Fix / harm",
        int(((independent != ref) & (pred == ref)).sum()),
        int(((independent == ref) & (pred != ref)).sum()),
    )
    print("With vs without evidence for each of the two early lists")
    for start in (0, 8):
        sl = slice(start, start + 8)
        print(
            "terms",
            int((pred[sl] == ref[sl]).sum()),
            "plain first",
            int((FOUR[0] == ref[sl]).sum()),
        )
    print(
        "Every combination of first-list, second-list and later readings has a complementary reading"
    )
    for group in (FOUR, stages["swap"]):
        assert np.array_equal(1 - group, group[::-1])
    print("All legal readings by chance, expected terms", len(ref) / 2)
    print("No ink, three possible unknown binary order conventions")
    # Swap which term varies fastest in each early list, and whether
    # the middle term starts barred in each later two-case series.
    for first, second, late in product((0, 1), repeat=3):
        guess = read(stages["swap"], np.zeros_like(scores))[0]
        for start, swap in ((0, first), (8, second)):
            if swap:
                guess[start + 2 : start + 6] = (
                    guess[start + 2 : start + 6].reshape(2, 2)[::-1].ravel()
                )
        if late:
            guess[17::2] = 1 - guess[17::2]
        assert any(np.array_equal(guess[16:], v) for v in stages["swap"])
        print((first, second, late), stats(guess, ref))
    # The four horizontal and three vertical M contrasts each need exactly
    # one overbar. Do not assume an order, only compare the two stroke peaks.
    print(
        "Seven M pairs. 0 first, 1 second, -1 tied. Reference, trained, peak, two peak scores"
    )
    for i in range(17, 44, 4):
        j = i + 2
        assert ref[i] + ref[j] == 1
        print(
            list(sites)[i // 2],
            list(sites)[j // 2],
            ref[j],
            prefer_second(scores, i, j),
            prefer_second(peak, i, j),
            peak[i] / SCALE,
            peak[j] / SCALE,
        )
    # Count-invariant comparisons can use uncalibrated peak magnitudes.
    # The outer signs of 47.16 onwards do not have a fixed count.
    combined = scores.copy()
    combined[17::2] = peak[17::2]
    print(
        "Use peak on seven M contrasts", stats(read(stages["swap"], combined)[0], ref)
    )
    combined[:16] = peak[:16]
    for k in ("local", "swap"):
        new, ties = read(stages[k], combined)
        print("Use peak wherever sign count is fixed", k, stats(new, ref), ties)
        print(
            "Changed sites",
            [(list(sites)[i // 2], int(i % 2)) for i in np.where(new != pred)[0]],
        )
    ranking = sorted(ask(stages["swap"], scores), key=lambda r: r[:2])
    rescored = []
    for gap, i, answers in ranking:
        right, wrong = answers[ref[i]], answers[1 - ref[i]]
        rescored.append(int((right == ref).sum()))
        if len(rescored) <= 6:
            print(
                list(sites)[i // 2],
                i % 2,
                "gap",
                gap / SCALE,
                "right / wrong review",
                stats(right, ref),
                stats(wrong, ref),
            )
    print("Mean terms after one uniformly chosen correct review", np.mean(rescored))


if __name__ == "__main__":
    main()
