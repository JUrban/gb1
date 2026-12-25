#!/usr/bin/env python3
"""Write PROVENANCE.json into a folder of results: which chain made them, with which models, when, at what cost,
and which stages every page went through.  So that results of different chains and models can be compared later.

    provenance.py DIR --facts FACTS.json [--chain config/chain.json]

DIR holds `pages.json` (one entry per page: name, file, run; `collated` and `formulas_second` where those stages
were run).  FACTS.json is written by hand from the notebook: per run and stage the number of readers, the tokens
and the date; `last_stage` = {page name: {stage, why}} for a page taken out of the run after a stage (a second
photograph, a blank back), so that no later stage is credited to it.  The chain's definition (stages, models, briefs) is copied in from config/chain.json, so the record
stays true when the chain moves on.
"""
from __future__ import annotations
import argparse, datetime, json, os, subprocess

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stages_of(e, facts):
    """The stages one page went through, from its entry in pages.json."""
    out = ["rows", "first_reading", "layout", "text", "image", "apply"]
    if e.get("collated"):
        out += ["editor", "collation"]
    if e.get("formulas_second"):
        out += ["formulas_second"]
    if e.get("formulas_third"):
        out += ["letters_third"]
    out = [s for s in out if s not in (facts.get("stages_not_run") or [])]
    last = (facts.get("last_stage") or {}).get(e["name"])    # a page taken out of the run after that stage
    if last:
        assert last["stage"] in out, f"{e['name']}: last stage {last['stage']} is not a stage of this page"
        out = out[:out.index(last["stage"]) + 1]
    return out


def record(d, facts, chain, commit, today):
    pages = json.load(open(os.path.join(d, "pages.json"), encoding="utf-8")); out = []
    v1 = set(facts.get("first_packet_pages") or [])
    for e in pages:
        p = dict(file=e.get("file"), name=e["name"], run=e.get("run"), stages=stages_of(e, facts))
        if e["name"] in (facts.get("last_stage") or {}):
            p["stopped_after"] = facts["last_stage"][e["name"]]
        if e.get("collated"):
            p["collation_packet"] = "v1 (without the notation sheets)" if e["name"] in v1 else "v2"
        if e.get("formulas_second"):
            p["formulas_second"] = e["formulas_second"]
        out.append(p)
    return dict(chain=chain["name"], chain_definition=chain, code_commit=commit, written=today,
                **{k: v for k, v in facts.items() if k not in ("first_packet_pages", "stages_not_run", "last_stage")}, pages=out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("dir"); ap.add_argument("--facts", required=True); ap.add_argument("--chain", default=os.path.join(HERE, "config/chain.json"))
    a = ap.parse_args()
    commit = subprocess.run(["git", "-C", HERE, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    R = record(a.dir, json.load(open(a.facts, encoding="utf-8")), json.load(open(a.chain, encoding="utf-8")), commit, datetime.date.today().isoformat())
    json.dump(R, open(os.path.join(a.dir, "PROVENANCE.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    n = {}
    for p in R["pages"]:
        for s in p["stages"]:
            n[s] = n.get(s, 0) + 1
    print(f"{a.dir}/PROVENANCE.json: {R['chain']}, code {commit[:7]}, {len(R['pages'])} pages; " + ", ".join(f"{s} {c}" for s, c in n.items()))


if __name__ == "__main__":
    main()
