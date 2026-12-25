"""Reconcile both orders of the H15 experiment. Open keys only after offline replay."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import io
import json
from pathlib import Path

from h15 import ARMS, ORDERS, PLANS, PICKS, decode, digest, study


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tex(name):
    for prefix, command in (("FR", r"\mathfrak"), ("SC", r"\mathcal")):
        if name.startswith(prefix):
            return command + "{" + name[2:] + "}"
    return name


def unit_key(plan, qs, key):
    """Check all numbered addresses, both candidates and the reference flags."""
    indexed = {}
    seen = set()
    for entry in key:
        number = entry["q"]
        require(type(number) is int and 1 <= number <= len(qs), "Unexpected question")
        q = qs[number-1]
        letter = entry["truth"]
        require(letter in ("A", "B"), "Unexpected label")
        i = int(letter == "B")
        require(q["candidates"][i] == tex(entry["letter"]) and
                q["candidates"][1-i] == tex(entry["other"]) and
                entry["refs_both"] is all(q["examples"]), "Key with different labels")
        p, line = entry["page"], entry["line"]
        require(type(p) is int and 1 <= p <= 125 and p not in {25, 45, 64, 85, 91, 113}
                and type(line) is int and line >= 0 and (p, line) not in seen, "Physical row")
        seen.add((p, line))
        k = (number, entry["row"])
        require(k not in indexed, "Duplicate entry")
        indexed[k] = (letter, bool(q["examples"][i]))
    units = []
    for number, q in enumerate(qs, 1):
        rows = q["rows"]
        n = len(rows)
        require(n > 1, "No rotation")
        for i, row in enumerate(rows):
            j = (i+n//2) % n
            truth, illustrated = indexed[number, f"x{i+1:02}"]
            shifted, _ = indexed[number, f"x{j+1:02}"]
            units.append(dict(address=(plan, number, i+1), truth=truth, shifted=shifted, illustrated=illustrated,
                              changed_count=len(row["images"]) != len(rows[j]["images"]), choices={}))
    require(len(units) == len(indexed), "Key coverage")
    return units, seen


def physical(pick, order):
    require(order in ORDERS and pick in (*PICKS, "length"), "Unexpected decision")
    if order == "reverse":
        return {"A": "B", "B": "A"}.get(pick, pick)
    return pick


def merge(left, right):
    if left == right and left in ("A", "B", "other"):
        return left
    return "unresolved"


def bind(panels, responses, arms=ARMS):
    rows = {r["address"]: r for units in panels.values() for r in units}
    repeated = defaultdict(list)
    for result in responses:
        k = result["plan"], result["question"], result["row"]
        arm, order = result["arm"], result["order"]
        require(k in rows and arm in arms, "Address")
        choices = rows[k]["choices"]
        require((arm, order) not in choices, "Duplicate choice")
        choices[arm, order] = physical(result["pick"], order)
        repeated[result["request"]].append(result["pick"])
    for r in rows.values():
        require(len(r["choices"]) == len(arms)*len(ORDERS), "Missing order")
        for a in arms:
            r["choices"][a] = merge(*(r["choices"][a, o] for o in ORDERS))
    groups = [v for v in repeated.values() if len(v) > 1]
    return dict(bodies=len(repeated), repeated_groups=len(groups), appearances=sum(map(len, groups)),
                inconsistent_groups=sum(len(set(v)) > 1 for v in groups))


def tally(rows, key):
    votes = Counter()
    for r in rows:
        pick = r["choices"][key]
        votes["correct" if pick == r["truth"] else "opposite" if pick in ("A", "B") else pick] += 1
    correct, opposite, other = (votes[x] for x in ("correct", "opposite", "other"))
    letters = correct + opposite
    decided = letters + other
    return dict(n=len(rows), correct=correct, opposite=opposite, other=other, wrong=opposite+other,
                unresolved=len(rows)-decided, letters=letters, assertions=decided,
                letter_accuracy=round(correct/letters, 5) if letters else None,
                assertion_accuracy=round(correct/decided, 5) if decided else None)


def inspect(rows, arm):
    checks = Counter()
    for r in rows:
        x, y = [r["choices"][arm, order] for order in ORDERS]
        checks.update(disagree=x != y, opposite_letters={x, y} == {"A", "B"}, any_unsure="?" in (x, y),
                      any_length="length" in (x, y), any_other="other" in (x, y))
    return dict(tally(rows, arm), flags=dict(checks),
                orders={o: tally(rows, (arm, o)) for o in ORDERS})


def state(r, a):
    p = r["choices"][a]
    return "right" if p == r["truth"] else "wrong" if p in ("A", "B", "other") else "unresolved"


def paired(rows, new, old):
    table = Counter((state(r, old), state(r, new)) for r in rows)
    won = sum(n for (a, b), n in table.items() if b == "right" and a != b)
    lost = sum(n for (a, b), n in table.items() if a == "right" and a != b)
    return dict(gained=won, lost=lost, net=won-lost,
                transitions={a+"_to_"+b: n for (a, b), n in sorted(table.items())})


def contrasts(rows):
    return {f"{a}_over_{b}": paired(rows, a, b) for a, b in
            (("own", "shift"), ("own", "text"), ("examples", "own"))}


def describe(rows):
    different = [r for r in rows if r["truth"] != r["shifted"]]
    return dict(arms={a: inspect(rows, a) for a in ARMS}, paired=contrasts(rows),
                different_letter=len(different), changed_image_count=sum(r["changed_count"] for r in rows),
                chose_shifted_letter={a: sum(r["choices"][a] == r["shifted"] for r in different)
                                      for a in ARMS})


def panel(rows):
    questions = sorted({r["address"][1] for r in rows})
    groups = {n: [r for r in rows if r["address"][1] == n] for n in questions}
    split = {name: describe([r for r in rows if r["illustrated"] == illustrated])
             for name, illustrated in (("illustrated", True), ("unillustrated", False))}
    return dict(describe(rows), split=split, questions={n: contrasts(g) for n, g in groups.items()})


def decision(original, single):
    better = sum(q["own_over_shift"]["net"] > 0 for q in original["questions"].values())
    advance = better >= 3 and all(original["paired"]["own_over_"+arm]["net"] >= 4 and
                                  original["arms"]["own"]["wrong"] <= original["arms"][arm]["wrong"]
                                  for arm in ("text", "shift"))
    retain = original["paired"]["examples_over_own"]["net"] >= 2 and all(
        p["arms"]["examples"]["wrong"] <= p["arms"]["own"]["wrong"] for p in (original, single))
    return dict(questions_improved=better, advance=advance, retain_examples=retain)


def evaluate(packet, out, private):
    seal = (out / "answers.sha256").read_text().split()[0]
    require(digest((out / "frozen.json").read_bytes()) == seal, "Not sealed")
    with redirect_stdout(io.StringIO()):
        answers = study(packet, out, "replay")
    require(len(answers) == 528 and digest((out / "frozen.json").read_bytes()) == seal, "Incomplete replay")
    questions = decode((packet / "questions.json").read_bytes())
    panels, pages = {}, {}
    for plan, size in PLANS.items():
        key = decode((private / (plan+".json")).read_bytes())
        panels[plan], pages[plan] = unit_key(plan, questions[plan], key)
        require(len(panels[plan]) == size, "Panel length")
    repeats = bind(panels, answers)
    stats = {k: panel(rows) for k, rows in panels.items()}
    return dict(stats, repeated=repeats, rows_in_both=len(set.intersection(*pages.values())), rule=decision(**stats))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "out", "private"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
