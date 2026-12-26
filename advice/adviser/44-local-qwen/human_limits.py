"""One-sided finite-population upper count for missing human confirmations on the 81 agreements."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from functools import lru_cache
import json
from math import comb


@lru_cache(maxsize=None)
def draws(size, bad, take):
    """Integer counts for simple random sampling without replacement."""
    if not (0 <= bad <= size and 0 < take <= size):
        raise ValueError("Invalid sample design")
    return {i: comb(bad, i)*comb(size-bad, take-i)
            for i in range(max(0, take+bad-size), min(take, bad)+1)}


def histogram(sizes, bad, take):
    """Distribution of the estimated total times the common stratum sample size."""
    out = Counter({0: 1})
    for n, b in zip(sizes, bad, strict=True):
        counts = Counter()
        for x, u in out.items():
            for y, v in draws(n, b, take).items():
                counts[x+n*y] += u*v
        out = counts
    return out


def bounds(sizes, take=10, alpha=Fraction(1, 20)):
    """Maximise the lower tail over all allocations of the unknown population total."""
    if len(sizes) not in (1, 2) or not 0 < alpha < 1:
        raise ValueError("Expected one or two groups and a valid tail")
    from itertools import product
    total = sum(sizes)
    scores = sorted({sum(n*k for n, k in zip(sizes, ks))
                     for ks in product(range(take+1), repeat=len(sizes))})
    best = {s: [Fraction(0)]*(total+1) for s in scores}
    for bad in product(*(range(n+1) for n in sizes)):
        paths = histogram(sizes, bad, take)
        denom = paths.total()
        level = sum(bad)
        cum = 0
        for s in scores:
            cum += paths[s]
            if cum*best[s][level].denominator > best[s][level].numerator*denom:
                best[s][level] = Fraction(cum, denom)
    result = {}
    for score, probs in best.items():
        limit = max(i for i, p in enumerate(probs) if p > alpha)
        result[score] = dict(upper=limit, at=str(probs[limit]),
                             next=str(probs[limit+1]) if limit < total else None)
    return result


def estimate(chain, transcription):
    if any(type(x) is not int or not 0 <= x <= 10 for x in (chain, transcription)):
        raise ValueError("Expected two integer counts in 0..10")
    return dict(both_chain=bounds((63,))[63*chain], both_transcription=bounds((18,))[18*transcription],
                joint=bounds((63, 18))[63*chain+18*transcription],
                estimated_total=(63*chain+18*transcription)/10)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("chain", type=int, help="out of 10 both-chain sheets, how many were not confirmed?")
    p.add_argument("transcription", type=int, help="likewise on 10 both-transcription sheets")
    print(json.dumps(estimate(**vars(p.parse_args())), indent=2))
