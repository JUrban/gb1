"""Measure label and placement effects only after replaying both paired runs."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path

import choice_eval as prior
import position
from choice import Client, decode, require
from score import word_edits
from summary import compare

METHODS = ("forward", "top", "bottom", "reverse")
PAIRS = {"order_one": ("forward", "bottom"), "order_last": ("top", "reverse"),
         "number_top": ("forward", "top"), "number_bottom": ("bottom", "reverse")}


def contrast(rows):
    n = len(rows)
    require(n and all(set(r) >= {"first", *METHODS} for r in rows), "Missing decisions")
    switched = {arm: sum(r[arm] != r["first"] for r in rows) for arm in METHODS}
    pairs = {}
    for key, (a, b) in PAIRS.items():
        away = sum(r[a] == r["first"] != r[b] for r in rows)
        back = sum(r[a] != r["first"] == r[b] for r in rows)
        other = sum(len({r[a], r[b], r["first"]}) == 3 for r in rows)
        changed = sum(r[a] != r[b] for r in rows)
        require(away+back+other == changed and away-back == switched[b]-switched[a],
                "Incorrect paired change")
        pairs[key] = dict(away=away, back=back, other=other, changed=changed,
                          net=away-back, points=round(100*(away-back)/n, 4))
    a, b, c, d = (v["net"] for v in pairs.values())
    require(b-a == d-c and (a+b+c+d) == 2*(switched["reverse"]-switched["forward"]),
            "Inconsistent effects")
    # Use integer contrasts to decide, including equality at the ten-point boundary.
    diff = 50*((c+d)-(a+b))
    larger = ("number" if diff >= 10*n and min(c, d) > 0 else
              "order" if -diff >= 10*n and min(a, b) > 0 else None)
    return dict(rows=n, switches=switched, pairs=pairs, order_pp=round(50*(a+b)/n, 4),
                number_pp=round(50*(c+d)/n, 4), interaction_pp=round(100*(b-a)/n, 4),
                larger=larger)


def decision(results):
    require(set(results) == set(prior.PANELS), "Wrong panels")
    if any(v["failed"] for panel in results.values() for v in panel["usage"].values()):
        return None
    directions = {panel["all"]["larger"] for panel in results.values()}
    return directions.pop() if len(directions) == 1 else None


def panel_counts(panel, rows, refs, usage):
    _, n, tokens, baseline, _, _ = prior.PANELS[panel]
    errors = {arm: {} for arm in ("first", *METHODS)}
    for key, (first, ref) in refs.items():
        row = rows.get(key, dict.fromkeys(errors, first))
        require(row["first"] == first, "Changed initial text")
        for arm in errors:
            errors[arm][key] = word_edits(ref, row[arm])["total"]
    totals = {arm: sum(v.values()) for arm, v in errors.items()}
    require((len(refs), sum(len(ref.split()) for first, ref in refs.values()), totals["first"])
            == (n, tokens, baseline), "Wrong reference rows")
    return dict(all=contrast(list(rows.values())), scored_targets=contrast([r for k, r in rows.items() if k in refs]),
                scored=n, words=tokens, errors=totals, usage=usage,
                relative={arm: compare(errors["first"], errors[arm]) for arm in METHODS})


def evaluate(packet, original, out, data, pilot):
    for base in (out, original):
        require(prior.digest(base/"frozen.json") == (base/"answers.sha256").read_text().split()[0],
                "Changed answers")
    with redirect_stdout(io.StringIO()):
        new = position.run(packet, out, Client(True))
        prior.run(packet, original, Client(True))
    refs = prior.references(packet, data, pilot)
    old = decode((Path(__file__).with_name("choice-counts.json")).read_bytes())["panels"]
    results = {}
    for panel, (pages, *_) in prior.PANELS.items():
        rows, usage = prior.applications(packet, original, pages)
        require(prior.measure(rows, refs[panel], usage, panel) == old[panel], "Original results changed")
        for arm in position.PARENTS:
            costs = usage[arm] = Counter()
            for p in pages:
                rec = new[p, arm]
                calls = rec["failures"] + rec["calls"]
                costs.update(requests=len(calls), retries=len(calls)-1, failed=int(rec["status"] != "read"))
                for c in calls:
                    costs.update(prompt=c["usage"]["prompt_tokens"], output=c["usage"]["completion_tokens"])
                for key, text in rec["selection"].items():
                    rows[p, int(key)][arm] = text
        results[panel] = panel_counts(panel, rows, refs[panel], usage)
    return dict(panels=results, larger=decision(results))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("packet", "original", "out", "data", "pilot"):
        parser.add_argument("--"+name, type=Path, required=True)
    a = parser.parse_args()
    print(json.dumps(evaluate(a.packet, a.original, a.out, a.data, a.pilot), indent=2))
