"""Aggregate separate Astra image repeats only after verifying the primary comparison."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys

import notebook_gate as primary
from paired_adapter import ROLE_MAP, box, page_counts
from paired_content import Diplomatic
from paired_regions import Region
import repeat_content
from repeat_gate import checked, decode, require, roster, sha, validate
from transfer import order

# Only the new repeat readers used these dispositions. Keep the primary map fixed.
REPEAT_ROLES = {
    **ROLE_MAP,
    **dict.fromkeys(("caption","exercise","footnote","fragment","name","note"),"other_text"),
    "deletion":"cancellation", "revision":"nontext", "group":"nontext",
}


def convert(item, size):
    require(item["image_size"]==size and type(item["lines"]) is list, "Image size or line list")
    geom,content = [],{}
    for i,r in enumerate(item["lines"],1):
        require(type(r["id"]) is int and r["id"]==i and type(r["rows"]) is list, "Disordered records")
        require(r["role"] in REPEAT_ROLES,"Unknown role")
        geom.append(Region(i,tuple(r["rows"]),box(r["bbox"],*size)))
        content[i] = Diplomatic(r["text"],REPEAT_ROLES[r["role"]],r["confidence"])
    return geom,content


def content(page,binding,data,raw):
    page_counts(page,binding,**data)  # Validates hashes, proposal and strict layer order.
    earlier = decode(data["diplomatic"])
    later = decode(raw)
    size = earlier["image_size"]
    ids = [r["line"] for r in decode(data["geometry"])]
    q = {r["line"]:r["text"] for r in decode(data["strict"])["lines"]}
    return repeat_content.compare(ids,*convert(earlier,size),*convert(later,size),q)


def table(schedule,team,g,p):
    volume = "1927" if p.startswith("A") else "1934"
    if g:
        return volume+"_expansion"
    names = sorted(t for t,ids in schedule[0].items() if p in ids)
    require(len(names)==2,"Wrong audit assignment")
    return volume+"_audit_"+str(1+names.index(team))


def pool(root, schedule, locations, selected, bindings):
    tables = {}
    seen = set()
    for t,g,p in sorted(selected):
        where = table(schedule,t,g,p)
        require((where,p) not in seen,"Duplicate in panel")
        seen.add((where,p))
        files,binding = bindings[p]
        data = {field:checked(root,name).read_bytes() for field,name in files.items()}
        path,digest,_ = locations[t,g,p]
        raw = checked(root,path).read_bytes()
        require(sha(raw)==digest,"Changed repeat")
        counts = content(p,binding,data,raw)
        panel = tables.setdefault(where,dict(pages=0))
        panel["pages"] += 1
        for name,c in counts.items():
            panel.setdefault(name,Counter()).update(c)
    return tables


def evaluate(root,base,ledger,original):
    population = roster(root,base,ledger)
    schedule,locations,selected,stats = population
    raw = original.read_bytes()
    report = primary.evaluate(root,base,ledger)
    require(decode(raw)==json.loads(json.dumps(report,allow_nan=False)), "Different primary comparison")
    pages = order()
    hashes,bindings = primary.prepare(root,base,ledger,pages)
    require(len(hashes)==1041,"Incomplete primary")
    validate(root,base,ledger,schedule,locations,bindings)
    tables = pool(root,schedule,locations,selected,bindings)
    require(roster(root,base,ledger)==population and primary.complete(ledger,pages)[0]==hashes
            and original.read_bytes()==raw, "Closure changed")
    return dict(progress=stats,panels=tables)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for name in ("root","base","ledger","original"):
        cli.add_argument("--"+name,type=Path,required=True)
    opt = cli.parse_args()
    try:
        stats = evaluate(**vars(opt))
    except Exception as exc:
        print("Repeat comparison withheld.",type(exc).__name__,file=sys.stderr)
        sys.exit(1)
    print(json.dumps(stats,sort_keys=True,allow_nan=False,indent=2))
