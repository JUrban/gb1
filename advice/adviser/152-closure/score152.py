"""Decode without target names. Score paired letter, formula and photograph changes."""

from collections import defaultdict
from functools import lru_cache
from itertools import permutations, product

import numpy as np

from ink152 import ABC, SHIFTS, scores
from select152 import f, material

METHODS = ("ink", "distinct", "closed", "cycle", "fixed")


@lru_cache(None)
def candidates(k, n):
    """Distinct declarations, arguments use each and only those names."""
    prefixes = np.array(list(permutations(range(len(ABC)), k)))
    closed = np.array(
        [
            (*d, *a)
            for d in prefixes
            for a in product(sorted(d), repeat=n - k)
            if set(d) == set(a)
        ]
    )
    return prefixes, closed


def best(readings, options):
    totals = readings[:, np.arange(options.shape[1]), options].sum(axis=2)
    return options[totals.argmax(axis=1)]


def decode(k, readings):
    """Each batch item is a complete formula. Last dimension indexes x,y,z."""
    _, n, alphabet = readings.shape
    if k not in (2, 3) or alphabet != 3 or n < 2 * k or not np.isfinite(readings).all():
        raise ValueError("unsupported dimensions or invalid scores")
    decl, closed = candidates(k, n)
    fixed = closed[(closed[:, :k] == np.arange(k)).all(axis=1)]
    ink = readings.argmax(axis=2)
    distinct = ink.copy()
    distinct[:, :k] = best(readings, decl)
    cycle = np.broadcast_to(np.arange(n) % k, ink.shape)
    return dict(
        zip(
            METHODS,
            [ink, distinct, best(readings, closed), cycle, best(readings, fixed)],
            strict=True,
        )
    )


def string(v):
    return "".join(ABC[i] for i in v)


def evaluate(cases, keys, score_array, show=False):
    table = []
    start = 0
    for c in cases:
        names = keys[c.addr]
        # Anything outside the three-name alphabet is necessarily missed.
        truth = np.array([ABC.find(ch) for ch in names])
        pred = decode(c.k, score_array[:, start : start + c.n])
        start += c.n
        equal = {m: result == truth for m, result in pred.items()}
        if show:
            print(c.addr, c.layer, names, *[string(v[0]) for v in pred.values()])
        table.append((c, equal))
    if start != score_array.shape[1]:
        raise ValueError("unexpected number of slots")
    return table


def summary(table):
    results = {}
    base = np.concatenate([row["ink"] for _, row in table], axis=1)
    for m in METHODS:
        hits = np.concatenate([row[m] for _, row in table], axis=1)
        whole = np.stack([row[m].all(axis=1) for _, row in table], axis=1)
        results[m] = np.stack(
            [hits.sum(1), (hits & ~base).sum(1), (~hits & base).sum(1), whole.sum(1)],
            axis=1,
        )
    return results


def shuffled(cases, keys, x, n=1000):
    rng = np.random.default_rng(152)
    chunks = []
    start = 0
    for c in cases:
        positions = np.array(
            [
                list(range(c.k)) + list(rng.permutation(np.arange(c.k, c.n)))
                for _ in range(n)
            ]
        )
        chunks.append(x[start + positions])
        start += c.n
    return summary(evaluate(cases, keys, np.concatenate(chunks, axis=1)))


def diagnostics(cases, keys):
    for c in cases:
        s = keys[c.addr]
        prefix, args = s[: c.k], s[c.k :]
        flags = []
        if len(set(prefix)) < c.k:
            flags.append("duplicate")
        if set(prefix) != set(args):
            flags.append("different sets")
        if set(s) - set(ABC):
            flags.append("outside xyz")
        if flags:
            print(c.addr, s, *flags)


