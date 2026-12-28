"""Compare frozen votes with other readers in 1927 and known answers in 1929/30."""

import csv
import json
import sys
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import predict117 as q

sys.path.insert(0, str(q.HERE.parent / "112-boundaries"))
import join112 as j  # noqa: E402
from formulas import dist, fit  # noqa: E402

DIGEST = "d795a6134d3c1a4ad14e4ed263fc4077f41c4a0f3ed63bfcd8b5ed76aa6eb52d"


def frozen(data):
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("new predictions differ from freeze")
    return {
        name: {t["number"]: t for t in rows} for name, rows in json.loads(data).items()
    }


def join93(new):
    old = q.h.predictions()
    data = (q.h.H93 / "places.tsv").read_bytes()
    hashes = json.loads((q.h.H93 / "PROVENANCE.json").read_bytes())["files"]
    if sha256(data).hexdigest() != hashes["places.tsv"]:
        raise ValueError("different H93 scoring table")
    out = []
    for r in csv.DictReader(data.decode().splitlines(), delimiter="\t"):
        i = int(r["place"])
        if not (old[i]["page"] == new[i]["page"] == int(r["page"])):
            raise ValueError("H93 address mismatch")
        if r["group"] in ("readers", "made"):
            typed = r["the transcription's is"]
            key = typed if r["group"] == "made" else {"A": "B", "B": "A"}[typed]
            out.append(dict(old=old[i], new=new[i], kind=r["group"], target=key))
    if Counter(t["kind"] for t in out) != {"made": 15, "readers": 15}:
        raise ValueError("different H93 sample")
    return out


def join92(old_data, new):
    places = {r["id"]: r for r in j.joined(old_data)}
    signs, controls = [], []
    for old in j.s.join(old_data):
        i = old["number"]
        if old["page"] != new[i]["page"]:
            raise ValueError("H92 address mismatch")
        rec = dict(old=old, new=new[i])
        if "key" in old:
            if not old["broken"]:
                controls.append(dict(rec, kind=old["kind"], target=old["key"]))
            continue
        if i not in places:
            continue
        r = places[i]
        if r["kind"] != "signs" or r["sub"] != "long" or r.get("cleared"):
            continue
        a, b = (j.fnorm(r[k]) for k in ("first", "second"))
        signs.append(
            dict(
                rec,
                target=old["collator"],
                argument=r["arg"],
                ink=r.get("outcome", "unasked"),
                fit=fit(a, b),
                dist=dist(a, b),
                longer="same"
                if len(a) == len(b)
                else "first"
                if len(a) > len(b)
                else "second",
            )
        )
    if len(signs) != 29:
        raise ValueError("unexpected H95 sign count")
    return signs, controls


def votes(t, rule, context):
    if rule == "run":
        val = t["new"][context]
    elif rule == "uncut":
        val = t["new"]["uncut"]
    else:
        idx = {"copy": 0, "nearest": 1}[rule]
        val = t["old"][context]
        if context == "distant":
            return [v[idx] for v in val]
        val = val[idx]
    return val if context == "distant" else [val]


def count(rows, rule, context="both"):
    """Relative to target. Nearest distant is a mean per question, as in 111."""
    result = [Fraction()] * 3
    for t in rows:
        choices = votes(t, rule, context)
        for v in choices:
            result[j.s.outcome(v, t["target"])] += Fraction(1, len(choices))
    if sum(result) != len(rows):
        raise ValueError("incomplete vote set")
    return [round(float(x), 2) if context == "distant" else int(x) for x in result]


def move(rows, rule, from_rule=None):
    result = [[0] * 3 for _ in range(3)]
    for t in rows:
        x = votes(t, from_rule or rule, "both" if from_rule else "earlier")[0]
        y = votes(t, rule, "both")[0]
        result[j.s.outcome(x, t["target"])][j.s.outcome(y, t["target"])] += 1
    return result


def panel(rows, full=False):
    result = dict(
        questions=len(rows),
        pages=len({r["old"]["page"] for r in rows}),
        copy=count(rows, "copy"),
        uncut=count(rows, "uncut"),
        nearest_to_run=move(rows, "run", "nearest"),
    )
    for rule in ("nearest", "run"):
        result[rule] = {
            k: count(rows, rule, k) for k in ("earlier", "later", "both", "distant")
        }
        result[rule]["earlier_to_both"] = move(rows, rule)
    if full:
        result["support"] = dict(
            any=sum(t["new"]["any_support"] for t in rows),
            both_at_a_cut=sum(t["new"]["both_supported"] for t in rows),
            multiple_cuts=sum(t["new"]["cuts"] > 1 for t in rows),
            conflicting_cuts=sum(t["new"]["mixed"] for t in rows),
            changed_by_cut=sum(t["new"]["uncut"] != t["new"]["both"] for t in rows),
            decided_at_least_five=sum(
                t["new"]["strength"] >= 5 and t["new"]["both"] != "-" for t in rows
            ),
        )
    return result


def signs_panel(rows):
    out = panel(rows, True)
    out["one_edit"] = dict(
        ordinary=sum(t["dist"] == 1 for t in rows),
        free_ends=sum(t["fit"] == 1 for t in rows),
    )
    for group in ("first", "second", "tie"):
        cases = [t for t in rows if t["argument"] == group]
        if cases:
            out["argument_" + group] = dict(
                n=len(cases),
                copy=count(cases, "copy"),
                nearest=count(cases, "nearest"),
                run=count(cases, "run"),
                third=Counter(t["ink"] for t in cases),
            )
    for rule in ("nearest", "run"):
        split = Counter()
        for t in rows:
            side = j.side(votes(t, rule, "both")[0], t["target"])
            if t["longer"] != "same":
                split[
                    "tie"
                    if side == "tie"
                    else "longer"
                    if side == t["longer"]
                    else "shorter"
                ] += 1
        out[rule]["unequal_lengths"] = split
    return out


def report(old_data, new_data):
    news = frozen(new_data)
    signs, controls = join92(old_data, news["H92"])
    real = join93(news["H93"])
    return dict(
        signs1927=signs_panel(signs),
        controls1927={
            g: panel([t for t in controls if t["kind"] == g])
            for g in ("near", "other", "neither", "third")
        },
        controls2930={
            g: panel([t for t in real if t["kind"] == g], True)
            for g in ("readers", "made")
        },
    )


if __name__ == "__main__":
    old, new = map(Path, sys.argv[1:])
    print(
        json.dumps(report(old.read_bytes(), new.read_bytes()), sort_keys=True, indent=2)
    )
