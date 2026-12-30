"""Report agreement, paired changes, and opportunities for real questions."""

import numpy as np

import centre144 as c


def delta(old, new, y, ok):
    a, b = old == y, new == y
    return [int((ok & ~a & b).sum()), int((ok & a & ~b).sum())]


def stats(y, ok, now, later):
    return [int(((z == y) & ok).sum()) for z in (now, later)] + delta(now, later, y, ok)


def full_gallery(sites, matrices, y, patterns):
    old = y[c.gallery(matrices["full"], sites)]
    for name, sim in matrices.items():
        match = c.gallery(sim, sites)
        pred = y[match]
        wrong = pred != y
        print(
            "gallery",
            name,
            int((~wrong).sum()),
            len(y),
            delta(old, pred, y, np.ones(len(y), bool)),
        )
        if patterns is not None:
            same = patterns[match] == patterns
            both = patterns == 3
            mask, rank = c.hard(sim, sites, y, patterns)
            print(
                "wrong same brackets, both, #both, wrong both",
                *(
                    int(k.sum())
                    for k in (wrong & same, wrong & same & both, both, wrong & both)
                ),
            )
            print("hard WTL", *(int((mask & (rank == j)).sum()) for j in (1, 0, -1)))


def report(sites, y, matrices, slots=None):
    order = c.stream.indexed(sites)
    policies = c.policies(matrices, sites)
    eligible = c.keep(len(y), [q for q, _ in policies.values()])
    print("N", len(y), "photographs", len(order), "eligible", int(eligible.sum()))
    if slots is None:
        other = c.stream.pass_once(matrices["full"], y, order, "unfamiliar")[0]
        base = policies["full", False][0]
        keep = c.keep(len(y), [base, other])
        print("143 fixed", int(keep.sum()))
        for name, sim in matrices.items():
            now, later = c.predict(sim, order, y, base)
            print("143", name, stats(y, keep, now, later))
    old = c.predict(matrices["full"], order, y, policies["full", False][0])[1]
    for policy, (qs, fallback) in policies.items():
        print(
            "ask",
            policy,
            "fallbacks",
            len(fallback),
            "covered",
            int((np.isin(y, y[qs]) & eligible).sum()),
        )
        if slots is None:
            print(
                "66",
                [
                    (sites[i].x, sites[i].y, str(y[i]))
                    for i in qs
                    if sites[i].page == 66
                ],
            )
        else:
            print("questions", [(slots[i], str(y[i])) for i in qs])
        for name, sim in matrices.items():
            now, later = c.predict(sim, order, y, qs)
            print(
                name,
                stats(y, eligible, now, later),
                "vs old",
                delta(old, later, y, eligible),
            )
        if slots is not None:
            for source in ("c", "f"):
                labels = c.archived_labels(slots, source)
                print(
                    source,
                    labels[qs].tolist(),
                    stats(
                        y, eligible, *c.predict(matrices[policy[0]], order, labels, qs)
                    ),
                )
    full_gallery(
        sites, matrices, y, None if slots is not None else c.typed_patterns(sites)
    )


def main():
    for sites, y, slots in [(*c.r.inventory(), None), c.diagrams()]:
        x = c.r.crops(sites)
        report(sites, y, c.similarities(x), slots)


if __name__ == "__main__":
    main()
