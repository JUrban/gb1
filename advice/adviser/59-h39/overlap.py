"""Aggregate comparisons on the committed H39 votes. No key, word or preferred side."""
from collections import Counter
import argparse
import json
from pathlib import Path

from export_votes import early, tab, PANEL, IDS
from items import check, digest, ending, prepare
from physical import verified, index, locate

PIN = "3a06b22eac794e9ada26d6036e879715a9ca049b8700a3385330d8b2bbe46f7e"
AB = ("A","B")


def agreement(ids,left,right):
    out = Counter(dict.fromkeys(("same","different","left_only","right_only","neither_decides"),0))
    for k in ids:
        a,b = left[k],right[k]
        if a in AB and b in AB:
            out["same" if a==b else "different"] += 1
        elif a in AB:
            out["left_only"] += 1
        elif b in AB:
            out["right_only"] += 1
        else:
            out["neither_decides"] += 1
    return dict(out)


def comparison(ids,reference,observed,shifted,pages):
    """Match support, count flips, check sensitivity to dropping one physical page."""
    delta = Counter()
    hits = Counter(dict.fromkeys(("real_only","shift_only","both","neither"),0))
    for k in ids:
        a,x,y = reference[k],observed[k],shifted[k]
        if not all(v in AB for v in (a,x,y)):
            continue
        hits[("both" if a==y else "real_only") if a==x else
             ("shift_only" if a==y else "neither")] += 1
        delta[pages[k]] += int(a==x)-int(a==y)
    net = sum(delta.values())
    bounds = [net-change for change in delta.values()]
    check(net==hits["real_only"]-hits["shift_only"])
    return dict(hits,total=sum(hits.values()),pages=len(delta),net=net,
                omit_one_net=[min(bounds),max(bounds)] if len(bounds)>1 else None)


def early_tables(work):
    pins = json.loads(verified(Path(__file__).with_name("early.json"),PIN))
    tables = {}
    for name,parent,rows in early(work):
        record = pins[name]
        raw = verified(work/"early"/(name+".tsv"),record["sha256"])
        check(parent==record["parent"] and tab(rows)==raw)
        tables[name] = rows
    check(set(tables)==set(pins) and len(tables)==15)
    return tables


def summarize(work,base):
    tables = early_tables(work)
    items,_,stats = prepare(work/"packet.tar",PANEL)
    placed = locate(items,index(base))
    check(set(placed)==set(IDS))
    pages = {k:v.page for k,v in placed.items()}
    row = {k:(v.page,v.line) for k,v in placed.items()}
    size = Counter(row.values())
    check(stats["rows"]==len(size)==86)
    groups = dict(all=IDS,endings=[],others=[],alone=[],shared=[])
    for k,it in items.items():
        groups["endings" if ending(*it.pair) else "others"].append(k)
        groups["alone" if size[row[k]]==1 else "shared"].append(k)
    check(list(map(len,groups.values()))==[135,71,64,54,81])
    result = {}
    for mode in ("current","both"):
        opt,qwen,astra = [tables["prior_"+name+"_"+mode] for name in ("optical","strict","astra")]
        group_stats = {}
        for group,ids in groups.items():
            group_stats[group] = agreement(ids,opt,qwen)
        for label,other in (("optical",opt),("strict",qwen)):
            group_stats[label+"_astra"] = agreement(IDS,other,astra)
        result[mode] = group_stats
        for model,ref in (("optical",opt),("strict",qwen),("astra",astra)):
            for layer in ("template","ctc"):
                result[mode+"_"+model+"_"+layer] = comparison(
                    IDS,ref,tables[layer+"_observed"],tables[layer+"_shifted"],pages)
    return result


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("work",type=Path)
    cli.add_argument("base",type=Path)
    print(json.dumps(summarize(**vars(cli.parse_args())),sort_keys=True,indent=2))
