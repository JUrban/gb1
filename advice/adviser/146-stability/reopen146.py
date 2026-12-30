"""Post-score demonstration. Ask about both terms of a stable contradiction."""

import numpy as np

import ink146 as ink
from repeat146 import crop, fixed_stats
from stable146 import invariant


def pairs(slots, operators, ok, stable):
    """Receive only operator and complement bits, never the true names."""
    index = {k: i for i, k in enumerate(slots)}
    for k, (operator, bits) in sorted(operators.items()):
        ids = [index[k, j] for j in (0, 1)]
        if not ok[ids].all() or (stable[ids] == "").any():
            continue
        a, b = stable[ids]
        flag = operator == "+" and a == b and bits[0] != bits[1]
        yield k, ids, flag


def delta(old, new, y, ok):
    return [
        int((ok & (old != y) & (new == y)).sum()),
        int((ok & (old == y) & (new != y)).sum()),
    ]


def review(panel):
    sites, _, slots = ink.c.diagrams()
    q = panel.questions
    y, ok = panel.y, panel.recipients
    rows = np.array([s.row for s in sites])
    _, forms, _ = ink.c.ends.reader.logic132.read()
    operators = {
        k: (
            ink.c.r.optical.operator(form),
            tuple(a.islower() for a in ink.c.ends.terms(form)),
        )
        for k, form in forms.items()
        if len(form) == 3
    }
    matrices = dict(ink.methods(panel))
    wide, thin = [
        invariant(crop(matrices[v][:, q], 2), y[q])
        for v in ("wide-five", "narrow-five")
    ]
    stable = np.where(wide == thin, wide, "")
    sim = matrices["both-five"][:, :, 5]
    old = ink.p.read(sim, q, y[q])
    labels = {r: ink.c.archived_labels(slots, r) for r in ("c", "f")}
    results = []
    print(
        "formula, flag, stable, reply, archives, n, before, after, fixes, harms, other row n/fixes/harms"
    )
    for k, ids, flag in pairs(slots, operators, ok, stable):
        keep = ok.copy()
        keep[ids] = False
        away = keep & (rows != rows[ids[0]])
        qs = np.r_[q, ids]
        new = ink.p.read(sim, qs, y[qs])
        fixes, harms = delta(old, new, y, keep)
        print(
            k,
            int(flag),
            "".join(stable[ids]),
            "".join(y[ids]),
            *("".join(a[ids]) or "--" for a in labels.values()),
            int(keep.sum()),
            int((keep & (old == y)).sum()),
            int((keep & (new == y)).sum()),
            fixes,
            harms,
            int(away.sum()),
            *delta(old, new, y, away),
        )
        results.append((k, flag, fixes - harms))
        if flag:
            print(
                "by page, fixes/harms",
                [
                    (
                        page,
                        delta(
                            old,
                            new,
                            y,
                            keep & np.array([s.page == page for s in sites]),
                        ),
                    )
                    for page in sorted({s.page for s in sites})
                ],
            )
            print(
                "by true name, fixes/harms",
                [(str(a), delta(old, new, y, keep & (y == a))) for a in np.unique(y)],
            )
            # Descriptive checks after seeing the first pair's gain.
            for cols in (q, np.r_[q, ids[0]], np.r_[q, ids[1]], qs):
                table = matrices["both-five"][keep][:, cols]
                print(
                    "answered",
                    "".join(y[cols]),
                    "nominal / two / five",
                    *[
                        round(
                            float(fixed_stats(crop(table, r), y[cols], y[keep])[0]), 3
                        )
                        for r in (0, 2, 5)
                    ],
                )
    if len(results) > 1 and any(flag for _, flag, _ in results):
        first = next(k for k, flag, _ in results if flag)
        others = [d for k, _, d in results if k != first]
        print(
            "first",
            first,
            "other choices",
            len(others),
            "mean net",
            np.mean(others),
            "range",
            min(others),
            max(others),
        )
    return results


if __name__ == "__main__":
    review(ink.diagrams())
