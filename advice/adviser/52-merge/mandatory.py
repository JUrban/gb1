"""Audit whether a proposed pair occurs in every optimal alignment under two_readings.align."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import two_readings as t


def edges(a, b, i, j):
    if i < len(a):
        yield (i+1, j), (1, 0)
    if j < len(b):
        yield (i, j+1), (1, 0)
    if i == len(a) or j == len(b):
        return
    yield (i+1, j+1), ((0, -1) if a[i] == b[j] else (1, 0))
    if not (t.is_word(a[i]) and t.is_word(b[j])):
        return
    for k in (2, 3):
        if i+k <= len(a) and all(map(t.is_word, a[i:i+k])) and "".join(a[i:i+k]) == b[j]:
            yield (i+k, j+1), (0, -1)
        if j+k <= len(b) and all(map(t.is_word, b[j:j+k])) and "".join(b[j:j+k]) == a[i]:
            yield (i+1, j+k), (0, -1)


def required(a, b):
    """Count all optimal suffixes and prefixes. An edge is required iff their product is the total."""
    if max(len(a), len(b)) >= 10**6:
        raise ValueError("outside the range of the original scalar cost")
    start, end = (0, 0), (len(a), len(b))
    best, suffix, tight = {end: (0, 0)}, {end: 1}, {}
    for i in range(len(a), -1, -1):
        for j in range(len(b), -1, -1):
            u = i, j
            if u == end:
                continue
            opts = [((x+best[v][0], y+best[v][1]), v) for v, (x, y) in edges(a, b, i, j)]
            best[u] = min(c for c, _ in opts)
            tight[u] = [v for c, v in opts if c == best[u]]
            suffix[u] = sum(suffix[v] for v in tight[u])
    must, prefix = set(), Counter({start: 1})
    for i in range(len(a)+1):
        for j in range(len(b)+1):
            u = i, j
            if not prefix[u]:
                continue
            for v in tight.get(u, ()):
                if prefix[u]*suffix[v] == suffix[start]:
                    must.add((i, v[0], j, v[1]))
                prefix[v] += prefix[u]
    if prefix[end] != suffix[start]:
        raise ValueError("different path counts")
    return best[start], suffix[start], must


def optional(classes, a, b):
    """Return pairs on the chosen trace whose inclusion depends on a tie. No manuscript I/O."""
    _, _, must = required(a, b)
    return [(label, i, j) for label, i, k, j, l in classes if k-i == l-j == 1
            and label in (t.DIFF, t.PART, t.STEM, t.SAME) and (i, k, j, l) not in must]


def audit():
    seq = [s for n in range(4) for s in product(("aa", "bb", "aabb", "bbaa", t.FORMULA, t.MARK), repeat=n)]
    totals = Counter()
    for a, b in product(seq, repeat=2):
        cost, count, must = required(a, b)
        classes = t.classify([dict(core=x) for x in a], [dict(core=y) for y in b])
        trace = t.align(a, b)
        equal = sum(step[0] in ("=", "J") for step in trace)
        assert cost == (len(trace)-equal, -equal)
        assert [x[1:] for x in trace] == [x[1:] for x in classes]
        assert must <= {x[1:] for x in classes}
        assert [m for _, i, k, j, l in classes for m in range(i,k)] == list(range(len(a)))
        assert [m for _, i, k, j, l in classes for m in range(j,l)] == list(range(len(b)))
        candidates = [s[1:] for s in classes if s[0] in (t.DIFF, t.PART)]
        affected = sum(x not in must for x in candidates)
        totals.update(pairs=1, multiple=int(count > 1), with_candidate=int(bool(candidates)),
                      chosen=len(candidates), optional=affected, with_optional=int(bool(affected)))
    return dict(totals)


if __name__ == "__main__":
    print(audit())
