"""Evaluate the minimum verdict requirement fixed on twelve pages, then the remaining 63."""
from argparse import ArgumentParser
import json
from pathlib import Path

from compare import (panel, word_edits, projection, check, decode, digest, roster, reader, two_pass,
                     FIRST, paired, summary)
from conjectures import primary
from lookup_score import locked

NAMES = ("strict","ink","with_verdict")


def guarded(reply,strict,ink):
    if any(c["verdict"] in {"corrected","reverted"} for c in (reply or {}).get("checks",[])):
        return ink
    return strict


def report(rows):
    changed = {k:v for k,v in rows.items() if v["changed"]}
    return dict(all_rows=summary(rows,NAMES),affected=summary(changed,NAMES),
                guarded_vs_ink=paired(rows,"ink","with_verdict"),
                guarded_vs_strict=paired(rows,"strict","with_verdict"))


def assemble(root,base,ledger):
    answer,pins,previous = primary(root,base,ledger,"complete")
    groups = {"pilot":{},"extension":{}}
    for p in panel("complete")[0]:
        prior,_,_ = reader(base,answer,"qwen",p,roster()[1][p])
        original,pin = projection(root/"data",p)
        first = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in original}
        strict,ink = two_pass(first,*prior)
        body = (root/f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(digest(body)==pin)
        page = {}
        for item in decode(body)["lines"]:
            if not item.get("text") or item.get("approx"):
                continue
            j = item["line"]
            k = f"{j:02d}"
            final = guarded(prior[1].get(k),strict[k],ink[k])
            values = dict(strict=strict[k],ink=ink[k],with_verdict=final)
            page[p,j] = dict(words=len(item["text"].split()),changed=final!=ink[k],
                             measures={s:word_edits(item["text"],v) for s,v in values.items()})
        agg = summary(page,NAMES)
        old = previous[str(p)]
        check(agg["rows"]==old["rows"] and agg["words"]==old["words"])
        for name,field in [("strict","qwen_text"),("ink","qwen_ink")]:
            check(agg["metrics"][name].get("errors",0)==old["errors"][field])
        groups["pilot" if p in FIRST else "extension"].update(page)
    return groups,pins


def evaluate(root,base,ledger):
    groups,pins = assemble(root,base,ledger)
    result = {k:report(rows) for k,rows in groups.items()}
    for mode,n in [("pilot",12),("complete",75)]:
        run = f"checks{n}-words"
        read,pins[run] = locked(root,ledger,run)
        counts,_ = read(base/f"checks-{mode}-a.json")
        check(counts["panel"]==mode)
        categories = counts["scored_rows"]
        names = ["pilot"] if mode=="pilot" else list(result)
        expected = categories["proposal"].get("after",0)+sum(
            g.get("before",0) for key,g in categories.items() if key!="proposal")
        check(expected==sum(result[g]["all_rows"]["metrics"]["with_verdict"]["errors"] for g in names))
    check(result["pilot"]["guarded_vs_ink"]["delta"]==-1)
    check(result["extension"]["all_rows"]["rows"]==394 and result["extension"]["all_rows"]["words"]==2504)
    return dict(results=result,receipts=pins)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
