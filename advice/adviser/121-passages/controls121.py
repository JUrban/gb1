"""Follow-up at matched prose lengths and with available machine neighbours."""

import json
from collections import Counter

import passages121 as s

PAIRS = [
    ("before5", "before1"),
    ("wide5", "wide1"),
    ("wide5", "before5"),
    ("wide5", "after1"),
]
NAMES = sorted({n for pair in PAIRS for n in pair})


def prefix(book, disp):
    return tuple(w for loc in disp for w in book.visible[loc])


def location(tokens):
    first = {}
    for i, w in enumerate(tokens, 1):
        first.setdefault(w, i)
    return first


def compare(order, lengths, word, left, right, limit):
    size = min(lengths[left], lengths[right])
    if limit is not None:
        size = min(limit, size)
    return (
        int(order[left].get(word, size + 1) <= size),
        int(order[right].get(word, size + 1) <= size),
        size,
    )


def budget(book, views, records):
    tab = Counter()
    for t, _ in records:
        hits = views[t.key]
        tokens = {k: prefix(book, hits[k]) for k in NAMES}
        order = {k: location(v) for k, v in tokens.items()}
        lengths = {k: len(v) for k, v in tokens.items()}
        for limit in [160, None]:
            for a, b in PAIRS:
                name = f"{a}-{b}@{limit or 'shorter'}"
                left, right, size = compare(order, lengths, t.word, a, b, limit)
                tab[name, "words"] += size
                tab[name, "both"] += left and right
                tab[name, "left_only"] += left > right
                tab[name, "right_only"] += left < right
    return {
        label: {k: v for (l, k), v in tab.items() if l == label}
        for label in sorted({l for l, _ in tab})
    }


def boundary(w, tokens):
    if any(w in t and w != t for t in tokens):
        return "inside"
    if any(
        w == "".join(tokens[i:j])
        for i in range(len(tokens))
        for j in range(i + 2, len(tokens) + 1)
    ):
        return "joined"
    return "other"


def final(book, archive, records):
    # Only the source context is changed. Keep every destination from the first test.
    # Reuse the original index and weights, feeding it the new query stems.
    methods = NAMES + ["short1"]
    indices = {n: s.Index(book, n) for n in (1, 5)}
    queries = s.Pages(
        {
            k: s.words(archive[k].machine[2]) if k in archive else ts
            for k, ts in book.rows.items()
        }
    )
    counts = Counter()
    by_method = {m: Counter() for m in methods}
    for t, ranks in records:
        ts = s.words(archive[t.key].machine[2])
        why = boundary(t.word, ts)
        counts[why] += 1
        p, r = t.key
        keys = [(p, r + j) for j in s.OFFSETS["wide"] if (p, r + j) in archive]
        counts["available_neighbours"] += len(keys)
        counts["some_changed_stem"] += any(
            queries.stems[k] != book.stems[k] for k in keys
        )
        for name in methods:
            span = s.OFFSETS[name[:-1]]
            index = indices[int(name[-1])]
            views = index.lookup(p, queries.context(t.key, span))
            old = ranks[name][0] <= 8
            new = s.rank(book, t, views)[0] <= 8
            c = by_method[name]
            c["original"] += old
            c["original_other"] += old and why == "other"
            c["machine"] += new
            c["machine_other"] += new and why == "other"
            c["gained"] += new and not old
            c["lost"] += old and not new
    return {"queries": len(records), "counts": counts, "hits": by_method}


def joint_windows(book, source, alternatives):
    """Return all distant five-row starts displaying both supplied spellings."""
    pair = {w.casefold() for w in alternatives}
    if len(pair) != 2:
        raise ValueError("need two distinct spellings")
    return [
        (p, i)
        for (p, i), tokens in sorted(book.visible.items())
        if s.distant(p, source) and pair <= set(tokens)
    ]


def contrasts(book, views):
    words = {"erfüllt", "erfüllbar"}
    spans = joint_windows(book, 87, words)
    hits = {}
    for row in [23, 27]:
        for method in ("before1", "before5", "wide1", "wide5"):
            sought = words if row == 23 else {"folgen", "folgt"}
            hits[f"{row}_{method}"] = [
                (j, p, r, w)
                for j, (p, r) in enumerate(views[87, row][method], 1)
                for w in sorted(sought.intersection(book.visible[p, r]))
            ]
    return {"both_within_five": spans, "rank_page_start_word": hits}


def run(label):
    rows, stops, archive = s.inputs(label)
    book = s.Pages(rows)
    base, groups, views = s.evaluate(book, stops, archive)
    if base != json.loads((s.HERE / "results.json").read_text())[label]:
        raise ValueError("primary results changed")
    out = {"length_all": budget(book, views, groups["all"])}
    if archive:
        subset = groups["final_miss"]
        out["length_final"] = budget(book, views, subset)
        out["final"] = final(book, archive, subset)
        out["contrast"] = contrasts(book, views)
    return out


if __name__ == "__main__":
    print(
        json.dumps(
            {label: run(label) for label in ("27", "29")},
            sort_keys=True,
            indent=2,
            ensure_ascii=False,
        )
    )
