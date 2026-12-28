"""Aggregate the two frozen rounds and evaluate automatic comparisons separately."""

import csv
import json
from collections import Counter
from copy import copy
from math import fsum

import cards122 as c


def describe(pool):
    joint = [(q, e) for q, e in pool if e.spans]
    return {
        "n": len(pool),
        "distinct_pairs": len({q.pair for q, _ in pool}),
        "both_anywhere": sum(bool(e.left and e.right) for _, e in pool),
        "same_page": sum(not e.left.keys().isdisjoint(e.right) for _, e in pool),
        "within_five": len(joint),
        "within_five_distinct_pairs": len({q.pair for q, _ in joint}),
        "only_one_page_within_five": sum(len(e.pages) == 1 for _, e in joint),
        "same_row": sum(e.together for _, e in pool),
        "expected_within_five": round(fsum(e.null for _, e in pool), 3),
    }


def availability(pool):
    out = {"all": describe(pool)}
    for kind in ("ending", "short", "other"):
        out[kind] = describe([(q, e) for q, e in pool if q.kind == kind])
    out["long"] = describe([(q, e) for q, e in pool if min(map(len, q.pair)) >= 5])
    return out


def adjacent(words, i, choices):
    return {
        (d, words[i + d])
        for d in (-1, 1)
        if 0 <= i + d < len(words)
        and words[i + d].isalpha()
        and words[i + d] not in choices
    }


def decide(book, q, e, only_joint):
    if not e.left or not e.right or (only_joint and not e.spans):
        return None
    contexts = adjacent(q.masked, q.site.j, q.pair)
    best = []
    for word, rows in zip(q.pair, (e.left, e.right), strict=True):
        high = 0
        for p, rr in rows.items():
            for r in rr:
                if only_joint and e.spans.isdisjoint(c.starts(book, (p, r))):
                    continue
                line = book.rows[p, r]
                for i, w in enumerate(line):
                    if w == word:
                        high = max(high, len(contexts & adjacent(line, i, q.pair)))
        best.append(high)
    if best[0] == best[1]:
        return None
    return q.pair[int(best[1] > best[0])]


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, w in enumerate(a, 1):
        nex = [i]
        for j, v in enumerate(b, 1):
            nex.append(min(nex[-1] + 1, row[j] + 1, row[j - 1] + (w != v)))
        row = nex
    return row[-1]


def effect(q, ref):
    pos = q.site.j
    old = q.site.b
    alt = old[:pos] + (q.site.pair[0],) + old[pos + 1 :]
    return distance(old, ref) - distance(alt, ref)


def assess(decisions, refs):
    out = Counter(
        n=0,
        abstain=0,
        keep=0,
        fix=0,
        harm=0,
        neutral=0,
        keep_better=0,
        keep_worse=0,
        keep_neutral=0,
        net=0,
    )
    for q, word in decisions:
        out["n"] += 1
        if word is None:
            out["abstain"] += 1
            continue
        if word not in q.pair:
            raise ValueError("outside pair")
        gain = effect(q, refs[q.page, q.row])
        if word == q.site.pair[1]:
            out["keep"] += 1
            out[{1: "keep_worse", 0: "keep_neutral", -1: "keep_better"}[gain]] += 1
        else:
            out[{1: "fix", 0: "neutral", -1: "harm"}[gain]] += 1
            out["net"] += gain
    return dict(out)


def votes(stem, n):
    with (c.HERE / f"{stem}.tsv").open() as f:
        lines = list(csv.DictReader(f, delimiter="\t"))
    if [r["card"] for r in lines] != [f"{i:02d}" for i in range(1, n + 1)] or any(
        r["choice"] not in {"A", "B", "?", "neither"} for r in lines
    ):
        raise ValueError("vote table")
    return lines


def manual(cards, refs):
    out = {}
    decisions = {}
    for name in ("local", "parallel"):
        lines = votes(name, len(cards))
        choices = []
        for (q, pair, _), v in zip(cards, lines, strict=True):
            chosen = {"A": pair[0], "B": pair[1]}.get(v["choice"])
            choices.append((q, chosen))
        decisions[name] = choices
        out[name] = assess(choices, refs)
        out[name + "_without_09_15"] = assess(
            [item for i, item in enumerate(choices, 1) if i not in (9, 15)], refs
        )
    out["changed"] = [
        i
        for i, (a, b) in enumerate(
            zip(decisions["local"], decisions["parallel"], strict=True), 1
        )
        if a != b
    ]
    out["applies"] = Counter(
        q.kind
        for (q, _, _), v in zip(cards, lines, strict=True)
        if v["applies"] == "yes"
    )
    out["classes"] = Counter(q.kind for q, _, _ in cards)
    out["evidence_pages"] = len({p for _, _, (p, _) in cards})
    out["available_fallback"] = assess([(q, q.site.pair[0]) for q, _, _ in cards], refs)
    return out


