"""Count actual differences between Astra stages. No manuscript strings in the report."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys

from context_sources import scan, read
from context_record import FIELDS
from paired_content import project
from transfer import require

RANK = {"low":0,"medium":1,"high":2}


def counts(parent,updated,links):
    old,new = parent["lines"],updated["lines"]
    require(parent["page"]==updated["page"] and len(old)==len(new),"Different parent")
    focus = set(updated["focus"])
    require(len(focus)==len(updated["focus"]) and focus <= set(range(1,len(old)+1)), "Bad focus")
    given = {k["id"] for k in updated["changes"]}
    require(len(given)==len(updated["changes"]) and given<=focus,"Bad patch list")
    observed = set()
    c = Counter(pages=1,regions=len(old),focus=len(focus),sources=len(links),
                pages_using_context=int(bool(links)),supplements=len(updated["supplements"]),
                pages_supplemented=int(bool(updated["supplements"])))
    for i,(before,after) in enumerate(zip(old,new,strict=True),1):
        changed = {field for field in before.keys() | after.keys() if before.get(field)!=after.get(field)}
        require(before["id"]==after["id"]==i and changed <= FIELDS, "Row identity changed")
        if not changed:
            continue
        observed.add(i)
        c["changed"] += 1
        for field in changed:
            c["field_"+field] += 1
        if "text" not in changed:
            c["without_text_change"] += 1
        else:
            c["only_text"] += int(changed=={"text"})
            a,b = project(before["text"],True),project(after["text"],True)
            c["changed_literal_projection"] += int(a.literal!=b.literal)
            c["changed_word_projection"] += int(a.words!=b.words)
            c["changed_formula_count"] += int(a.marks!=b.marks)
            c["changed_editorial_flags"] += int(a.flags!=b.flags)
        if "confidence" in changed:
            up = RANK[after["confidence"]]>RANK[before["confidence"]]
            c["confidence_up" if up else "confidence_down"] += 1
    require(observed==given, "Mismatch between patches and changed regions")
    c.update(pages_changed=int(bool(observed)),pages_text_changed=int(c["field_text"]>0),
             pages_words_changed=int(c["changed_word_projection"]>0))
    return c


def evaluate(root,base,ledger):
    index = scan(root,base,ledger)
    totals = {"1927":Counter(),"1934":Counter()}
    a = root/base/"astra-reader"
    for p,r in index["pages"].items():
        first,h = read(a/"readings"/(p+".json"))
        later,x = read(a/"revisions"/(p+".json"))
        require((h,x)==(r["first"],r["revision"]) and later["parent_sha256"]==h
                and first["page"]==p,"Changed reading")
        totals["1927" if p.startswith("A") else "1934"].update(counts(first,later,r["context"]))
    require(totals["1927"]["pages"]==110 and totals["1934"]["pages"]==63,"Wrong roster")
    return totals


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    for name in ("root","base","ledger"):
        cli.add_argument("--"+name,type=Path,required=True)
    opt = cli.parse_args()
    try:
        report = evaluate(**vars(opt))
    except Exception as exc:
        sys.exit("Context counts withheld. "+type(exc).__name__)
    print(json.dumps(report,indent=2,sort_keys=True))
