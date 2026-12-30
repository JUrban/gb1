"""One-to-one detection score on the next photograph, after freezing the locator."""

import numpy as np
from scipy.optimize import linear_sum_assignment

import arrows156 as a


def labels(p):
    return [
        (2 * int(x), 2 * int(y), letters, group)
        for page, group, x, y, letters in (
            s.split() for s in (a.HERE / "centers.tsv").read_text().splitlines()
        )
        if int(page) == p
    ]


def pair(targets, arrows, dx=30, dy=20):
    # First maximize cardinality, then minimize total squared distance.
    n, m = len(targets), len(arrows)
    reject = (min(n, m) + 1) * (dx**2 + dy**2 + 1)
    cost = np.full((n, m), reject, dtype=np.int64)
    for i, (x, y, *_) in enumerate(targets):
        for k, b in enumerate(arrows):
            if abs(b.x - x) <= dx and abs(b.y - y) <= dy:
                cost[i, k] = (b.x - x) ** 2 + (b.y - y) ** 2
    rows, cols = linear_sum_assignment(cost)
    return {
        i: arrows[k] for i, k in zip(rows, cols, strict=True) if cost[i, k] < reject
    }


def evaluate(page, image, arrows, verbose=False, detach=True):
    targets = labels(page)
    matched = pair(targets, arrows)
    strict = pair(targets, arrows, 15, 10)
    forms = a.associate(image, arrows, detach)
    length = both = 0
    if verbose:
        for z in arrows:
            if z not in matched.values():
                print("extra", page, z)
    for i, (x, y, s, g) in enumerate(targets):
        if i not in matched:
            if verbose:
                print("miss", page, g, s, x, y)
            continue
        z = matched[i]
        left, right = forms[z]
        ok = len(left) == len(s) - 1
        length += ok
        both += ok and bool(right)
        if verbose and not (ok and right):
            print("shape", page, g, s, x, y, len(left), len(right))
    return np.array(
        [len(targets), len(arrows), len(matched), len(strict), length, both]
    )


def run():
    images = a.masks((31, *a.NEXT))
    print("mode page targets peaks matched strict left_count left_count_with_neighbor")
    for mode in ("fixed", "mirror", "scaled"):
        out = []
        for page in a.NEXT:
            z = a.search(images[page], images[31], mode)
            result = evaluate(page, images[page], z, mode == "scaled")
            print(mode, page, *result)
            out.append(result)
            if mode == "scaled":
                print("attached", page, *evaluate(page, images[page], z, detach=False))
        print(mode, "all", *np.sum(out, axis=0))


if __name__ == "__main__":
    run()
