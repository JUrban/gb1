"""Exploratory test of which forms are possible without identifying the correct one."""

import json
from collections import Counter, defaultdict

from transfer import ROOT, banks, best, distance, folds_data, load, score, sheet

from htr.signs import _END  # isort: skip

END = ("", *_END)


def variants(w):
    # This intentionally overgenerates. "der" has no shorter core but can grow a suffix.
    if not w.isalpha():
        return set()
    return {
        w[: len(w) - len(old)] + new
        for old in END
        if w.endswith(old) and len(w) - len(old) >= 3
        for new in END
    } - {w}


def evaluate(h, r, pairs, local, far, training, counts):
    alts = {x: variants(x) for x in h}
    base = distance(h, r)
    assert best(h, r, alts) <= base
    full = {x: alts[x] | set(pairs.get(x, ())) for x in h}

    def restrict(vocab):
        return {x: v & vocab for x, v in alts.items()}

    for name, b in [
        ("ending", alts),
        ("pairs", pairs),
        ("union", full),
        ("local", restrict(local)),
        ("distant", restrict(far)),
        ("same_fold", restrict(local | far)),
        ("training", restrict(training)),
    ]:
        options = sum(len(b.get(x, ())) for x in h)
        savings = base - best(h, r, b)
        assert 0 <= savings <= options
        counts[name].update(
            errors=base,
            options=options,
            slots=sum(bool(b.get(x)) for x in h),
            saved=savings,
        )
        if name == "ending" and savings:
            counts[name]["rows_helped"] += 1


def run():
    blocks = {
        page: i
        for i, chunk in enumerate(load(ROOT / "config/folds.json")["chunks"])
        for page in chunk
    }
    result = {}
    for f, records in folds_data():
        rows = {
            tuple(t["key"]): [
                score.words(t[field]) for field in ("first", "ref", "strict")
            ]
            for t, _, _ in records
        }
        stats = {stage: defaultdict(Counter) for stage in ("first", "strict")}
        cache = {}
        for k, (h, r, after) in sorted(rows.items()):
            sets = banks(rows, k, blocks)
            if k[0] not in cache:
                cache[k[0]] = sheet(
                    (rows[i][0], rows[i][1]) for i in sets["other_pages"]
                )
            _, pairs, training = cache[k[0]]
            for j, stage in [(0, "first"), (2, "strict")]:
                local = {w for i in sets["local_rows"] for w in rows[i][j]}
                far = {w for i in sets["far_pages"] for w in rows[i][j]}
                evaluate(rows[k][j], r, pairs, local, far, training, stats[stage])
        result[f] = stats
    total = defaultdict(Counter)
    for f, stats in result.items():
        for stage, groups in stats.items():
            for n, c in groups.items():
                total[stage + "/" + n].update(c)
    return {"total": total, "folds": result}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
