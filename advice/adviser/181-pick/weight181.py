"""Follow-up. At what weight on the one example on page 93 does the choice change?"""

import numpy as np

import pick181 as p


def intervals(left, right):
    """Strict winning intervals of linear scores. Ignore ties at switch points."""
    for i in range(len(left)):
        lo, hi = 0.0, 1.0
        for j in range(len(left)):
            a, z = left[i] - left[j], right[i] - right[j]
            if min(a, z) >= 0:
                continue
            if max(a, z) <= 0:
                hi = 0.0
                break
            if a < 0:
                lo = max(lo, a / (a - z))
            else:
                hi = min(hi, a / (a - z))
        if lo < hi:
            yield lo, hi, i


def report(refs, pairs, sources):
    _, _, a, z = p.means(pairs, sources, p.ALL)
    names = np.array(list(refs))
    print(
        "Equal weight per mark, upper lower whole",
        names[p.choose(((7 * a + z) / 8)[None], p.ALL)[0]],
    )
    for k, region in enumerate(p.REGIONS):
        for lo, hi, i in sorted(intervals(a[:, k], z[:, k])):
            print(region, round(lo, 6), round(hi, 6), names[i])


if __name__ == "__main__":
    refs, subs, sources = p.examples()
    report(refs, p.similarities(refs, subs), sources)