def compare_fallback(cases, keys, values):
    """Post hoc control. On a violation, throw out *all* evidence for that span."""
    for dx, x in zip(SHIFTS, values, strict=True):
        rescued = []
        lost = []
        different = []
        triggered = letters = exact = 0
        offset = 0
        for c in cases:
            pred = decode(c.k, x[None, offset : offset + c.n])
            offset += c.n
            ink = string(pred["ink"][0])
            prefix = ink[: c.k]
            consistent = len(set(prefix)) == c.k and set(prefix) == set(ink[c.k :])
            fallback = ink if consistent else string(pred["cycle"][0])
            triggered += int(not consistent)
            closed = string(pred["closed"][0])
            truth = keys[c.addr]
            if fallback != closed:
                different.append(c.addr)
            letters += sum(a == b for a, b in zip(fallback, truth, strict=True))
            exact += int(fallback == truth)
            if ink != truth and closed == truth:
                rescued.append(c.addr)
            if ink == truth and closed != truth:
                lost.append(c.addr)
        print(
            "fallback",
            dx,
            triggered,
            letters,
            exact,
            "differs",
            different,
            "closed rescues",
            rescued,
            "losses",
            lost,
        )


def sensitivity(cases, keys, values):
    """After the main comparison. Freeze predictions. Vary references or strata only."""
    alternate = dict(keys)
    for addr, orig, new, phrase in [
        ("60.05/1", "xxxy", "xyxy", "second quantifier as **y**"),
        ("123.10/1", "xyxyxy", "xyxyyx", "second relation as **y, x**"),
    ]:
        page = int(addr.split(".")[0])
        note = f.ROOT / f"edition/pages/p{page:03}.md"
        if keys[addr] != orig or phrase not in note.read_text():
            raise ValueError("review the reference alternatives")
        alternate[addr] = new
    omit = f.pages()[80]
    for label, reference in [("original", keys), ("alternate", alternate)]:
        table = evaluate(cases, reference, values)
        print(
            label,
            "closed only vs fixed",
            [
                c.addr
                for c, r in table
                if r["closed"][0].all() and not r["fixed"][0].all()
            ],
        )
        print(
            label,
            "fixed only vs closed",
            [
                c.addr
                for c, r in table
                if r["fixed"][0].all() and not r["closed"][0].all()
            ],
        )
        for tag, keep in [
            ("overall", table),
            ("T", [(c, r) for c, r in table if c.layer == "T"]),
            ("cycle fails", [(c, r) for c, r in table if not r["cycle"][0].all()]),
            ("without page 80 photo", [(c, r) for c, r in table if c.photo != omit]),
        ]:
            print(
                label, tag, len(keep), "formulas", sum(c.n for c, r in keep), "letters"
            )
            print({m: v[0, [0, 3]].tolist() for m, v in summary(keep).items()})


def report(cases, keys, values):
    print("address layer key", *METHODS)
    table = evaluate(cases, keys, values, show=True)
    diagnostics(cases, keys)
    for layer in ["T", "M", "all"]:
        items = [(c, r) for c, r in table if c.layer == layer or layer == "all"]
        print(
            layer, len(items), sum(c.n for c, _ in items), "letters fixes harms exact"
        )
        for m, v in summary(items).items():
            print(m, v[0] if layer != "all" else v.tolist())
    photos = defaultdict(list)
    for c, row in table:
        photos[c.photo].append((c, row))
    deltas = []
    for group in photos.values():
        result = summary(group)
        delta = result["closed"][:, [0, 3]] - result["ink"][:, [0, 3]]
        if np.any(delta):
            print(sorted({c.page for c, _ in group}), delta.tolist())
        deltas.append(delta)
    print("shifts", SHIFTS, "letters,exact")
    d = np.array(deltas)
    for sign in [1, 0, -1]:
        print(sign, (np.sign(d) == sign).sum(0).tolist())
    compare_fallback(cases, keys, values)
    sensitivity(cases, keys, values)
    print("permutations")
    for m, v in shuffled(cases, keys, values[0]).items():
        print(
            m,
            v.mean(0).round(3),
            "letter and exact 2.5%,97.5%",
            np.quantile(v[:, [0, 3]], [0.025, 0.975], axis=0).tolist(),
        )


if __name__ == "__main__":
    cases, keys = material()
    report(cases, keys, scores(cases))
