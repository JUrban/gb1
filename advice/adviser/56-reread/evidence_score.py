"""Audit actual response field order, confirmations and final readings in the pilot."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from compare import check, digest, decode, paired, summary
from lookup_score import locked
from native_score import collect, strata
from evidence_read import ARMS, VERSION, prepare
from roster import FIRST
from checks import tally


def wire_order(read,path,plan,arm,choices):
    stats = Counter()
    seen = set()
    for item in plan["records"]:
        pins = item["pins"][arm]
        choice,_ = read(path/"decisions"/(pins[0]+".json"))
        check(choice["pins"]==pins)
        stats[choice["status"]] += 1
        if choice["status"]!="read":
            continue
        key = pins[int(choice["retry"])]
        obj,pin = read(path/"requests"/(key+".json"))
        check(pin==choice["response"] and obj["sha256"]==key)
        p = item["page"]
        response = obj["answer"]
        check(response["page"]==p and set(response["rows"])==set(item["rows"]))
        for k,r in response["rows"].items():
            check((p,k) not in seen and choices[p][k]["checks"]==r["checks"])
            seen.add((p,k))
            check(list(r) in (["final","checks"],["checks","final"]))
            stats.update(rows=1,checks_first=int(list(r)[0]=="checks"))
    check(seen=={(p,k) for p,rows in choices.items() for k in rows})
    return stats


def gate(root,base,ledger):
    plan,_ = prepare(root,base,ledger)
    return sealed(root,base,ledger,base/"evidence",plan,ARMS,VERSION,"q4-order12-")


def sealed(root,base,ledger,folder,plan,arms,version,prefix):
    plan = dict(plan)
    plan["sizes"] = digest((folder/"sizes.json").read_bytes())
    raw = (folder/"plan.json").read_bytes()
    check(decode(raw)==plan)
    seal = decode((folder/"sealed.json").read_bytes())
    check(seal["plan"]==digest(raw) and set(seal["arms"])==set(arms))
    read,pin = locked(root,ledger,"native12-inputs")
    sizes,_ = read(base/"native-sizes.json")
    check(plan["parents"]["native12-inputs"]==pin)
    pins = dict(plan["parents"])
    choices,counts = {},{}
    for arm in arms:
        run = prefix+arm
        read,pins[run] = locked(root,ledger,run)
        path = folder/arm
        report,key = read(path/"sealed.json")
        check(report["arm"]==arm and key==seal["arms"][arm] and report["pipeline"]==version)
        check(report["plan"]==seal["plan"] and sum(report["counts"].values())==len(plan["records"]))
        choices[arm] = {}
        for p in FIRST:
            ans,key = read(path/f"answers/p{p:03d}.json")
            check(ans["page"]==p and key==report["outputs"][str(p)])
            choices[arm][p] = ans["rows"]
        stats = wire_order(read,path,plan,arm,choices[arm])
        check(all(stats[k]==v for k,v in report["counts"].items()))
        counts[arm] = stats
    return choices,counts,pins,strata(sizes)


def evaluate(root,base,ledger):
    choices,counts,pins,sizes = gate(root,base,ledger)
    spans = {a:{k:Counter() for k in ("confirmed","confirmed90","unsure")} for a in ARMS}
    def observe(p,k,ref,values):
        for arm in ARMS:
            tally(Counter(),spans[arm],ref,values["strict"],values[arm],choices[arm][p].get(k))
    rows,_,total,receipts = collect(root,base,ledger,choices,sizes,observe)
    pins.update(receipts)
    overall = summary(rows,("strict","previous",*ARMS))
    check((len(rows),overall["words"],total["lexical"],total["absent"])==(146,743,615,66))
    result = dict(overall=overall,spans=spans,lexical=total,requests=counts,receipts=pins,
                  evidence_vs_repeat=paired(rows,"repeat","evidence"),
                  repeat_vs_previous=paired(rows,"previous","repeat"))
    return result


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
