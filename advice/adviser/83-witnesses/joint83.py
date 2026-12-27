"""Choose the next missing letter without consulting its label."""

from itertools import product

import transfer83 as tr


def survivors(tree):
    slots = list(tr.sites(tree))
    names = tr.logic._signature(tree)[0]
    small, big = tr.World(2, names), tr.World(3, names)
    keep = []
    for words in product(tr.ALTS, repeat=len(slots)):
        t = tree
        for (path, _, _), word in zip(slots, words, strict=True):
            t = tr.replace(t, path, word)
        if small.measure(t)[0] == small.top and big.measure(t)[0] == big.top:
            keep.append("".join(words))
    return tuple(keep)


def choose(options, balanced):
    """Only interpretations that survived. No original tree or answers."""
    splits = []
    for i, chars in enumerate(zip(*options, strict=True)):
        n = chars.count("x")
        if 0 < n < len(options):
            splits.append((abs(len(options) - 2 * n) if balanced else 0, i))
    return min(splits)[1]


def paths(options, balanced=True, prefix=()):
    if len(options) == 1:
        yield options[0], prefix
        return
    i = choose(options, balanced)
    for c in "xy":
        yield from paths(
            tuple(o for o in options if o[i] == c), balanced, prefix + (i + 1,)
        )


def one_wrong(options, answer, position):
    """Flip one query on the reference path. Answer any subsequent queries faithfully."""
    while len(options) > 1:
        i = choose(options, True)
        options = tuple(
            o for o in options if (o[i] != answer[i]) == (i + 1 == position)
        )
    return sum(c != d for c, d in zip(options[0], answer, strict=True))


def run():
    print(
        "table letters kept left_path balanced_path balanced_questions min-max balanced_sum left_sum errors_per_one_wrong_reply"
    )
    for tree, ids in tr.corpus().items():
        orig = "".join(s for _, _, s in tr.sites(tree))
        options = survivors(tree)
        assert orig in options and "yx" * (len(orig) // 2) in options
        policies = [dict(paths(options, b)) for b in (False, True)]
        left, balanced = policies
        n = [len(v) for v in balanced.values()]
        print(
            ",".join(ids),
            len(orig),
            len(options),
            len(left[orig]),
            len(balanced[orig]),
            ",".join(map(str, balanced[orig])),
            f"{min(n)}-{max(n)}",
            sum(n),
            sum(map(len, left.values())),
            ",".join(str(one_wrong(options, orig, k)) for k in balanced[orig]),
        )


if __name__ == "__main__":
    run()
