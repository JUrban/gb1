"""Follow-up. What if the reader can explicitly rule out both proposals?"""

from collections import defaultdict

import numpy as np

import numeral165 as n


def compatible(pages, site, key):
    """Partition the possible responses into A, B, and neither."""
    j = site.pos
    a, b = pages[[site.best, site.second], j]
    if key[j] in (a, b):
        return pages[:, j] == key[j]
    return (pages[:, j] != a) & (pages[:, j] != b)


def replay(image, keep):
    cases = list(n.cases())
    totals = defaultdict(lambda: np.zeros(6))
    misses = set()
    for shift in n.x.r.SHIFTS:
        mat = n.scores(image, shift, keep)
        for group, ids, key, w in cases:
            scores = mat[ids, n.q.PAGES - 1].sum(axis=1)
            r = n.evaluate(scores, key, ids, w)
            site = r.site
            ok = compatible(n.q.PAGES, site, key)
            eligible = np.where(ok, scores, -np.inf)
            tied = np.flatnonzero(eligible >= eligible.max() - n.TOL)
            solved = len(tied) == 1 and np.array_equal(n.q.PAGES[tied[0]], key)
            if not r.binary <= solved <= r.numeral:
                raise ValueError("response ordering")
            totals[group] += w * np.array(
                [1, r.binary, r.third, solved and r.third, solved, r.numeral]
            )
            if group == "intact" and not r.raw:
                j = site.pos
                a, b = n.q.PAGES[[site.best, site.second], j]
                misses.add(
                    (
                        shift,
                        int(j),
                        int(a),
                        int(b),
                        int(key[j]),
                        r.rank,
                        round(float(site.gap), 5),
                    )
                )
    print(
        "keep aspect",
        keep,
        "binary / third answer / solved on third / three replies / full",
    )
    for group, values in totals.items():
        print(group, (100 * values[1:] / values[0]).round(4))
    print("intact misses, distinct shift / slot / first / next / key / rank / gap")
    for info in sorted(misses):
        print(*info)


if __name__ == "__main__":
    image = n.x.r.mask()
    for keep in (False, True):
        replay(image, keep)
