"""Evaluate the frozen alternatives after replay. Count a central word only once."""
from collections import Counter
import argparse
from itertools import product
import json
from pathlib import Path

from geometry71 import HERE, folds
from score71 import KNOWN, distance, key, lexical, material
from replay71 import runs, apply
from qwen71 import combine, local_rows
from window71 import MODES, DEMO, pin
from read71 import panel, run


def measure(ref,seq,cards,decisions):
    """All allowed moves jointly within a run, including joint optimum on offered paths."""
    raw = apply(seq,{})
    base = distance(ref,raw)
    paths = {i:c["path"] for i,(j,c) in cards.items()}
    for i,order in paths.items():
        assert sorted(tuple(v) for v in order)==[(s,k) for s in (0,1) for k in range(len(seq[i+s]))]
    def cost(sub):
        return distance(ref,apply(seq,{i:paths[i] for i in sub}))
    result = {"physical":base,"every":cost(paths)}
    if paths:
        result["best"] = min(cost(i for i,d in zip(paths,v) if d)
                             for v in product((False,True),repeat=len(paths)))
    else:
        result["best"] = base
    for s,answers in decisions.items():
        result[s] = cost(i for i,(j,c) in cards.items() if answers[j]=="move")
    return result


def compare(rows,refs,blocks,cards,decisions):
    addresses = {p:key(p,blocks[p]) for p in folds() if p not in KNOWN}
    allowed = {(p,i) for p,i in rows if p in addresses and i in addresses[p]}
    by_address = {(c["page"],c["line"]):(j,c) for j,c in enumerate(cards)}
    assert len(by_address)==len(cards) and all(c["page"] not in DEMO for c in cards)
    output = {}
    for group in ("all","ordinary","forced"):
        ids = {j for j,c in enumerate(cards) if group=="all" or c["forced"]==(group=="forced")}
        counts = {s:Counter() for s in ("physical","every","best",*MODES)}
        hits = set()
        total = Counter()
        for section in runs(allowed):
            marks = {i:by_address[k] for i,k in enumerate(section[:-1])
                     if k in by_address and by_address[k][0] in ids}
            hits.update(j for j,_ in marks.values())
            links = [(ix,word) for p,i in section for ix,word in zip(
                addresses[p][i][0],lexical(refs[rows[p,i].address]),strict=True)]
            reference = [word for _,word in sorted(links)]
            seq = [lexical(rows[k].final) for k in section]
            total.update(words=len(reference),rows=len(seq),runs=1,affected=int(bool(marks)))
            scores = measure(reference,seq,marks,decisions)
            b = scores["physical"]
            for name,n in scores.items():
                counts[name].update(errors=n,better=int(n<b),worse=int(n>b),
                                    spoiled=int(b==0<n),made_exact=int(n==0<b))
                if name in MODES and n>0 and b==0:
                    assert marks
        assert hits==ids and counts["physical"]["errors"]==643
        assert (total["words"],total["rows"],total["runs"])==(2682,435,188)
        choices = {s:Counter(v[i] for i in ids) for s,v in decisions.items()}
        output[group] = dict(panel=total,offered=len(ids),choices=choices,scores=counts)
    return output


def evaluate(folder,paths):
    run(folder,"replay")
    cards = panel(folder)
    raw = (folder/"decisions.json").read_bytes()
    answers = json.loads(raw)
    blocks,panel_rows,refs = material()
    frozen = combine(panel_rows,refs,local_rows(paths))
    counts = compare(frozen,refs,blocks,cards,answers["decisions"])
    return dict(decisions=pin(raw),manifest=answers["manifest"],requests=answers["counts"],counts=counts)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder",type=Path)
    cli.add_argument("out",type=Path)
    cli.add_argument("paths",type=Path,nargs=3)
    args = cli.parse_args()
    result = evaluate(args.folder,[p.resolve() for p in args.paths])
    with args.out.open("x") as f:
        print(json.dumps(result,sort_keys=True,indent=2),file=f)
