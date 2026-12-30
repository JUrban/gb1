"""Follow-up. Read fresh groups with a gallery built from 31–35 only."""

from collections import Counter, defaultdict

import numpy as np

import arrows156 as a
import replay156 as dev
import transfer156 as test

VARIANTS = ("raw", "detach", "horizontal")


def groups(image, arrows, variant):
    if variant == "horizontal":
        tmp = np.zeros_like(image)
        for x, y in a.separate(image):
            tmp[y, x] = 255
        return a.associate(tmp, arrows, False)
    if variant not in VARIANTS:
        raise ValueError(variant)
    return a.associate(image, arrows, variant == "detach")


def gallery(hits):
    if set(hits) != set(a.DEV):
        raise ValueError("need only pages 31–35")
    _, _, answers = dev.h.material()
    linked = dev.by_row(hits)
    examples = defaultdict(list)
    seqs = defaultdict(Counter)
    for k, s in answers.items():
        left, right = linked[k]
        if len(left) != len(s) - 1 or len(right) != 1:
            continue
        for g, c in zip(left + right, s, strict=True):
            examples[c].append(a.ink.shape(g))
        seqs[len(s)][s] += 1
    return {c: np.stack(batch) for c, batch in examples.items()}, seqs


def classify(gallery, group):
    left, right = group
    if not left or not right:
        return None, None, None
    mat, seqs = gallery
    k = len(left) + 1
    control = min(seqs[k], key=lambda s: (-seqs[k][s], s), default=None)
    q = np.stack([a.ink.shape(g) for g in left + right])
    names = sorted(mat)
    similarities = [q @ mat[c].T for c in names]

    def vote(reduce):
        scores = np.stack([reduce(v, axis=1) for v in similarities], axis=1)
        return "".join(names[j] for j in np.argmax(scores, axis=1))

    return control, vote(np.max), vote(np.mean)


def assess(hits, verbose=False):
    train = {p: hits[p] for p in a.DEV}
    model = gallery(train)
    source = set(dev.h.material()[2].values())
    stats = defaultdict(Counter)
    for p in a.NEXT:
        targets = test.labels(p)
        # All predictions precede matching to the manual centers.
        pred = {z: classify(model, parts) for z, parts in hits[p].items()}
        matches = test.pair(targets, list(pred))
        outside = set(pred) - set(matches.values())
        stats["extra"]["n"] += len(outside)
        stats["extra"]["emitted"] += sum(pred[z][1] is not None for z in outside)
        for i, (x, y, s, g) in enumerate(targets):
            z = matches.get(i)
            result = pred.get(z, (None, None, None))
            if s.isupper():
                if verbose:
                    print("capital", s, result)
                continue
            if verbose:
                print(p, g, x, y, s, *result)
                if z and len(hits[p][z][0]) != len(s) - 1:
                    print("  left centers", [a.point(v) for v in hits[p][z][0]])
            for name in ("all", str(p), "seen" if s in source else "new"):
                c = stats[name]
                c["n"] += 1
                c["emitted"] += result[1] is not None
                c["length"] += z is not None and len(hits[p][z][0]) == len(s) - 1
                for rule, guess in zip(
                    ("frequent", "nearest", "mean"), result, strict=True
                ):
                    c[rule] += guess == s
            if (p, g, s) == (37, "M", "abcdw"):
                stats["mixed"] = result
    return stats, sum(sum(c.values()) for c in model[1].values())


def run(images):
    arrows = {p: a.search(im, images[31]) for p, im in images.items()}
    for variant in VARIANTS:
        hits = {p: groups(im, arrows[p], variant) for p, im in images.items()}
        print(variant)
        stats, n = assess(hits, True)
        print("references", n)
        for k, v in stats.items():
            print(variant, k, v)
        if variant == "horizontal":
            print(
                variant,
                "development",
                dict(
                    dev.score(
                        {p: images[p] for p in a.DEV}, {p: hits[p] for p in a.DEV}
                    )
                ),
            )


if __name__ == "__main__":
    run(a.masks((*a.DEV, *a.NEXT)))
