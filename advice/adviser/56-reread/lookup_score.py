"""What changed when the ink reader could request examples of disputed words?"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from compare import (check, decode, digest, verify, receipt, paired, summary,
                     word_edits, two_pass, projection)
from passage_score import outcomes
from recovered import classes, words, bounds
from gallery_audit import stems
from lookup import SIDES, ARMS, FIRST, LOOKUP


def locked(root,ledger,run):
    verify(root,ledger,run,"batch")
    raw = (ledger/receipt(run,"batch")).read_bytes()
    record = decode(raw)
    check(record["run"]==run)
    def read(file):
        body = file.read_bytes()
        pin = digest(body)
        check(record["outputs"][file.relative_to(root).as_posix()]==pin)
        return decode(body),pin
    return read,digest(raw)


def gate(root,base,ledger):
    data,pins = {},{}
    for arm in ARMS:
        run = "q4-lookup-"+arm
        read,pins[run] = locked(root,ledger,run)
        path = base/"lookup"/arm
        seal,_ = read(path/"sealed.json")
        plan,key = read(path/"plan.json")
        check(plan["pipeline"]==LOOKUP and plan["arm"]==arm and key==seal["plan"])
        labels = {}
        for item in plan["requests"]:
            for line in item["keys"]:
                position = (item["page"],line)
                check(position not in labels and item["page"] in FIRST)
                labels[position] = item["labels"]
        check(sum(m["changed"] for m in plan["requests"])==seal["changed"])
        answers = {}
        for p in FIRST:
            answers[p] = {}
            for side in SIDES:
                ans,pin = read(path/side/f"answers/p{p:03d}.json")
                check(ans["page"]==p and seal["outputs"][side][str(p)]==pin)
                answers[p][side] = ans["rows"]
        data[arm] = (labels,answers,seal,plan["parents"])
    run = "passage12-words"
    read,pins[run] = locked(root,ledger,run)
    baseline,_ = read(base/"passage-counts-a.json")
    records,_,original = outcomes(root,base,ledger)
    for k,v in original.items():
        check(baseline["receipts"][k]==v)
    for arm,(_,_,_,parents) in data.items():
        check(all(original[f"q4-passage-{arm}-{stage}"]==v for stage,v in parents.items()))
    return data,records,pins,baseline["overall"]


def changes(total,ref,values,groups,labels):
    ref = words(ref)
    absent = [w for w in ref if w not in groups]
    total["absent"] += len(absent)
    for side,hyp in values.items():
        _,low,high = bounds(ref,words(hyp),set(absent))
        total[side+"_low"] += low
        total[side+"_high"] += high
    before,after = (set(labels[s]) for s in SIDES)
    check(len(before)==len(after))
    for w in absent:
        for kind,a,b in [("exact",w in before,w in after),
                         ("related",bool(stems([w])&stems(before)),bool(stems([w])&stems(after)))]:
            total[kind+"_gain"] += int(b and not a)
            total[kind+"_loss"] += int(a and not b)


def evaluate(root,base,ledger):
    studies,packets,pins,baseline = gate(root,base,ledger)
    result = {}
    for arm,(labels,answers,seal,_) in studies.items():
        rows,changed,counts = {},{},Counter()
        for p in FIRST:
            packet = packets[arm][p]
            original,pin = projection(root/"data",p)
            groups = classes(original)
            first = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in original}
            versions = dict(answers[p],original=packet["look"])
            output = {s:two_pass(first,packet["text"],reply)[1] for s,reply in versions.items()}
            body = (root/f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
            check(digest(body)==pin)
            for item in decode(body)["lines"]:
                if not item.get("text") or item.get("approx"):
                    continue
                ref = item["text"]
                j = item["line"]
                key = f"{j:02d}"
                examples = labels.get((p,key),dict(repeat=[],target=[]))
                value = {s:by_key[key] for s,by_key in output.items()}
                record = dict(words=len(ref.split()),measures={s:word_edits(ref,v) for s,v in value.items()})
                rows[p,j] = record
                if examples["repeat"]!=examples["target"]:
                    changed[p,j] = record
                else:
                    check(len(set(value.values()))==1)
                changes(counts,ref,value,groups[j],examples)
        names = ["original",*SIDES]
        complete = summary(rows,names)
        check((complete["rows"],complete["words"],counts["absent"])==(146,743,66))
        check(complete["metrics"]["original"]==baseline["metrics"][arm+"_ink"])
        result[arm] = dict(overall=complete,changed=summary(changed,names),requests=seal["counts"],
                           revised=seal["changed"],absent=counts,
                           target_vs_repeat=paired(rows,"repeat","target"),
                           repeat_vs_original=paired(rows,"original","repeat"))
    return dict(result=result,receipts=pins)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
