"""Run the frozen comparison, printing only aggregate results and primary traces."""

from collections import Counter, defaultdict
from math import prod

import numpy as np

import chains158 as c
import read158 as r


def without_ink(factors, key):
    count = prod(len(values) for slots, values in factors)
    fixed = []
    expected = 0
    for slots, values in factors:
        for slot, col in zip(slots, values.T, strict=True):
            if col.min() == col.max():
                fixed.append(int(slot) + 1)
            if slot in r.CLEAR:
                expected += np.mean(col == key[slot])
            else:
                print("unscored", slot + 1, "available", np.unique(col))
    print("tables", count, "forced", sorted(fixed), "mean", round(float(expected), 4))


def measurement(key, initial, result, trace):
    asked = {i for i, *_ in trace}
    assert asked <= set(r.CLEAR) and all(result[i] == key[i] for i in asked)
    wrong = {i for i in r.CLEAR if initial[i] != key[i]}
    remaining = {i for i in r.CLEAR if result[i] != key[i]}
    direct = len(wrong & asked)
    fixed = len(wrong - remaining - asked)
    broken = len(remaining - wrong)
    assert len(remaining) == len(wrong) - direct - fixed + broken
    return (
        len(r.CLEAR) - len(remaining),
        not remaining,
        direct,
        fixed,
        broken,
        len(asked),
    )


def display(values):
    return "".join(str(i) for i in values)


def compare(images, preserve, spaces):
    key = r.reference()
    records = defaultdict(list)
    disputed = defaultdict(Counter)
    for rows, scores in r.galleries(images, preserve):
        local = scores.argmax(axis=1)
        assert np.all((scores == scores.max(axis=1, keepdims=True)).sum(axis=1) == 1)
        results = [("local", local, local, ())]
        for group, factors in spaces.items():
            path = r.question_paths(factors, scores, key)
            _, base, _ = next(path)
            results.append((group, base, base, ()))
            results.extend((group + "-" + name, base, x, tr) for name, x, tr in path)
            delta = measurement(key, local, base, ())
            records[group + "-vs-local"].append(delta)
        for name, base, x, tr in results:
            m = measurement(key, base, x, tr)
            records[name].append(m)
            disputed[name][display(x[list(r.t.UNCERTAIN)])] += 1
            if rows == r.PRIMARY:
                print(
                    name,
                    display(x),
                    m[0],
                    [
                        (
                            i + 1,
                            round(float(gap), 5),
                            int(was),
                            int(key[i]),
                            int(sum(a[j] == key[j] for j in r.CLEAR)),
                        )
                        for i, gap, was, a in tr
                    ],
                )
    print(
        "method / matches sum, all, direct, other fixes, harms, replies / mean, min, max / disputed"
    )
    for name, stats in records.items():
        assert len(stats) == 72
        numbers = np.array(stats)
        first = numbers[:, 0]
        print(
            name,
            numbers.sum(axis=0).tolist(),
            round(float(first.mean()), 4),
            min(first),
            max(first),
            dict(disputed[name]),
        )
    return records


if __name__ == "__main__":
    raw = c.factors()
    spaces = {"proof": raw, "style": tuple(map(c.conventional, raw))}
    print("reference in eighths", display(r.reference()))
    for fs in spaces.values():
        without_ink(fs, r.reference())
    images = r.d.l.masks()
    for keep in (False, True):
        print("preserve", keep)
        compare(images, keep, spaces)
