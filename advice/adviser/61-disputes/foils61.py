"""Learn a set of alternatives from other folds, then count useful places and limits."""

import json
import sys
from collections import Counter, defaultdict

from panel61 import HERE, archive, select
from score61 import distance

sys.path.insert(0, str(HERE.parent / "13-choices"))
from compare import oracle

AUX = {("haben", "hat"), ("werden", "wird")}


def candidates(rows, sites, fold, minimum, aux=False):
    pages = defaultdict(set)
    for site in sites:
        f, p, _ = site.row
        if f == fold:
            continue
        text = rows[site.row]
        pair = tuple(sorted((text["chain"][site.i], text["a1"][site.j])))
        if not aux or pair in AUX:
            pages[pair].add(p)
    out = defaultdict(list)
    for (a, b), sources in sorted(pages.items()):
        if len(sources) >= minimum:
            out[a].append(b)
            out[b].append(a)
    return dict(out)


def ceiling(ref, hyp, offers):
    slots = [[[word]] + [[x] for x in offers.get(i, ())] for i, word in enumerate(hyp)]
    return oracle(ref, slots, infix=False)


def stats(ref, hyp, offers):
    before = distance(hyp, ref)
    after = ceiling(ref, hyp, offers)
    assert 0 <= before - after <= len(offers)
    useful = sum(ceiling(ref, hyp, {i: words}) < before for i, words in offers.items())
    return Counter(
        questions=len(offers),
        rivals=sum(map(len, offers.values())),
        useful=useful,
        rows=int(bool(offers)),
        saved=before - after,
    )


def run(rows, refs, groups, minimum, aux=False):
    index = {f: candidates(rows, groups["dispute"], f, minimum, aux) for f in (0, 1, 2)}
    typ = {(q.row, q.i): tag for tag, sites in groups.items() for q in sites}
    assert len(typ) == sum(map(len, groups.values()))
    out = {
        s: Counter(questions=0, rivals=0, useful=0, rows=0, saved=0)
        for s in (
            "all",
            "initial",
            "interior",
            "same",
            "dispute",
            "other",
            "same_initial",
            "same_interior",
        )
    }
    for key, reading in rows.items():
        hyp = reading["chain"]
        alternatives = index[key[0]]
        offers = defaultdict(dict)
        for i, w in enumerate(hyp):
            if w not in alternatives:
                continue
            pos = "interior" if i else "initial"
            group = typ.get((key, i), "other")
            tags = ["all", pos, group]
            if group == "same":
                tags.append("same_" + pos)
            for tag in tags:
                offers[tag][i] = alternatives[w]
        for tag, choices in offers.items():
            out[tag].update(stats(refs[key], hyp, choices))
    return out


def report():
    rows, refs = archive(scoring=True)
    groups, _ = select(rows, "a1")
    return {
        "row_count": len(rows),
        "tokens": sum(len(v["chain"]) for v in rows.values()),
        "errors": sum(distance(v["chain"], refs[k]) for k, v in rows.items()),
        "policy": {
            name: run(rows, refs, groups, n, aux)
            for name, n, aux in (
                ("any", 1, False),
                ("repeated", 2, False),
                ("aux", 1, True),
                ("aux_repeated", 2, True),
            )
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
