"""One free reading gap as two ordered windows. Uses only 1929/30 development scores."""
from itertools import chain, product
import json
import tarfile

from editdistance import eval as distance
from score import ARCHIVE, PAGES, snapshot
from score1927 import infix, words


def end_costs(ref, hyp):
    # Cell [i,j] aligns ref[:i] to a window ending at hyp[:j], with free start.
    matrix = [[0] * (len(hyp) + 1)]
    for i, x in enumerate(ref, start=1):
        previous, current = matrix[-1], [i]
        for j, y in enumerate(hyp, start=1):
            current.append(min(previous[j] + 1, current[-1] + 1, previous[j-1] + (x != y)))
        matrix.append(current)
    return matrix


def windows(ref, hyp, gap):
    """Minimum errors with zero cuts, and allowing one cut of at least gap words."""
    if gap < 0:
        raise ValueError("Negative gap")
    left = end_costs(ref, hyp)
    right = end_costs(ref[::-1], hyp[::-1])
    plain = min(left[-1])
    best = plain
    for i in range(1, len(ref)):
        # When piece two starts at k, piece one must end at or before k-gap.
        first = len(ref) + 1
        for k in range(gap, len(hyp)+1):
            first = min(first, left[i][k-gap])
            best = min(best, first + right[len(ref)-i][len(hyp)-k])
    return plain, best


def brute(ref, hyp, gap):
    """Independent enumeration of the endpoints, with empty windows allowed."""
    m = len(hyp)
    cost = min(distance(ref, hyp[a:b]) for a in range(m+1) for b in range(a, m+1))
    best = cost
    for i in range(1, len(ref)):
        for b in range(m+1):
            left = min(distance(ref[:i], hyp[a:b]) for a in range(b+1))
            for c in range(b+gap, m+1):
                right = min(distance(ref[i:], hyp[c:d]) for d in range(c, m+1))
                best = min(best, left + right)
    return cost, best


def check():
    n = 0
    cases = [list(seq) for length in range(5) for seq in product(("a", "b"), repeat=length)]
    for ref, hyp in product(cases, cases):
        for gap in (0, 1, 2, 5):
            out = windows(ref, hyp, gap)
            assert out == brute(ref, hyp, gap), (ref, hyp, gap, out)
            assert out[0] == infix(ref, hyp)[0]
            n += 1
    return n


def controls(rows):
    a, b = len(rows)//3, 2*len(rows)//3

    def segment(field, start, stop):
        return list(chain.from_iterable(words(row[field]) for row in rows[start:stop]))

    r1, r2 = segment("ref", 0, a), segment("ref", b, None)
    h1, h2 = segment("first", 0, a), segment("first", b, None)
    mid = segment("first", a, b)
    ref = r1 + segment("ref", a, b) + r2
    hyp = h1 + mid + h2
    spurious = h1 + ["fehleinschub"] * 20 + mid + h2
    assert "fehleinschub" not in set(ref + hyp)

    def report(r, h, fixed):
        plain, best = windows(r, h, 15)
        assert plain == infix(r, h)[0]
        return dict(words=len(r), one=plain, cut=best, fixed=fixed)

    return dict(gap=len(mid), complete=report(ref, hyp, distance(ref, hyp)),
                excerpt=report(r1+r2, hyp, distance(r1, h1) + distance(r2, h2)),
                spurious=report(ref, spurious, distance(ref, spurious)))


def main():
    with tarfile.open(ARCHIVE) as archive:
        rows, _, _ = snapshot(archive, "text")
    reports = {p: controls([rows[key] for key in sorted(rows) if key[0] == p]) for p in PAGES}
    totals = {case: {field: sum(item[case][field] for item in reports.values())
                     for field in ("words", "one", "cut", "fixed")}
              for case in ("complete", "excerpt", "spurious")}
    print(json.dumps(dict(checks=check(), pages=reports, totals=totals), indent=2))


if __name__ == "__main__":
    main()
