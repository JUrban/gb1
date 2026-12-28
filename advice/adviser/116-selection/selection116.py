"""Which historical H92 decisions are visible to keyed.py after H94? No draft."""

import json
import os
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "112-boundaries"))
import join112 as j
import keyed as ky
import mark112 as m
import marks
import third

ar = j.s.arbiter


def archive():
    # Includes checks of the prediction digest, candidate sides and all 35 H94 joins.
    choices = (
        json.dumps(j.s.p.audit(), sort_keys=True, separators=(",", ":")) + "\n"
    ).encode()
    rows = j.joined(choices)
    return j.index(rows)


def key(holder, t, ordinal):
    return holder, t.get("pg") or holder, t["row"], ordinal


def match(record, t):
    """Retain only the same pair at the same place, even after a third typing."""
    return ar.norm(record["first"]) == ar.norm(ky.first_typing(t)) and ar.norm(
        record["second"]
    ) == ar.norm((t.get("second") or {}).get("text") or "")


def simulate(rows):
    """Construct just the formula slots needed to run the archived H94 update.

    Placeholder formulas fill skipped ordinals within each physical row.
    They have no second reading and cannot be proposed as questions.
    """
    lists = {}
    for (holder, pg, row, ordinal), r in sorted(rows.items()):
        page = lists.setdefault(holder, dict(page=r["page"], tokens=[]))
        tokens = page["tokens"]
        stub = dict(row=row, pg=pg, cert=90, struck=False, text="$X$")
        while ar.ordinal(tokens + [stub], holder, len(tokens)) < ordinal:
            tokens.append(stub.copy())
        tokens.append(
            dict(stub, text=r["first"], second=dict(text=r["second"], same=False))
        )
        if (
            page["page"] != r["page"]
            or ar.ordinal(tokens, holder, len(tokens) - 1) != ordinal
        ):
            raise ValueError("invalid archive layout")
    before = j.index(ar.asked_places(lists))
    if before.keys() != rows.keys() or any(
        r["name"] != before[k]["name"] for k, r in rows.items()
    ):
        raise ValueError("cannot replicate H92 names")
    third_rows = list(j.check94().values())
    done = []
    for holder, page in lists.items():
        page["tokens"], seen = third.apply_outcome(page["tokens"], holder, third_rows)
        done += seen
    if sorted(done) != sorted(t["name"] for t in third_rows):
        raise ValueError("H94 outcomes not applied exactly once")
    for k, p in before.items():
        if not match(rows[k], lists[p["pname"]]["tokens"][p["i"]]):
            raise ValueError("archived candidate changed")
    return lists, before


def replay_splits(rows):
    affected = set()
    counts = Counter()
    with patch.dict(os.environ, GB_SAME_DIVIDED="1", GB_SAME_AS_PRINTED="1"):
        for pg, row, x, y, _ in m.splits(Counter()):
            counts["eligible"] += 1
            exact = m.signs(x) == m.signs(y)
            old = deepcopy(x)
            m.compare112(old, y, pg)
            _, extra = m.fc.compare(x, y, pg)
            same = all(t["second"]["same"] for t in x) and not extra
            if same != exact:
                raise ValueError("comparator differs from strict ordered signs")
            if same:
                if not all(t["second"].get("divided") for t in x):
                    raise ValueError("missing divided metadata")
                counts["equal"] += 1
                counts["newly_equal"] += int(not old[0]["second"]["same"])
                counts["first_tokens"] += len(x)
                counts["long_at_mark"] += int(len(m.signs(x[:1])) >= ky.C.SECOND_FROM)
                (k,) = [
                    k
                    for k, r in rows.items()
                    if (r["pg"], r["row"]) == (pg, row)
                    and ar.norm(r["first"]) == m.signs(x[:1])
                    and ar.norm(r["second"]) == m.signs(y[:1])
                ]
                affected.add(k)
            else:
                counts["unequal"] += 1
            # Leave the physical word number on the first slot when reversing the contents.
            a, b = deepcopy(x), deepcopy(y)
            for side in (a, b):
                for t, text in zip(
                    side, [v["text"] for v in reversed(side)], strict=True
                ):
                    t["text"] = text
            _, extra = m.fc.compare(a, b, pg)
            counts["reverse_equal"] += int(
                not extra and all(t["second"]["same"] for t in a)
            )
    if len(affected) != counts["equal"]:
        raise ValueError("nonunique split")
    return counts, affected


def panel(rows, visible):
    table = {}
    for label, keep in (
        ("all", lambda r: True),
        ("on_held_pages", lambda r: r["page"] in marks.HELD),
    ):
        sample = {k: r for k, r in rows.items() if keep(r) and "outcome" in r}

        def summarize(sub):
            return dict(
                places=len(sub),
                third_equals=Counter(r["outcome"] for r in sub),
                argument_matches=sum(r["arg"] == r["outcome"] for r in sub),
            )

        table[label] = dict(
            all=summarize(sample.values()),
            lookup=summarize([r for k, r in sample.items() if k in visible]),
            lost=summarize([r for k, r in sample.items() if k not in visible]),
        )
    return table


def styles(rows):
    group = [r for r in rows.values() if r["kind"] == "style"]
    result = {}
    for title, part in (
        ("all", group),
        ("on_held_pages", [r for r in group if r["page"] in marks.HELD]),
        ("elsewhere", [r for r in group if r["page"] not in marks.HELD]),
    ):
        out = {}
        for label, subset in (
            ("short", [r for r in part if r["sub"] == "short"]),
            ("long", [r for r in part if r["sub"] == "long"]),
            (
                "long_open",
                [r for r in part if r["sub"] == "long" and not r.get("cleared")],
            ),
        ):
            sizes = Counter(r["pg"] for r in subset)
            letters = [
                a
                for r in subset
                for a, b in zip(ar.norm(r["first"]), ar.norm(r["second"]), strict=True)
                if a != b
            ]
            out[label] = dict(
                places=len(subset),
                leaves=len(sizes),
                most_on_one=max(sizes.values(), default=0),
                letters=len(letters),
                capitals=sum(t[-1].isupper() for t in letters),
            )
        result[title] = out
    return result


def report():
    rows = archive()
    lists, before = simulate(rows)
    visible = j.index(ar.asked_places(lists))
    counts, splits = replay_splits(rows)
    after = {k: r for k, r in rows.items() if k not in splits}
    return dict(
        splits=counts,
        before_H94=len(before),
        after_H94=len(visible),
        lookup_after_H94=panel(rows, visible),
        excluding_verified_splits=panel(after, visible.keys() - splits),
        style=styles(rows),
    )


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
