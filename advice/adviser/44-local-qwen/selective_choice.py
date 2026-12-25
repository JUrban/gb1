"""Rank full text calls using the short selections and input-only grouping."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path
import sys

from choice_eval import applications, PILOT, TARGETS
from choice import run, Client, decode, save_new, require
from triage import order

PANELS = {"pilot": ("pilot", PILOT), "fold0": ("continuation", TARGETS)}
CONTROLS = ("disagreement", "length", "switches")


def grouped(group_plan, choices):
    rows, seen = [], set()
    for item in group_plan["groups"]:
        keys = [(item["page"], k) for k in item["targets"]]
        require(0 < len(keys) <= 5 and len(set(keys)) == len(keys) and
                all(k in choices and k not in seen for k in keys), "unexpected targets")
        seen.update(keys)
        rows.append(dict(item, order_changes=sum(choices[k]["forward"] != choices[k]["reverse"] for k in keys),
                         switches=sum(choices[k]["forward"] != choices[k]["first"] for k in keys)))
    require(seen == set(choices), "missing choice")
    ranks = {method: order(rows, method) for method in ("order_changes", *CONTROLS)}
    require(all(ranks[k] == group_plan["ranks"][k] for k in ("disagreement", "length")), "changed controls")
    return dict(groups=rows, keep=(len(rows)+1)//2, ranks=ranks)


def sealed(folder, name, check):
    raw = (folder/name).read_bytes()
    require(sha256(raw).hexdigest() == (folder/check).read_text().split()[0], "changed seal")
    return decode(raw)


def plan(packet, choice, triage):
    base = sealed(triage, "plan.json", "plan.sha256")
    sealed(choice, "frozen.json", "answers.sha256")
    with redirect_stdout(sys.stderr):
        run(packet, choice, Client(True))
    panels = {}
    for name, (key, pages) in PANELS.items():
        choices, _ = applications(packet, choice, pages)
        panels[name] = grouped(base[key], choices)
    require([panel["keep"] for panel in panels.values()] == [9, 24], "different quotas")
    return panels


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "choice", "triage", "out"):
        p.add_argument("--"+name, type=Path, required=True)
    opt = p.parse_args()
    save_new(opt.out, plan(opt.packet, opt.choice, opt.triage))
