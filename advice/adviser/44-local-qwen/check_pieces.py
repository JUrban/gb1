"""Cross-check the production multi-window scorer against explicit split enumeration."""
from functools import lru_cache
from itertools import product
from random import Random

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from score1927 import pieces
from window_control import windows, distance


def enumerated(ref, hyp, cuts, gap):
    """Enumerate all prefix lengths, window starts, window ends, and remaining suffixes."""
    n, m = len(ref), len(hyp)

    @lru_cache(None)
    def cost(i, j, left):
        best = n - i
        for a in range(j, m):
            for b in range(a+1, m+1):
                best = min(best, distance(ref[i:], hyp[a:b]))
                if left and b + gap < m:
                    for s in range(i+1, n):
                        best = min(best, distance(ref[i:s], hyp[a:b]) + cost(s, b+gap, left-1))
        return best
    return cost(0, 0, cuts)


def check(ref, hyp, cuts, gap):
    e, ranges = pieces(ref, hyp, cuts, gap)
    assert e == enumerated(ref, hyp, cuts, gap), (ref, hyp, cuts, gap, e)
    if cuts <= 1:
        assert e == windows(ref, hyp, gap)[cuts]
    assert 1 <= len(ranges) <= cuts+1
    assert sum(r[4] for r in ranges) == e
    last, end = 0, -gap
    for i, j, a, b, cost in ranges:
        assert i == last and (i < j or not ref) and j <= len(ref)
        assert end + gap <= a <= b <= len(hyp)
        assert distance(ref[i:j], hyp[a:b]) == cost
        last, end = j, b
    assert last == len(ref)


if __name__ == "__main__":
    rng = Random(4441)
    small = [list(seq) for length in range(5) for seq in product(("a", "b"), repeat=length)]
    count = 0
    for ref, hyp, cuts, gap in product(small, small, range(4), (0, 1, 2, 5)):
        check(ref, hyp, cuts, gap)
        count += 1
    print(count, "exhaustive cases")
    for _ in range(1000):
        seq = lambda n: rng.choices("abc", k=rng.randrange(1, n+1))
        check(seq(9), seq(14), rng.randrange(4), rng.randrange(5))
    print("1000 random cases")
