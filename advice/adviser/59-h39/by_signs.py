"""Anonymous H39 production groups and paired coverage of replayed ink and German decisions."""
import argparse
from collections import Counter
import json
from pathlib import Path

from export_votes import IDS, tab
from items import check, digest
from signs import classify, KINDS, SHARED

DECISIONS = ("A","B")
OTHER = ("neither","unclear","unstable","missing")
PIN = "c0260b429c8daa207b50dbfcf51a1ff234442d6d5c668773f352d7ef2d7b0665"


def group_table(classes):
    check(set(classes)==set(IDS))
    check(all(g in ("endings","others") and k in KINDS for g,k in classes.values()))
    return ("item\tgroup\tproduction\n"+"".join(
        uid+"\t"+"\t".join(classes[uid])+"\n" for uid in IDS)).encode("ascii")


def load_table(raw):
    rows = {}
    for line in raw.decode("ascii").splitlines()[1:]:
        uid,group,k = line.split("\t")
        rows[uid] = (group,k)
    check(group_table(rows)==raw)
    return rows


def load_votes(returns,arm):
    name = "q4_"+arm
    report = json.loads((returns/(arm+".json")).read_bytes())
    raw = (returns/arm/(name+".tsv")).read_bytes()
    check(report["arm"]==arm and digest(raw)==report["tsvs"][name]["sha256"])
    rows = dict(s.split("\t") for s in raw.decode("ascii").splitlines()[1:])
    check(raw==tab(rows) and all(v in DECISIONS+OTHER for v in rows.values()))
    return rows


def paired(ids,ink,german):
    def tally(votes):
        c = Counter(votes[k] for k in ids)
        check(set(c)<=set(DECISIONS+OTHER))
        return dict(choice=c["A"]+c["B"],**{k:c[k] for k in OTHER})
    pairs = Counter(dict.fromkeys(("same","conflict","ink_only","german_only","no_choice"),0))
    for k in ids:
        x,y = ink[k],german[k]
        if x in DECISIONS and y in DECISIONS:
            pairs["same" if x==y else "conflict"] += 1
        elif x in DECISIONS:
            pairs["ink_only"] += 1
        elif y in DECISIONS:
            pairs["german_only"] += 1
        else:
            pairs["no_choice"] += 1
    return dict(n=len(ids),ink=tally(ink),german=tally(german),paired=dict(pairs))


def compare(groups,ink,german):
    sets = {"shared_sequence":[],"distinct_sequence":[],"others":[]}
    for uid in IDS:
        g,k = groups[uid]
        check(k!="outside")
        sets[("shared_sequence" if k in SHARED else "distinct_sequence")
             if g=="endings" else "others"].append(uid)
    check(list(map(len,sets.values()))==[48,23,64])
    return {k:paired(v,ink,german) for k,v in sets.items()}


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("work",type=Path)
    op = cli.add_subparsers(dest="action",required=True)
    mk = op.add_parser("groups")
    mk.add_argument("base",type=Path)
    mk.add_argument("data",type=Path)
    op.add_parser("compare")
    opt = cli.parse_args()
    file = opt.work/"production.tsv"
    if opt.action=="groups":
        report,groups = classify(opt.work,opt.base,opt.data)
        check(report==json.loads(Path(__file__).with_name("signs.json").read_bytes()))
        raw = group_table(groups)
        if not file.exists():
            with file.open("xb") as out:
                out.write(raw)
        check(file.read_bytes()==raw and digest(raw)==PIN)
        print(digest(raw))
    else:
        raw = file.read_bytes()
        check(digest(raw)==PIN)
        rows = [load_votes(opt.work/"returns",arm) for arm in ("ink","german")]
        print(json.dumps(dict(groups=digest(raw),results=compare(load_table(raw),*rows)),
                         sort_keys=True,indent=2))
