"""Optional private H95b check. Use the same PLAN and RUN=LISTS arguments as keyed.py.

Uses keyed.paired (opens the draft). Prints sums only. No edition writes.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import selection116 as s


def summary(records, load_tokens, rows, published):
    """Join the original questions using both readings, independently of current doubt."""
    totals = defaultdict(Counter)
    seen = set()
    for run, _, draft, t, holder, i in records:
        sec = t.get("second")
        if not sec:
            continue
        page = published.get(holder)
        first = s.ky.first_typing(t)
        length = "long" if len(s.ar.norm(first)) >= s.ky.C.SECOND_FROM else "short"
        if sec["same"]:
            group = "divided" if sec.get("divided") else "other_agreed"
            totals[group]["paired_tokens"] += 1
            totals[group]["exact_tokens"] += int(tuple(draft) == s.ar.norm(first))
            continue
        if not sec.get("text"):
            continue
        style = s.ky.differ_in(first, sec["text"])[0] == "style"
        item = s.ky.judge_place(draft, first, sec["text"]) if style else None
        if style:
            c = totals["paired_style_" + length]
            c["places"] += 1
            c.update(item["letters"])
        if not page or page["run"] != run:
            continue
        tokens = load_tokens(run, holder)
        if tokens[i] != t:
            raise ValueError("paired and applied lists differ")
        if not s.ar.formula_token(t):
            continue
        address = s.key(holder, t, s.ar.ordinal(tokens, holder, i))
        if address not in rows:
            continue
        r = rows[address]
        if int(page["page"]) != r["page"] or not s.match(r, t):
            totals["join"]["address_only_rejected"] += 1
            continue
        if address in seen:
            raise ValueError("duplicate draft pairing for one archived question")
        seen.add(address)
        totals["join"]["paired_H92"] += 1
        if style and r["kind"] == "style" and length == "long" and not r.get("cleared"):
            c = totals["paired_style_long_open_H92"]
            c["places"] += 1
            c.update(item["letters"])
        if r["arg"] not in ("first", "second"):
            continue
        group = "H94" if "outcome" in r else "other_H92"
        for label in ["all", "still_asked" if s.ar.differs(t) else "settled"]:
            c = totals[group + "_" + label]
            c["paired_choices"] += 1
            c["chosen_exact"] += int(tuple(draft) == s.ar.norm(r[r["arg"]]))
            c["H94_cleared"] += int(bool(r.get("cleared")))
    return dict(totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("lists", nargs="+")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_bytes())
    folders = dict(x.split("=", 1) for x in args.lists)
    if (
        len(folders) != len(args.lists)
        or not {v["run"] for v in plan.values()} <= folders.keys()
    ):
        parser.error("need one folder per run in the plan")
    rows = s.archive()
    publish = s.j.ROOT / "edition/ms1927/pages.json"
    published = {p["name"]: p for p in json.loads(publish.read_bytes())}
    cache = {}

    def load(run, holder):
        if (run, holder) not in cache:
            page = json.loads((Path(folders[run]) / f"{holder}.json").read_bytes())
            cache[run, holder] = page["tokens"]
        return cache[run, holder]

    records = s.ky.paired(plan, folders)
    print(json.dumps(summary(records, load, rows, published), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
