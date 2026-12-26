"""Frozen H41 formula-only prediction and H44 exact-copy controls."""

import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "66-repairs"))
from inverse66 import analyze, evaluate, inverse

from controls67 import (
    HIDE,
    PLAIN,
    PLANT,
    answer,
    copy_sets,
    index,
    read,
    restored,
    signs,
    token_body,
)


@cache
def parts(tree):
    """Multiset of all compound subtrees, preserving variable names and order."""
    if tree[0] == "var":
        return Counter()
    counts = Counter([tree])
    for child in tree[1:]:
        counts.update(parts(child))
    return counts


def similarity(a, b):
    left, right = parts(a), parts(b)
    return (a == b, Fraction(2 * (left & right).total(), left.total() + right.total()))


def rank(trees, examples):
    best = {
        t: max((similarity(t, e) for e in examples), default=(False, Fraction(0)))
        for t in trees
    }
    top = max(best.values())
    return {t for t, score in best.items() if score == top}


def credit(winners, key):
    return Fraction(int(key in winners), len(winners))


def galleries(text, units, omit):
    page_unit = {p: u for u, pages in units.items() for p in pages}
    out = {u: set() for u in units}
    for addr, tex in text.items():
        if addr not in omit and addr[0] in page_unit:
            tree = analyze(tex)[0]
            if tree and parts(tree):
                out[page_unit[addr[0]]].add(tree)
    return out


def predictions(damaged, examples):
    """No access to original, intervention type, position, or reader output."""
    trees = {analyze(e.text)[0] for e in inverse(damaged)}
    return trees, {u: rank(trees, g) for u, g in examples.items()}


def opportunity(sets):
    return {"repeat": int(bool(sets[0])), "repeat_arrow": int(bool(sets[1]))}


def short(totals):
    return {
        k: round(float(v), 6) if isinstance(v, Fraction) else v
        for k, v in totals.items()
    }


def tally(records, by):
    out = defaultdict(Counter)
    for row in records:
        for group in ["all", *by(row)]:
            out[group].update({k: v for k, v in row.items() if not isinstance(v, str)})
            out[group]["n"] += 1
    return {k: short(d) for k, d in out.items()}


def h41(text, layer, batch):
    pool = galleries(text, index(PLANT), {x.address for x in batch})
    copies = copy_sets(text, batch)
    rows = []
    for x in batch:
        trees, chosen = predictions(x.damage, pool)
        local = chosen[x.unit]
        gold = analyze(x.original)[0]
        assert gold in trees
        away = sum(credit(v, gold) for k, v in chosen.items() if k != x.unit) / (
            len(pool) - 1
        )
        m = evaluate(x.damage, x.original, x.kind)
        assert not m["miss"] and m["trees"] == len(trees)
        rows.append(
            dict(
                item=x.label,
                unit=x.unit,
                layer=layer[x.address],
                kind=x.kind,
                **opportunity(copies[x.address]),
                **m,
                restored=int(restored(x)),
                local=credit(local, gold),
                away=away,
                original_local=int(gold in pool[x.unit]),
                tied=int(len(local) > 1),
                tied_correct=int(len(local) > 1 and gold in local),
                one_right=int(local == {gold}),
                one_wrong=int(len(local) == 1 and gold not in local),
            )
        )
    return {
        "by": tally(
            rows,
            lambda r: [
                r["kind"],
                r["layer"],
                "ambiguous" if r["trees"] > 1 else "unique",
                "repeat" if r["repeat"] else "no_repeat",
                r["unit"],
            ],
        ),
        "items": [
            short(
                {
                    k: r[k]
                    for k in (
                        "item",
                        "layer",
                        "kind",
                        "repeat",
                        "repeat_arrow",
                        "trees",
                        "unique_score",
                        "query",
                        "local",
                        "away",
                        "tied",
                    )
                }
            )
            for r in rows
        ],
    }


def classify(key, a, b):
    out = {}
    for i, label in enumerate(["strict", "arrow"]):
        want = signs(key, bool(i))
        hit_a = a is not None and a[i] == want
        hit_b = b is not None and b[i] == want
        both = a is not None and b is not None
        out.update(
            {
                label + "_ledger": int(hit_a),
                label + "_plain": int(hit_b),
                label + "_both": int(hit_a and hit_b),
                label + "_ledger_only": int(hit_a and not hit_b),
                label + "_plain_only": int(hit_b and not hit_a),
                label + "_agree_wrong_key": int(both and a[i] == b[i] and not hit_a),
            }
        )
    out["both_wrote"] = int(a is not None and b is not None)
    return out


def h44(text, batch):
    copies = copy_sets(text, batch)
    rows = []
    for x in batch:
        raw = token_body(x.original)
        assert raw
        a, b = answer(HIDE, x), answer(PLAIN, x)
        rows.append(
            dict(item=x.label, **opportunity(copies[x.address]), **classify(raw, a, b))
        )
    return {
        "by": tally(
            rows,
            lambda r: [
                "repeat" if r["repeat"] else "no_repeat",
                "repeat_arrow" if r["repeat_arrow"] else "no_repeat_arrow",
            ],
        ),
        "items": [
            {
                k: r[k]
                for k in (
                    "item",
                    "repeat",
                    "repeat_arrow",
                    "strict_ledger",
                    "strict_plain",
                    "arrow_ledger",
                    "arrow_plain",
                )
            }
            for r in rows
        ],
    }


if __name__ == "__main__":
    text, layer, planted, hidden = read()
    print(
        json.dumps(
            {"H41": h41(text, layer, planted), "H44": h44(text, hidden)},
            sort_keys=True,
            indent=2,
        )
    )
