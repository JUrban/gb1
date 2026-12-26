"""Evaluate the sealed three-arm reading offline, checking the archived parent."""
import argparse
from collections import Counter
import json
from pathlib import Path

from shortlist import ARMS, FIRST, check, decode, digest, inputs, projection, run
from compare import paired, summary, word_edits
from recovered import bounds, classes, words


def recovery(total, ref, versions, optical):
    missing = Counter(w for w in ref if w not in optical)
    total["missing"] += sum(missing.values())
    for name,value in versions.items():
        _,lo,hi = bounds(ref,value,set(missing))
        total[name+"_low"] += lo
        total[name+"_high"] += hi
    for word,n in missing.items():
        intervals = {a:bounds(ref,v,{word})[1:] for a,v in versions.items()}
        for a in ARMS:
            old,new = intervals["parent"],intervals[a]
            if old[0]!=old[1] or new[0]!=new[1]:
                total[a+"_ambiguous"] += n
            else:
                total[a+"_gained"] += max(0,new[0]-old[0])
                total[a+"_lost"] += max(0,old[0]-new[0])


def evaluate(root,base,ledger,folder):
    cases,pins = inputs(root,base,ledger)
    plan,output,seal = run(cases,pins,folder,"replay")
    updates = {a:{} for a in ARMS}
    stats = {a:Counter() for a in ARMS}
    pages = {}
    for job,record in zip(plan["records"],output,strict=True):
        case = cases[job["batch"]]
        p,a = case["page"],job["arm"]
        parent = case["context"]["page"]
        check(pages.setdefault(p,parent)==parent)
        for key,(reading,status) in record["results"].items():
            check((p,key) not in updates[a] and key in parent)
            check((reading!=parent[key])==(status=="edit"))
            updates[a][p,key] = reading
            stats[a][status] += 1
    check(all(len(t)==212 and set(t)==set(updates["empty"]) for t in updates.values()))
    rows,total = {},Counter()
    for p in FIRST:
        original,pin = projection(root/"data",p)
        optical = classes(original)
        body = (root/f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(digest(body)==pin)
        for item in decode(body)["lines"]:
            if not item.get("text") or item.get("approx"):
                continue
            j,ref = item["line"],item["text"]
            k = f"{j:02d}"
            parent = pages[p][k]
            versions = dict(parent=parent,**{a:updates[a].get((p,k),parent) for a in ARMS})
            check((p,j) not in rows)
            rows[p,j] = dict(words=len(ref.split()),
                             measures={a:word_edits(ref,v) for a,v in versions.items()})
            recovery(total,words(ref),{a:words(v) for a,v in versions.items()},optical[j])
    overall = summary(rows,("parent",*ARMS))
    check((overall["pages"],overall["rows"],overall["words"])==(12,146,743))
    check(overall["metrics"]["parent"]["errors"]==176 and total["missing"]==66)
    check(total["parent_low"]==total["parent_high"]==18)
    pairs = [(a,"matched") for a in ("parent","shifted","empty")]+[("parent",a) for a in ("empty","shifted")]
    return dict(overall=overall,missing=total,all_targets=stats,replay=seal,parents=pins,
                comparisons={b+"_vs_"+a:paired(rows,a,b) for a,b in pairs})


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("paths",type=Path,nargs=4)
    cli.add_argument("dest",type=Path)
    opt = cli.parse_args()
    result = evaluate(*(p.resolve() for p in opt.paths))
    with opt.dest.open("x") as f:
        print(json.dumps(result,sort_keys=True,indent=2),file=f)
