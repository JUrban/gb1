"""Where does Qwen stand on the 39 human-check items and the 100 common decisions?"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

import h19_read
import h19_score
import h20_read
import h20_score
from h19_agreement import fixed
from h19_decisions import ARMS, CELLS, agree, cell, group, orient
from h19_packet import SHEETS, digest, git, order as order_a, require
from h20_packet import order as order_b
from outline_eval import sealed

REV = "dcaa00684a89a2e570b4d12a90aa17e6ff908079"
HUMAN = "cf11d768f7a8b1fdc62e5c1ff0d6009a74c8202185e675d20c2f2f47df9c2d8c"
DIVISION = "05b6b2a05dedeaca4d7ed633c9848c128c5af5b49be2a598209ab709a7350d19"
STRATA = ("both_chain", "opus_chain", "sol_chain", "both_transcription")
OPPOSING = STRATA[1:3]


def source(name, fingerprint):
    raw = git("show", REV+":"+SHEETS+"/"+name)
    require(digest(raw) == fingerprint, "Different human selection or exclusions")
    return raw


def strata():
    first = h19_score.truth()
    second, _ = h20_score.truth()
    cols = {}
    divisions = set(json.loads(source("set_b_word_division.json", DIVISION)))
    require(len(divisions) == 12, "Invalid division list")
    for labels, order, reader, study in ((first, order_a, h19_score, "h19"), (second, order_b, h20_score, "h20")):
        opus, sol = reader.choices("opus"), reader.choices("sol")
        for i, path in enumerate(order(labels), 1):
            kind, primary = labels[path]
            if kind not in ("reversed", "different", "part"):
                continue
            folder, _, name = path.rsplit("/", 2)
            loc = folder.split("judge_")[1]+"-"+name[:2]
            if loc in divisions or loc == "r1-19":
                continue
            key = None
            if opus[path] in ("A","B") and sol[path] in ("A","B"):
                key = STRATA[2*int(opus[path] != primary)+int(sol[path] != primary)]
            cols[path] = (key, primary, study, f"{i:03}")
    require(len(cols) == 118, "Wrong development inventory")
    common = {k:v for k,v in cols.items() if v[0]}
    require(Counter(v[0] for v in common.values()) == dict(zip(STRATA, (63,16,3,18))), "Different vote margins")
    sample = set()
    raw = source("human_check_2930_key.tsv", HUMAN)
    for n, line in enumerate(raw.decode().splitlines()[1:], 1):
        fields = line.split("\t")
        study, judge, i = fields[-1].split()
        path = f"{study}/{judge}/items/{i}.png"
        require(fields[0] == f"{n:02}" and path not in sample and path in common, "Invalid human address")
        sample.add(path)
    require(Counter(common[p][0] for p in sample) == dict(zip(STRATA,(10,16,3,10))), "Different audit sample")
    return common, sample


def discordant(keys, decisions, mode):
    """Fixed-margin comparison on cases with decisive Opus, Sol and Qwen choices."""
    def value(key, arm):
        pair = decisions[key][arm]
        raw = agree(pair["forward"], pair["reverse"]) if mode == "both" else orient(pair["forward"])
        return cell(raw, keys[key][1])
    out = {}
    votes = {arm: {k: value(k,arm) for k in keys} for arm in ARMS}
    for arm in ARMS:
        counts = Counter((keys[k][0], v) for k,v in votes[arm].items())
        matrix = [[counts[s,x] for x in CELLS[:2]] for s in OPPOSING]
        check = fixed(matrix)
        out[arm] = dict(opus=check["matches"], sol=check["common"]-check["matches"],
                        other=sum(counts[s,"other"] for s in OPPOSING),
                        unresolved=sum(counts[s,"unresolved"] for s in OPPOSING),
                        against_opus=check)
    towards = Counter(opus=0, sol=0)
    for k, (side, *_) in keys.items():
        before, after = votes["gallery"][k], votes["target"][k]
        if before in CELLS[:2] and after in CELLS[:2] and before != after:
            towards["opus" if (side == "opus_chain") == (after == "primary") else "sol"] += 1
    net = towards["opus"]-towards["sol"]
    return dict(out, switches=towards, net_to_opus=net, reaches_three=abs(net) >= 3)


def analyze(common, sample, previous):
    selected = {k: previous[p][i] for k, (_,_,p,i) in common.items()}
    def summary(names):
        keys = sorted(names)
        return group({k:common[k][1] for k in keys}, {k:selected[k] for k in keys}, controls=False)
    result = {}
    for name, keys in (("matched", set(common)), ("sample", sample)):
        result[name] = dict(all_votes=summary(keys), by_stratum={
            s:summary(k for k in keys if common[k][0] == s) for s in STRATA})
    conflicts = {k:v for k,v in common.items() if v[0] in OPPOSING}
    require(conflicts.keys() <= sample, "A disputed location was dropped")
    result["opposing"] = {m:discordant(conflicts, selected, m) for m in ("both","forward")}
    return result


def evaluate(first, earlier, second, later):
    ac, _ = sealed(first, earlier, h19_read.run, 132, 482)
    b, _ = sealed(second, later, h20_read.study, 81, 320)
    common, sample = strata()
    return analyze(common, sample, {"h19":ac, "h20":b})


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("first","earlier","second","later"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
