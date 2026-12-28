"""Score study 111's sealed choices on Alice's subsequent H94 blind typings."""

import json
import sys
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "111-arbiter"))
import score111 as s  # noqa: E402
from formulas import differ_in, fnorm, fprinted  # noqa: E402

ROOT = s.p.ROOT
BASE = s.p.H92.parent
H94 = BASE / "third_h94"
GROUPS = ("first", "second", "tie")
OUTCOMES = ("first", "second", "another")


def index(rows):
    by_place = {(r["pname"], r["pg"], r["row"], r["ord"]): r for r in rows}
    if len(rows) != len(by_place):
        raise ValueError("duplicate formula address")
    return by_place


def check94():
    files = json.loads((H94 / "PROVENANCE.json").read_bytes())["files"]
    if (
        files["outcome.json"]
        != "7f0ad11b7023fa5bba3c69f1baabe9b3d6cbba4cd73db7c4e4c261d01e97ea1a"
    ):
        raise ValueError("expected H94 outcome from 4f4fef8b")
    for name, expected in files.items():
        if sha256((H94 / name).read_bytes()).hexdigest() != expected:
            raise ValueError("H94 archive changed")
    return index(json.loads((H94 / "outcome.json").read_bytes())["places"])


def contains(longer, shorter):
    return bool(shorter) and any(
        longer[i : i + len(shorter)] == shorter
        for i in range(len(longer) - len(shorter) + 1)
    )


def side(answer, first):
    if answer in ("A", "B"):
        return "first" if answer == first else "second"
    if answer in ("-", "either", "neither"):
        return "tie"
    raise ValueError("unknown choice")


def joined(choices):
    search = {r["number"]: r for r in s.join(choices) if "collator" in r}
    questions = index(json.loads((s.p.H92 / "outcome.json").read_bytes())["places"])
    third = check94()
    result = []
    for key, r in questions.items():
        t = search[r["id"]]
        if t["merged"]:
            continue
        a, b = r["first"], r["second"]
        arg = side(t["reader"], t["collator"])
        kind, delta = differ_in(a, b)
        entry = dict(
            r,
            arg=arg,
            kind=kind,
            delta=delta,
            search=side(t["both"][1], t["collator"]),
            earlier=side(t["earlier"][1], t["collator"]),
            copy=side(t["both"][0], t["collator"]),
            distant=[side(pair[1], t["collator"]) for pair in t["distant"]],
        )
        if r["sub"] == "long" and arg != "tie":
            h = third.pop(key)
            if (
                h["argument"] != arg
                or h["argument_certainty"] != int(r["argument"]["opus"]["certainty"])
                or h["at_place"] is not True
                or h["page"] != r["page"]
                or any(fnorm(h[k]) != fnorm(r[k]) for k in ("first", "second"))
            ):
                raise ValueError("H94 question changed")
            equals = [
                k
                for k in ("first", "second")
                if any(norm(h[k]) == norm(h["third"]) for norm in (fnorm, fprinted))
            ]
            if len(equals) > 1 or (equals or ["another"])[0] != h["outcome"]:
                raise ValueError("H94 judgement differs")
            entry.update(
                outcome=h["outcome"],
                cleared=h["decision"] == "doubt mark off",
                high=h["argument_certainty"] >= 80,
                contains_first=contains(fnorm(h["third"]), fnorm(a)),
            )
        result.append(entry)
    if third or len(result) != 119:
        raise ValueError("H92 or H94 inventory changed")
    return result


def counts(rows):
    return [sum(t["outcome"] == k for t in rows) for k in OUTCOMES]


def panel(rows):
    out = {"n": len(rows), "pages": len({r["pg"] for r in rows}), "all": counts(rows)}
    for g in GROUPS:
        sel = [r for r in rows if r["search"] == g]
        out[g] = counts(sel)
    return out


def length_votes(ends):
    """Longer / shorter / no choice on end disputes. Each question has unit weight."""
    totals = {}
    for method in ("arg", "search", "distant"):
        v = [Fraction()] * 3
        for t in ends:
            longer = "first" if t["delta"] > 0 else "second"
            votes = t[method] if method == "distant" else [t[method]]
            for vote in votes:
                v[2 if vote == "tie" else int(vote != longer)] += Fraction(
                    1, len(votes)
                )
        if sum(v) != len(ends):
            raise ValueError("missing votes")
        totals[method] = [
            round(float(x), 2) if method == "distant" else int(x) for x in v
        ]
    return totals


def summary(rows):
    arg1 = [r for r in rows if r["arg"] == "first" and "outcome" in r]
    arg2 = [r for r in rows if r["arg"] == "second" and "outcome" in r]
    if (
        counts(arg1) != [10, 5, 19]
        or counts(arg2) != [0, 1, 0]
        or Counter(t["search"] for t in arg1) != dict(first=17, second=12, tie=5)
    ):
        raise ValueError("published margins changed")
    kinds = {
        k: panel([r for r in arg1 if r["kind"] == k])
        for k in sorted({t["kind"] for t in rows})
    }
    ends = [t for t in arg1 if t["kind"] == "ends"]
    if len(ends) != 15 or any(t["delta"] <= 0 for t in ends):
        raise ValueError("end dispute sample changed")
    extra = [t for t in arg1 if t["search"] != t["earlier"]]
    return dict(
        confirmations=panel(arg1),
        lengths=dict(
            confirmed=length_votes(ends),
            first_longer=length_votes(
                [r for r in rows if r["kind"] == "ends" and r["delta"] > 0]
            ),
            second_longer=length_votes(
                [r for r in rows if r["kind"] == "ends" and r["delta"] < 0]
            ),
            all=length_votes([r for r in rows if r["kind"] == "ends"]),
        ),
        changed_from=Counter(t["earlier"] for t in extra),
        reversal=panel(arg2),
        by_kind=kinds,
        high=panel([t for t in arg1 if t["high"]]),
        low=panel([t for t in arg1 if not t["high"]]),
        changes_with_lookahead=panel(extra),
        first_exact_copy=panel([t for t in arg1 if t["copy"] == "first"]),
        end_contains_first=panel([r for r in ends if r["contains_first"]]),
        all_119=Counter(t["kind"] for t in rows),
    )


if __name__ == "__main__":
    print(
        json.dumps(
            summary(joined(Path(sys.argv[1]).read_bytes())), sort_keys=True, indent=2
        )
    )
