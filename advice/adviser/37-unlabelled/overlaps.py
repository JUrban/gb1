"""Join saved locators to words only after fixing the comparisons."""

import json
from itertools import combinations

from pairs import HERE, MODES, folds_data, samples

# isort: split

from agrees import machine
from echoes import grams
from experiment import score


def references():
    groups = samples()
    known = set(groups["development"])
    refs = {
        tuple(rec["key"]): score.words(rec["ref"])
        for _, batch in folds_data()
        for rec, _, _ in batch
        if tuple(rec["key"]) in known
    }
    u = machine()
    if set(refs) != set(groups["development"]) or set(u) - set(groups["gaps"]):
        raise ValueError("unexpected key")
    return {"development": refs, "gaps": u}


def overlap(rows, words):
    index = {}
    for k in rows:
        if k not in words:
            continue
        line = dict(enumerate(words[k]))
        index[k] = [
            {g for g in grams(line, n) if max(map(len, g)) >= 5} for n in (2, 3)
        ]

    def hit(a, b):
        if a not in index or b not in index:
            return None
        return tuple(bool(x & y) for x, y in zip(index[a], index[b], strict=True))

    return hit


def counts(values):
    compared = [v for v in values if v is not None]
    return {
        "n": len(values),
        "readings": len(compared),
        "pairs": sum(v[0] for v in compared),
        "triples": sum(v[1] for v in compared),
    }


def evaluate(rows, words, ranking):
    hit = overlap(rows, words)
    allowed = set(rows)
    out = {
        "missing": sum(k not in words for k in rows),
        "empty": sum(k in words and not words[k] for k in rows),
    }
    out["all"] = counts([hit(a, b) for a, b in combinations(rows, 2) if a[0] != b[0]])
    for tag in MODES:
        used = set()
        results = []
        for p, r, _, q, s, _, _ in ranking[tag]["top"]:
            a, b = (p, r), (q, s)
            if not {a, b} <= allowed or used & {a, b} or p >= q:
                raise ValueError("invalid or reused row")
            used.update((a, b))
            results.append(hit(a, b))
        out[tag] = {
            "10": counts(results[:10]),
            "20": counts(results),
            "pattern": "".join(
                "-" if v is None else "3" if v[1] else "2" if v[0] else "."
                for v in results
            ),
        }
    return out


if __name__ == "__main__":
    table = json.loads((HERE / "pairs.json").read_text())
    refs = references()
    print(
        json.dumps(
            {
                tag: evaluate(rows, refs[tag], table[tag])
                for tag, rows in samples().items()
            },
            indent=2,
        )
    )
