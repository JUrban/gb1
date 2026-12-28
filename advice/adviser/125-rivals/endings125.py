"""Exploratory suffix baseline, chosen after inspecting the primary results."""

import json
from collections import Counter
from fractions import Fraction

import score125 as s

r = s.r


def choices(slates, book, excluded):
    def pages(w, p):
        return len(
            {
                q
                for q, _ in book.locations.get(w, ())
                if q not in excluded and r.c.s.distant(q, p)
            }
        )

    for x in slates:
        p = x.spot[0]
        words = tuple(v for v in x.anywhere if r.c.a.tr.ending_only(x.current, v))
        if not words:
            continue

        def candidate(v, old=x.current, page=p):
            return s.distance(old, v), -pages(v, page), v

        rival = min(words, key=candidate)
        support = pages(rival, p)
        if not support:
            raise ValueError("candidate has no donor")
        ratio = Fraction(support, 1 + pages(x.current, p))
        yield -ratio, r.tie(x.spot), x.spot, rival, words


def evaluate(xs, letters, refs, inherited):
    xs = sorted(xs)
    out = {}
    known = {k: alt for k, (_, alt, _) in inherited.items()}
    for limit in (10, 25, 50, len(xs)):
        selected = xs[:limit]
        result = [
            (k, letters[k[:2]].final[k[2]], v, s.gain(letters, k, v, refs))
            for _, _, k, v, _ in selected
        ]
        hits = Counter((w, v) for k, w, v, g in result if g > 0)
        out[str(limit) if limit < len(xs) else "all"] = {
            "n": len(selected),
            "fix": sum(hits.values()),
            "fix_pairs": len(hits),
            "largest_fix_group": max(hits.values(), default=0),
            "fix_pages": len({k[0] for k, w, v, g in result if g > 0}),
            "harm": sum(g < 0 for _, _, _, g in result),
            "tie": sum(g == 0 for _, _, _, g in result),
        }
    out["inherited"] = {
        "available": sum(known.get(k) in options for _, _, k, v, options in xs),
        "single_option_available": sum(
            (known.get(k),) == options for _, _, k, v, options in xs
        ),
        "selected": sum(known.get(k) == v for _, _, k, v, _ in xs),
    }
    return out


def report():
    letters, book, panels, refs, inherited = s.data()
    pages = {p for p, _ in letters}
    out = {}
    for label, slates in panels.items():
        excluded = pages if label == "disjoint" else set()
        xs = list(choices(slates, book, excluded))
        out[label] = evaluate(xs, letters, refs, inherited)
        broad = {x.spot: x.wide.word for x in slates if x.wide}
        paired = Counter(
            (broad[k] == inherited[k][1], v == inherited[k][1])
            for _, _, k, v, words in xs
            if k in inherited and inherited[k][1] in words
        )
        out[label]["same_reachable_sites"] = {
            "both": paired[True, True],
            "only_suffix": paired[False, True],
            "only_wide": paired[True, False],
            "neither": paired[False, False],
        }
        out[label]["omit_predicates"] = evaluate(
            [t for t in xs if "prädikaten" != letters[t[2][:2]].final[t[2][2]]],
            letters,
            refs,
            inherited,
        )
    return out


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
