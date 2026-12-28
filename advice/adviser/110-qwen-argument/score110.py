"""Verify the sealed local reading before opening the control table. Emit aggregates only."""
from argparse import ArgumentParser
from collections import Counter
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile

from read110 import FIELDS, HERE, PAGES, check, decode, digest, run

sys.path.insert(0, str(HERE.parent / "101-controls"))
import audit101 as study  # noqa: E402

PLAN = "3fc8c884a9a708056b662e425b8006411dfaca95965dcdd098410b51d1d46e9d"
SIZES = "138b3a216810f3d49959558327698e6a9dc177768c4aca48996f8430a2e52220"


def clean(text):
    return " ".join(text.split())


def parse(r):
    # Preserve the raw answer in the sealed run. A malformed hand-in is a counted abstention.
    invalid = ("not determined", 0, "Invalid response", True)
    if r.get("finish") != "stop":
        return invalid
    try:
        v = decode(r.get("content"))
    except (ValueError, TypeError):
        return invalid
    if (type(v) is not dict or set(v) != set(FIELDS)
            or type(v["certainty"]) is not int or not 0 <= v["certainty"] <= 100
            or not all(type(v[k]) is str and clean(v[k]) for k in FIELDS if k != "certainty")
            or v["choice"] not in FIELDS["choice"]["enum"]):
        return invalid
    choice, expression = v["choice"], v["expression"].strip()
    if choice == "formula":
        if ("\t" in expression or "\r" in expression or not study.m.v.MATH.fullmatch(expression)
                or study.a.ma.kind_of(expression)[0] != "formula"):
            return invalid
        choice = expression
    elif expression != "-":
        return invalid
    return choice, v["certainty"], clean(v["argument"] + " " + v["rival"]), False


def handin(rows):
    check(set(rows) == set(range(1, 65)))
    return "".join(f"{n}\t{choice}\t{certainty}\t{reason}\n"
                   for n, (choice, certainty, reason, _) in sorted(rows.items())).encode()


def evaluate(plan, replies, folders, *, parse_reply=parse):
    answers = {name: {} for name in PAGES}
    pins = {name: {} for name in PAGES}
    for job, r in zip(plan, replies, strict=True):
        arm, n = job["arm"], job["number"]
        check(n not in answers[arm] and job["pin"] not in pins[arm])
        answers[arm][n] = parse_reply(r)
        pins[arm][job["pin"]] = n
    for name in PAGES:
        target = folders[name] / "answers.tsv"
        raw = handin(answers[name])
        if target.exists():
            check(target.read_bytes() == raw)
        else:
            with tempfile.NamedTemporaryFile(dir=folders[name], delete=False) as f:
                tmp = Path(f.name)
                f.write(raw)
            try:
                os.link(tmp, target)
            finally:
                tmp.unlink(missing_ok=True)
    revised = study.score_reader(folders["revised"])
    gold = study.keys()
    role = study.m.kinds()
    _, mapping, pairs = study.packet.packet()
    check(len(mapping) == 64 and len(gold) == 28 and len(pairs) == 8)
    base, new = {}, {}
    for arm in PAGES:
        for i, (answer, _, _, _) in answers[arm].items():
            reading = study.a.ma.kind_of(answer)
            if arm == "original":
                base[i] = reading
            elif mapping[i]:
                new[mapping[i]] = reading
    check(len(new) == 56 and set(new) == {i for i in role if role[i] != "empty"})
    before = {i: study.grade(base[i], g) for i, g in gold.items()}
    after = {i: study.grade(new[i], g) for i, g in gold.items()}
    check(Counter(after.values()) == revised["all_formula"])
    old = dict(all_formula=Counter(before.values()),
               paired_formula=Counter(before[p.target.number] for p in pairs),
               old_empty=Counter(study.grade(base[i], None) for i in base if role[i] == "empty"),
               real_responses=Counter(base[i][0] for i in base if role[i] == "asked"))
    shared = pins["original"].keys() & pins["revised"].keys()
    check(len(shared) == 20)
    matched = [(pins["original"][pin], mapping[pins["revised"][pin]]) for pin in shared]
    check(all(i == j for i, j in matched))
    return dict(original=old, revised=revised,
                invalid={k: sum(x[-1] for x in rows.values()) for k, rows in answers.items()},
                formula_changes=dict(gains=sum(before[i] != "correct" and after[i] == "correct" for i in gold),
                                     losses=sum(before[i] == "correct" and after[i] != "correct" for i in gold),
                                     changed_reading=sum(base[i] != new[i] for i in gold)),
                identical_requests=dict(n=len(matched), same_normalized_answer=sum(
                    base[i] == new[i] for i, _ in matched)))


def audit(dest):
    check(digest((dest / "plan.json").read_bytes()) == PLAN)
    check(digest((dest / "sizes.json").read_bytes()) == SIZES)
    with contextlib.redirect_stdout(io.StringIO()):
        plan, replies, seal = run(dest, "replay")
    return dict(plan=PLAN, replay=seal,
                scores=evaluate(plan, replies, {name: dest / name for name in PAGES}))


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.dest.resolve()), indent=2, sort_keys=True))
