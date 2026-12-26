"""Use list reversal alone for the previously specified retrospective half-group selection."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tarfile

import position_eval as pos
import selective_eval as mix
from selective_choice import grouped, PANELS, CONTROLS, require, decode, sealed


def replace(rows, alternatives):
    require(rows.keys() == alternatives.keys(), "Different B addresses")
    return {k:dict(first=v["first"], forward=v["forward"], reverse=alternatives[k]) for k,v in rows.items()}


def checked_overlap(old, new):
    require(old["keep"] == new["keep"] and len(old["groups"]) == len(new["groups"]), "New quota")
    for a,b in zip(old["groups"],new["groups"],strict=True):
        require({**a,"order_changes":b["order_changes"]} == b, "Non-order change")
    for control in CONTROLS:
        require(old["ranks"][control] == new["ranks"][control], "Changed control")
    def selected(plan):
        return set(plan["ranks"]["order_changes"][:plan["keep"]])
    return len(selected(old) & selected(new))


def evaluate(packet, choice, grouping, selection, data, pilot, later, position):
    previous = mix.evaluate(packet, choice, grouping, selection, data, pilot, later)
    require(previous == decode((selection/"counts.json").read_bytes()), "Previous result changed")
    old = sealed(selection,"plan.json","plan.sha256")
    groups = sealed(grouping,"plan.json","plan.sha256")
    result = pos.evaluate(packet, choice, position, data, pilot)
    require(result == decode((position/"counts.json").read_bytes()) and result["larger"] == "order",
            "Wrong position result")
    with redirect_stdout(io.StringIO()):
        original, more = mix.visibility.collect(data, pilot, later)
        new = pos.position.run(packet, position, pos.Client(True))
    with tarfile.open(mix.score.ARCHIVE) as ar:
        refs, _, _, _ = mix.score.archived_scores(ar)
    keys = dict(pilot={k:v["ref"] for k,v in refs.items()},
                fold0={(p,r["line"]):r["text"] for p in mix.ce.TARGETS for r in more[p]
                       if (r.get("text") or "").strip() and not r.get("approx")})
    roots = {"pilot":pilot/"b2048/passes/text","fold0":later/"near/passes/text"}
    results, overlap = {}, {}
    for panel,(source,pages) in PANELS.items():
        rows,usage = mix.ce.applications(packet,choice,pages)
        alt = {(p,int(k)):v for p in pages for k,v in new[p,"bottom"]["selection"].items()}
        choices = replace(rows,alt)
        usage["reverse"] = Counter(result["panels"][panel]["usage"]["bottom"])
        current = grouped(groups[source],choices)
        overlap[panel] = checked_overlap(old[panel],current)
        r = mix.panel(panel,current,original["pilot" if panel=="pilot" else "near"],
                      choices,keys[panel],roots[panel],usage)
        base = previous["panels"][panel]
        require(all(r[k] == base[k] for k in ("full","forward_errors","uniform_mean_errors","subsets"))
                and all(r["methods"][k] == base["methods"][k] for k in CONTROLS),
                "Underlying costs or decisions changed")
        results[panel] = r
    return dict(mix.controls(results),shared_groups_with_original=overlap)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for name in ("packet","choice","grouping","selection","data","pilot","later","position"):
        cli.add_argument("--"+name,type=Path,required=True)
    print(json.dumps(evaluate(**vars(cli.parse_args())),indent=2))
