"""Join frozen H92 predictions to the original labels. Print only aggregates."""

import csv
import json
import sys
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import predict111 as p

sys.path.insert(0, str(p.ROOT / "scripts/ms1927"))
import arbiter  # noqa: E402
from formulas import fprinted  # noqa: E402

FROZEN = "11ef31cdea3f9c76a0cf641b0cdaffb25dee5bc54f86c34f48cefbb9233f0e75"


def verify(choices):
    if sha256(choices).hexdigest() != FROZEN:
        raise ValueError("predictions differ from frozen file")
    info = json.loads((p.H92 / "PROVENANCE.json").read_text())
    for file, expected in info["files"].items():
        if sha256((p.H92 / file).read_bytes()).hexdigest() != expected:
            raise ValueError("archived H92 inputs differ")


def broken(text):
    """Repeat the current builder's missing-command-argument check (arbiter.look)."""
    sg = arbiter.signs(text)
    return sg[-1] in arbiter.NEEDS or any(
        x in arbiter.LETTER_COMMANDS and (i + 1 == len(sg) or sg[i + 1] != "{")
        for i, x in enumerate(sg)
    )


def join(choices):
    verify(choices)
    places = list(
        csv.DictReader((p.H92 / "places.tsv").read_text().splitlines(), delimiter="\t")
    )
    outcome = json.loads((p.H92 / "outcome.json").read_text())
    real = {x["id"]: x for x in outcome["places"]}
    answers = {}
    for sit in (1, 2):
        hand = arbiter.read_answers(p.H92 / f"opus_{sit}/answers.tsv")
        answers.update({(sit, k): v["answer"] for k, v in hand.items()})
    if len(answers) != 167 or len(real) != 127:
        raise ValueError("question counts changed")
    for t, r in zip(json.loads(choices), places, strict=True):
        n = t["number"]
        if n != int(r["number"]) or t["page"] != int(r["page"]):
            raise ValueError("address mismatch")
        answer = answers[t["sitting"], n]
        if n in real:
            item = real[n]
            first = r["first reading shown as (asked)"]
            if (
                item["first_is"] != first
                or item["argument"]["opus"]["answer"] != answer
            ):
                raise ValueError("candidate order or archived answer differs")
            merged = fprinted(item["first"]) == fprinted(item["second"])
            yield dict(
                t, kind=item["sub"], collator=first, reader=answer, merged=merged
            )
        else:
            kind = r["kind"].removeprefix("control, ")
            yield dict(
                t,
                kind=kind,
                key=r["true (controls)"],
                reader=answer,
                broken=any(broken(r[k]) for k in "AB"),
            )


def outcome(choice, target):
    """0 for match, 1 for conflict, 2 for pass. At a both-wrong item any vote conflicts."""
    if target not in ("A", "B", "neither"):
        raise ValueError("no target")
    return 2 if choice == "-" else int(choice != target)


def triple(items, key, method, context):
    counts = [Fraction()] * 3
    for t in items:
        views = t["distant"] if context == "distant" else [t[context]]
        for pair in views:
            counts[outcome(pair[method], t[key])] += Fraction(1, len(views))
    if sum(counts) != len(items):
        raise ValueError("missing comparison")
    if context == "distant":
        return [round(float(x), 3) for x in counts]
    return [int(x) for x in counts]


def movement(items, key, method):
    """Rows earlier only, columns after adding later context. Match / conflict / pass."""
    matrix = [[0] * 3 for _ in range(3)]
    for t in items:
        old, new = (outcome(t[k][method], t[key]) for k in ("earlier", "both"))
        matrix[old][new] += 1
    return matrix


def panel(items, key, full=False):
    result = dict(n=len(items), pages=len({r["page"] for r in items}))
    if items and key != "reader":
        result["opus"] = [
            sum(t["reader"] == t[key] for t in items),
            sum(t["reader"] in ("A", "B") and t["reader"] != t[key] for t in items),
            sum(t["reader"] == "either" for t in items),
        ]
    for i, name in enumerate(("copy", "nearest")):
        contexts = (
            ("earlier", "later", "both", "distant") if full else ("both", "distant")
        )
        data = {s: triple(items, key, i, s) for s in contexts}
        if full:
            data["movement"] = movement(items, key, i)
        result[name] = data
    return result


def audit(choices):
    rows = list(join(choices))
    real = [t for t in rows if "collator" in t]
    ctl = [t for t in rows if "key" in t]
    decided = [t for t in real if t["reader"] in ("A", "B")]
    open_items = [t for t in real if t["reader"] == "either"]
    confirmed = [
        t for t in decided if t["kind"] == "long" and t["reader"] == t["collator"]
    ]
    if (len(decided), len(open_items), len(confirmed)) != (64, 63, 34):
        raise ValueError("original H92 decisions changed")
    groups = {
        "decided": panel(decided, "reader", True),
        "confirmations": panel(confirmed, "reader", True),
    }
    for k in ("long", "short", 1, 2):
        col = "sitting" if isinstance(k, int) else "kind"
        groups[str(k)] = panel([t for t in decided if t[col] == k], "reader", True)
    groups["lookahead_on_confirmations"] = {
        "only_later_copy": sum(
            t["both"][0] == t["reader"] and t["earlier"][0] == "-" for t in confirmed
        ),
        "only_earlier_copy": sum(
            t["both"][0] == t["reader"] and t["later"][0] == "-" for t in confirmed
        ),
    }
    identity = {
        "all": panel(real, "collator", True),
        "decided": panel(decided, "collator"),
        "open": panel(open_items, "collator"),
        "merged": panel([t for t in real if t["merged"]], "collator"),
        "open_after_merge": panel(
            [t for t in open_items if not t["merged"]], "collator"
        ),
    }
    for k in (1, 2):
        identity[str(k)] = panel([t for t in real if t["sitting"] == k], "collator")
    made = [t for t in ctl if t["kind"] in ("near", "ends", "other")]
    controls = {
        k: panel([r for r in ctl if r["kind"] == k], "key")
        for k in ("near", "ends", "other", "third", "neither")
    }
    controls.update(
        made=panel(made, "key", True),
        sound_made=panel([t for t in made if not t["broken"]], "key", True),
        sound_neither=panel(
            [t for t in ctl if t["kind"] == "neither" and not t["broken"]], "key"
        ),
    )
    malformed = Counter(t["kind"] for t in ctl if t["broken"])
    if malformed != {"near": 4, "neither": 5} or identity["merged"]["n"] != 8:
        raise ValueError("control or brace check differs")
    return dict(
        agreement=groups, collator=identity, controls=controls, malformed=malformed
    )


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]).read_bytes()), sort_keys=True, indent=2))
