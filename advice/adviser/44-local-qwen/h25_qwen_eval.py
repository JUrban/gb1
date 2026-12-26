"""Reconcile substitutions against the same questions on earlier verified packets."""
from argparse import ArgumentParser
import json
from pathlib import Path

import h19_read
import h20_read
import h25_read
from h19_decisions import ARMS, group
from h19_packet import resources as sources_a
from h20_packet import resources as sources_b
from h25_inputs import lookup
from h25_packet import order, require
from h25_score import truth
from outline_eval import sealed


def analyze(pairs, addresses, past, new):
    changed = order(k for k in pairs if pairs[k][2] != "positive")
    require(len(changed) == len(new) and addresses.keys() == pairs.keys(), "Wrong item counts")
    replaced = {k: new[f"{i:03}"]["target"] for i, k in enumerate(changed, 1)}
    old = {k: past[panel][i] for k, (panel, i) in addresses.items()}

    def transition(keys, original, current):
        labels = {k: pairs[k][1] for k in keys}
        trials = {k: dict(gallery=original[k], target=current[k]) for k in labels}
        return group(labels, trials, controls=False)

    gallery, targets = ({k: x[arm] for k, x in old.items()} for arm in ARMS)
    positives = [k for k in pairs if k not in replaced]
    result = {"positive": transition(positives, gallery, targets)}
    for name in ("confusable", "distant", "replaced"):
        subset = [k for k in changed if name == "replaced" or pairs[k][2] == name]
        result[name] = dict(gallery_original=transition(subset, gallery, targets),
                            gallery_substitute=transition(subset, gallery, replaced),
                            original_substitute=transition(subset, targets, replaced))
    for mode in ("both", "forward"):
        positive = result["positive"][mode]["matrix"]
        third = result["replaced"]["original_substitute"][mode]["matrix"]
        valid = sum(r[0] for r in positive)
        false = sum(r[0]+r[1] for r in third)
        initial = sum(map(sum, third[:2]))
        other = third[0][2]+third[1][2]
        result[mode] = dict(correct=valid, false_choices=false, original_choices=initial,
                            original_to_other=other, pass_joint=valid >= 18 and false <= 8)
    return result


def evaluate(first, earlier, second, later, packet, out):
    ac, _ = sealed(first, earlier, h19_read.run, 132, 482)
    b, _ = sealed(second, later, h20_read.study, 81, 320)
    new, usage = sealed(packet, out, h25_read.study, 32, 64, arms=("target",))
    pairs = truth()
    addresses = lookup(pairs, sources_a(), sources_b())
    scores = analyze(pairs, addresses, {"h19": ac, "h20": b}, new)
    return dict(scores=scores, additional_usage=usage["target"])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("first", "earlier", "second", "later", "packet", "out"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
