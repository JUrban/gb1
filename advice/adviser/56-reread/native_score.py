"""Score original and guided strips against a new repeat on the same twelve pages."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from compare import (check, digest, decode, paired, summary, word_edits, two_pass,
                     projection, reader, roster)
from conjectures import primary
from lookup_score import locked
from recovered import classes, words, bounds
from native_read import FIRST, VERSION, ARMS, prepare

NAMES = ("strict","previous",*ARMS)


def strata(sizes):
    out = {}
    for item in sizes["calls"]:
        for key,(w,h,a,b) in zip(item["rows"],item["sizes"],strict=True):
            loc = (item["page"],key)
            check(loc not in out and 0<a<=w and 0<b<=h)
            out[loc] = "reduced" if (a,b)!=(w,h) else "unreduced"
    return out


def gate(root,base,ledger):
    folder = base/"native-read"
    raw = (folder/"plan.json").read_bytes()
    plan = decode(raw)
    check(plan==prepare(root,base,ledger))
    seal = decode((folder/"sealed.json").read_bytes())
    check(seal["plan"]==digest(raw) and set(seal["arms"])==set(ARMS))
    read,pin = locked(root,ledger,"native12-inputs")
    sizes,_ = read(base/"native-sizes.json")
    check(plan["inputs"]==pin)
    pins = {"native12-inputs":pin}
    choices,counts = {},{}
    for arm in ARMS:
        run = "q4-native12-"+arm
        read,pins[run] = locked(root,ledger,run)
        path = folder/arm
        report,key = read(path/"sealed.json")
        check(report["arm"]==arm and key==seal["arms"][arm] and report["pipeline"]==VERSION)
        check(report["plan"]==seal["plan"] and sum(report["counts"].values())==len(plan["records"]))
        counts[arm] = report["counts"]
        choices[arm] = {}
        for p in FIRST:
            ans,key = read(path/f"answers/p{p:03d}.json")
            check(ans["page"]==p and key==report["outputs"][str(p)])
            choices[arm][p] = ans["rows"]
    return choices,counts,pins,strata(sizes)


def count(total,ref,values,groups):
    tokens = words(ref)
    missing = [w for w in tokens if w not in groups]
    total.update(lexical=len(tokens),absent=len(missing))
    for name,value in values.items():
        _,lo,hi = bounds(tokens,words(value),set(missing))
        total[name+"_low"] += lo
        total[name+"_high"] += hi
    return dict(words=len(ref.split()),absent=len(missing),measures={k:word_edits(ref,v) for k,v in values.items()})


def report(rows):
    return dict(overall=summary(rows,NAMES),
                native_vs_repeat=paired(rows,"repeat","native"),
                guided_vs_native=paired(rows,"native","guided"),
                repeat_vs_previous=paired(rows,"previous","repeat"))


def collect(root,base,ledger,choices,sizes,observe=None):
    answer,receipts,previous = primary(root,base,ledger,"pilot")
    rows = {}
    subsets = {k:{} for k in ("reduced","unreduced","no_image")}
    total = Counter()
    for p in FIRST:
        prior,_,_ = reader(base,answer,"qwen",p,roster()[1][p])
        original,pin = projection(root/"data",p)
        groups = classes(original)
        first = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in original}
        strict,ink = two_pass(first,*prior)
        versions = dict(strict=strict,previous=ink)
        for arm in choices:
            versions[arm] = two_pass(first,prior[0],choices[arm][p])[1]
        body = (root/f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(digest(body)==pin)
        page = {}
        for item in decode(body)["lines"]:
            if not item.get("text") or item.get("approx"):
                continue
            j = item["line"]
            key = f"{j:02d}"
            group = sizes.get((p,key),"no_image")
            values = {s:v[key] for s,v in versions.items()}
            if group=="no_image":
                check(len(set(values.values()))==1)
            if observe is not None:
                observe(p,key,item["text"],values)
            check((p,j) not in rows)
            rows[p,j] = page[p,j] = subsets[group][p,j] = count(total,item["text"],values,groups[j])
        aggregate = summary(page,versions)
        old = previous[str(p)]
        check(all(aggregate[k]==old[k] for k in ("rows","words")))
        for stage,name in [("strict","qwen_text"),("previous","qwen_ink")]:
            check(aggregate["metrics"][stage].get("errors",0)==old["errors"][name])
    return rows,subsets,total,receipts


def evaluate(root,base,ledger):
    choices,counts,pins,sizes = gate(root,base,ledger)
    rows,subsets,total,receipts = collect(root,base,ledger,choices,sizes)
    pins.update(receipts)
    result = report(rows)
    check((len(rows),result["overall"]["words"],total["lexical"],total["absent"])==(146,743,615,66))
    return dict(**result,lexical=total,requests=counts,receipts=pins,
                by_strip={k:report(group) for k,group in subsets.items() if group})


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