def automatic(book, pool, refs):
    common = [(q, e) for q, e in pool if e.spans]
    both = [(q, e) for q, e in pool if e.left and e.right]
    restricted = [(q, decide(book, q, e, True)) for q, e in common]
    full = [(q, decide(book, q, e, False)) for q, e in common]
    independent = [(q, decide(book, q, e, False)) for q, e in both]
    return {
        "any_two": assess(independent, refs),
        "same_sites_free": assess(full, refs),
        "same_sites_joint": assess(restricted, refs),
        "same_sites_always_switch": assess(
            [(q, q.site.pair[0]) for q, e in common], refs
        ),
        "same_verdict": sum(x == y for x, y in zip(restricted, full, strict=True)),
        "same_sites_by_class": {
            name: assess([(q, w) for q, w in restricted if q.kind == name], refs)
            for name in ("ending", "short", "other")
        },
    }


def oracle(book, rows, refs):
    # Pair A is the final word. B is supplied by the reference only for this diagnostic.
    pool = []
    votes = {}
    for r in rows:
        for site in c.a.sites(r.final, refs[r.page, r.line]):
            q = c.Contest(r.page, r.line, site, ())
            pool.append((q, c.evidence(book, q)))
            votes[q.address] = (c.a.vote(site, r.first), c.a.vote(site, r.text))
    if len(votes) != len(pool) or len(pool) != 193:
        raise ValueError("check study 68 panel")
    out = availability(pool)
    for tag, subset in [
        ("all", pool),
        ("joint", [(q, e) for q, e in pool if e.spans]),
        (
            "origin",
            [
                (q, e)
                for q, e in pool
                if (q.page, q.row) == (87, 23)
                and set(q.pair) == {"erfüllbar", "erfüllt"}
            ],
        ),
    ]:
        state = Counter()
        for q, e in subset:
            first, text = votes[q.address]
            if first == "b":
                state["supplied_by_A1"] += 1
            elif text == "b":
                state["supplied_by_text_only"] += 1
            elif {first, text} == {"a"}:
                state["all_three_same_wrong_vs_key"] += 1
            elif {first, text} <= {"a", "other", "nonword"}:
                state["all_three_different_from_key_other"] += 1
            else:
                state["unplaced"] += 1
        out[tag + "_sources"] = dict(state)
    return out


def drop_row(book, q, key):
    """Blank one donor position in the pair index, preserving physical row numbers."""
    subset = copy(book)
    subset.locations = {w: book.locations[w] - {key} for w in q.pair}
    return c.evidence(subset, q)


def sensitivity(book, pool, refs):
    """Post hoc. Test every single-row deletion capable of changing a joint vote."""
    common = [(q, e) for q, e in pool if e.spans]
    opposed = []
    at_risk = Counter()
    counts = Counter()
    for q, e in common:
        # Deletion can only destroy existing windows and only by removing a
        # candidate occurrence. Other positions never affect the vote.
        donors = sorted(
            {
                (p, r)
                for where in (e.left, e.right)
                for p, rr in where.items()
                for r in rr
                if not e.spans.isdisjoint(c.starts(book, (p, r)))
            }
        )
        counts["deletions"] += len(donors)
        base = decide(book, q, e, True)
        alt = q.site.pair[0]
        changes = []
        for key in donors:
            reduced = drop_row(book, q, key)
            v = decide(book, q, reduced, True)
            if v != base:
                changes.append((key, v, bool(reduced.spans)))
        if changes:
            counts["sites_with_vote_change"] += 1
            if base != alt and any(v == alt for _, v, _ in changes):
                at_risk[effect(q, refs[q.page, q.row])] += 1
        if base == alt:
            opposed.append(
                {
                    "target": list(q.address),
                    "net": effect(q, refs[q.page, q.row]),
                    "pivotal": [
                        {
                            "row": list(k),
                            "joint_window_survives": ok,
                            "decision": "pass" if v is None else "keep",
                        }
                        for k, v, ok in changes
                    ],
                }
            )
    raw = c.s.prepare75.rows()
    splits = {}
    for tag in ("T", "M"):
        sub = c.s.Pages(
            {
                (p, r): words if raw[p][r][0] == tag else ()
                for (p, r), words in book.rows.items()
            }
        )
        subset = [(q, c.evidence(sub, q)) for q, _ in common]
        splits[tag] = {
            "within_five": sum(bool(e.spans) for _, e in subset),
            "score": assess([(q, decide(sub, q, e, True)) for q, e in subset], refs),
        }
    return {
        **counts,
        "switches": opposed,
        "only_one_tag": splits,
        "new_switch_possible": {
            "fix": at_risk[1],
            "harm": at_risk[-1],
            "neutral": at_risk[0],
        },
    }


def report():
    book, pool, cards = c.build()
    rows, keys = c.a.load()
    refs = {(p, r): v for (_, p, r), v in keys.items()}
    if c.machines() != {(r.page, r.line): (r.first, r.final) for r in rows} or len(
        refs
    ) != len(rows):
        raise ValueError("unpaired archive")
    return {
        "machine": availability(pool),
        "manual": manual(cards, refs),
        "automatic": automatic(book, pool, refs),
        "oracle": oracle(book, rows, refs),
        "posthoc": sensitivity(book, pool, refs),
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
