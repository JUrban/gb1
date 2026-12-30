"""Compare assignments on one line, a list, and parallel lists."""

from itertools import permutations

import numpy as np

from terms153 import MAIN, PARTNER, ROWS, answers, matrices


def edges(s, ids, hide=False):
    """One column per orientation, one row per possible substitution."""
    a, b, *args = ids
    u, v = np.split(np.array(args), 2)
    if hide:
        return np.column_stack((s[a, u], s[b, u]))
    same = s[u, v]
    return (same.sum() - same)[:, None] + np.column_stack(
        (s[a, u] + s[b, v], s[b, u] + s[a, v])
    )


def lists(s, indices, *, swap=False, hide=None):
    tables = {}
    least = {}
    for page, rows in ROWS.items():
        cells = []
        disagreement = []
        for row in rows:
            ids = indices[page, row].copy()
            if swap and page in MAIN:
                other = rows[1 - rows.index(row)]
                ids[:2] = indices[page, other][:2]
            cells.append(edges(s, ids, hide == (page, row)))
            if hide != (page, row):
                disagreement.append(-s[tuple(np.split(ids[2:], 2))])
        tables[page] = np.stack(cells)
        if len(disagreement) == len(rows):
            least[page] = np.stack(disagreement)
    return tables, least


def optimum(table, first=None):
    """Return every optimal injection in lexical order. Positions start at zero."""
    n, k = table.shape
    choices = [
        order
        for order in permutations(range(k), n)
        if first is None or order[0] == first
    ]
    values = [sum(table[i, j] for i, j in enumerate(order)) for order in choices]
    high = max(values)
    return [
        order
        for order, value in zip(choices, values, strict=True)
        if abs(value - high) < 1e-12
    ]


def variants(tables, least):
    best = {p: t.max(2) for p, t in tables.items()}
    pooled = best.copy()
    pooled[55] = pooled[57] = best[55] + best[57]
    for p, t in tables.items():
        yield (
            p,
            {
                "first": (0,) * len(t),
                "order": tuple(range(len(t))),
                "least": tuple(least[p].argmax(1)),
                "forward": tuple(t[:, :, 0].argmax(1)),
                "local": tuple(best[p].argmax(1)),
                "list": optimum(best[p])[0],
                "parallel": optimum(pooled[p])[0],
            },
        )


def accuracy(guesses, truth, pages):
    for method in guesses[pages[0]]:
        right = whole = 0
        pattern = []
        for p in pages:
            actual = truth[p]
            pred = guesses[p][method]
            right += sum(a == b for a, b in zip(pred, actual, strict=True))
            whole += int(pred == actual)
            pattern.append("".join(str(int(i) + 1) for i in pred))
        print(method, right, whole, *pattern)


def missing(s, indices, truth, pages):
    """Withhold one result. A first-position reply constrains only later trials."""
    out = {tag: [] for tag in ("local", "list", "parallel", "reply")}
    for page in pages:
        for i, row in enumerate(ROWS[page]):
            tables, _ = lists(s, indices, hide=(page, row))
            t = tables[page].max(2)
            pair = t if page not in PARTNER else t + tables[PARTNER[page]].max(2)
            out["local"].append((page, i, tuple(np.flatnonzero(t[i] == t[i].max()))))
            for label, matrix in [("list", t), ("parallel", pair), ("reply", t)]:
                if label == "reply" and (i == 0 or truth[page][0] is None):
                    continue
                solutions = optimum(
                    matrix, truth[page][0] if label == "reply" else None
                )
                out[label].append((page, i, tuple(sorted({v[i] for v in solutions}))))
    return out


def show_missing(out, truth):
    for tag, items in out.items():
        hits = sum(picks == (truth[p][i],) for p, i, picks in items)
        ties = sum(len(picks) > 1 for _, _, picks in items)
        print(
            "hide",
            tag,
            hits,
            len(items),
            "ties",
            ties,
            "miss or tie",
            [(p, i + 1) for p, i, options in items if options != (truth[p][i],)],
        )


def report(batches):
    targets = {}
    for addr, terms, answer in answers():
        targets[addr] = answer[0] if answer is not None else None
        print(addr, *["".join(t) for t in terms], answer and (answer[0] + 1, answer[1]))
    truth = {p: tuple(targets[p, n] for n in ns) for p, ns in ROWS.items()}
    for dx, s, indices in batches:
        print("shift", dx)
        for swap in (False, True):
            tables, least = lists(s, indices, swap=swap)
            predictions = dict(variants(tables, least))
            print("swap equality", swap)
            accuracy(predictions, truth, MAIN)
            if not swap:
                show_missing(missing(s, indices, truth, MAIN), truth)
                print("prime control")
                accuracy(predictions, truth, [109])
                show_missing(missing(s, indices, truth, [109]), truth)


if __name__ == "__main__":
    report(matrices())
