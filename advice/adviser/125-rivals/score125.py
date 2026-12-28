"""Evaluate study 125 only after verifying the proposals and their order."""

import json
from collections import Counter

import rivals125 as r

c = r.c

from score122 import distance

MODES = ("joint", "wide", "frequent")
CUTS = (10, 25, 50)


def gain(letters, spot, word, refs):
    k = spot[:2]
    i = spot[2]
    old = letters[k].final
    alt = old[:i] + (word,) + old[i + 1 :]
    return distance(old, refs[k]) - distance(alt, refs[k])


def counts(pairs, letters, refs):
    scores = [gain(letters, k, v.word, refs) for k, v in pairs]
    donors = Counter(v.at[:2] for _, v in pairs)
    return {
        "n": len(pairs),
        "fix": scores.count(1),
        "harm": scores.count(-1),
        "tie": scores.count(0),
        "source_pages": len({k[0] for k, _ in pairs}),
        "fix_pages": len(
            {k[0] for (k, _), g in zip(pairs, scores, strict=True) if g > 0}
        ),
        "donor_rows": len(donors),
        "max_reuse": max(donors.values(), default=0),
    }


def boundary(pairs, mode, letters, refs, limit=25):
    """Diagnostic range of repairs across possible orders of tied review sites."""

    def rank(v):
        return (-v.pages,) if mode == "frequent" else v.rank()

    pivot = rank(pairs[min(len(pairs), limit) - 1][1])
    selected = [(k, v) for k, v in pairs if rank(v) < pivot]
    tied = [(k, v) for k, v in pairs if rank(v) == pivot]
    chosen = min(limit, len(pairs)) - len(selected)
    fixed = counts(selected, letters, refs)["fix"]
    extra = counts(tied, letters, refs)["fix"]
    return {
        "sharing_rank": len(tied),
        "needed": chosen,
        "min_fix": fixed + max(0, chosen - len(tied) + extra),
        "max_fix": fixed + min(chosen, extra),
    }


def budget(slates, letters, refs):
    out = {"n": len(slates)}
    for mode in MODES:
        pairs = r.order(slates, mode)
        out[mode] = {
            "missing": len(slates) - len(pairs),
            **{str(cut): counts(pairs[:cut], letters, refs) for cut in CUTS},
            "all": counts(pairs, letters, refs),
            "ties_at_25": boundary(pairs, mode, letters, refs),
        }
        if mode != "frequent":
            out[mode]["advantage"] = counts(
                [(k, v) for k, v in pairs if v.advantage > 0], letters, refs
            )
    return out


def historical(book, rows, refs):
    """Locate study 68's 93 inherited differences using its stricter vote test."""
    inherited = {}
    for row in rows:
        for site in c.a.sites(row.final, refs[row.page, row.line]):
            if c.a.vote(site, row.first) == c.a.vote(site, row.text) == "a":
                q = c.Contest(row.page, row.line, site, ())
                e = c.evidence(book, q)
                inherited[row.page, row.line, site.i] = (*site.pair, bool(e.spans))
    if len(inherited) != 93 or sum(q[2] for q in inherited.values()) != 27:
        raise ValueError("unexpected historical panel")
    return inherited


def coverage(slates, inherited):
    by_site = {x.spot: x for x in slates}

    def describe(cases):
        out = Counter()
        for k, (word, alt, _) in cases.items():
            out["n"] += 1
            if len(word) < 5:
                out["short_current"] += 1
                continue
            if by_site[k].current != word:
                raise ValueError("different reading")
            if len(alt) < 5:
                out["short_alternative"] += 1
                continue
            if not r.compatible(word, alt):
                out["prefix_reject"] += 1
                continue
            x = by_site[k]
            out["length_and_prefix_ok"] += 1
            out["wide_reachable"] += alt in x.anywhere
            out["joint_reachable"] += alt in x.together
            for mode in MODES:
                v = getattr(x, mode)
                out[mode + "_selected"] += bool(v and v.word == alt)
        return dict(out)

    return {
        "all": describe(inherited),
        "earlier_joint": describe({k: v for k, v in inherited.items() if v[2]}),
    }


def check_keys(letters, rows, refs):
    if (
        letters != {(x.page, x.line): r.Reading(x.first, x.text, x.final) for x in rows}
        or len(letters) != len(rows)
        or letters.keys() != refs.keys()
    ):
        raise ValueError("archive mismatch")


def assess(slates, letters, refs, inherited):
    out = budget(slates, letters, refs)
    out["coverage"] = coverage(slates, inherited)
    omit = [x for x in slates if x.spot[0] not in (87, 100)]
    out["omit_87_100"] = budget(omit, letters, refs)
    ref_sites = {
        x.spot: c.a.singles(letters[x.spot[:2]].final, refs[x.spot[:2]]).get(x.spot[2])
        for x in slates
    }
    out["matches"] = sum(
        refs[x.spot[:2]][j] == x.current
        for x in slates
        if (j := ref_sites[x.spot]) is not None
    )
    out["not_forced"] = sum(j is None for j in ref_sites.values())
    example = (87, 23, 0)
    out["origin"] = {}
    for mode in MODES:
        pairs = r.order(slates, mode)
        out["origin"][mode] = next(
            (
                {
                    "rank": i,
                    "offers_reference": v.word == inherited[example][1],
                    "donor_row": list(v.at[:2]),
                }
                for i, (k, v) in enumerate(pairs, 1)
                if k == example
            ),
            None,
        )
    return out


def data():
    letters, book = r.inputs(), c.index()
    pins = json.loads((r.HERE / "freeze.json").read_text())
    panels = {"all": r.build(letters, book), "disjoint": r.build(letters, book, True)}
    if {name: r.signature(xs) for name, xs in panels.items()} != pins:
        raise ValueError("reproduce the frozen searches before scoring")
    rows, keys = c.a.load()
    refs = {(p, t): v for (_, p, t), v in keys.items()}
    check_keys(letters, rows, refs)
    return letters, book, panels, refs, historical(book, rows, refs)


def report():
    letters, book, panels, refs, inherited = data()
    return {
        "scored_pages": len({p for p, _ in letters}),
        "index_pages": len(book.keys),
        **{name: assess(xs, letters, refs, inherited) for name, xs in panels.items()},
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
