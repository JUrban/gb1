"""Evaluate already selected grids on the fixed 615 lexical occurrences. Counts only."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from roster import check, decode, digest, projection, FIRST, roster
from reader_ledger import receipt, verify
from recovered import GROUPS, classes, words
from local_pass import look
from gallery_audit import stems

METHODS = ("original","matched","shifted")
LIMITS = (1,5,10,30)


def seal(root,base,ledger):
    pins = {}
    objects = {}
    for run,name in [("ink-search-grids-v2","search-grids-a.json"),
                     ("gallery12-coverage","gallery_audit-pilot-a.json")]:
        verify(root,ledger,run,"batch")
        raw = (ledger/receipt(run,"batch")).read_bytes()
        path = base/name
        frozen = path.read_bytes()
        check(decode(raw)["outputs"][path.relative_to(root).as_posix()]==digest(frozen))
        objects[run] = decode(frozen)
        pins[run] = digest(raw)
    grids = objects["ink-search-grids-v2"]
    check(grids["search"]==digest((ledger/receipt("ink-search12","batch")).read_bytes()))
    return grids["requests"],objects["gallery12-coverage"],pins


def table(queries,extra=0):
    by_row = {}
    volume = Counter()
    for i,query in enumerate(queries):
        page = query["page"]
        ctrl = query["control"]
        check(i!=ctrl and queries[ctrl]["page"]==page)
        labels = {m:set(query["labels"][m]) for m in METHODS}
        original = labels["original"]
        for m in METHODS:
            added = extra if m!="original" else 0
            check(len(labels[m])==len(query["labels"][m])==len(original)+added)
            if added:
                check(query["labels"][m][:len(original)]==query["labels"]["original"])
            volume[m+"_changed"] += int(original!=labels[m])
            volume[m+"_replaced"] += len(labels[m]-original)
        for key,a,b in zip(query["rows"],query["matched"],query["shifted"],strict=True):
            check((page,key) not in by_row)
            by_row[page,key] = (labels,dict(matched=a,shifted=b))
    return by_row,volume


def one(c,word,bank,displayed):
    c["total"] += 1
    c["available"] += int(word in bank)
    if displayed is None:
        return
    c["strip"] += 1
    labels,proposals = displayed
    old = word in labels["original"]
    for m in METHODS:
        exact = word in labels[m]
        c[m] += int(exact)
        c[m+"_gain"] += int(exact and not old)
        c[m+"_loss"] += int(old and not exact)
        c[m+"_related"] += int(bool(look._stems(word)&stems(labels[m])))
        if m in proposals:
            for n in LIMITS:
                c[f"{m}_top{n}"] += int(word in proposals[m][:n])


def summarize(root,base,queries,previous,pins,extra=0):
    by_row,volume = table(queries,extra)
    check(len(queries)==73 and len(by_row)==212)
    counts = {g:Counter() for g in GROUPS}
    for p in FIRST:
        rows,pin = projection(root/"data",p)
        groups = classes(rows)
        folder = base/f"qwen/pilot/look/f{roster()[1][p]}"
        bank = set(look._gallery_index(folder,p))
        body = (root/f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(digest(body)==pin)
        for item in decode(body)["lines"]:
            if not item.get("text") or item.get("approx"):
                continue
            j = item["line"]
            presented = by_row.get((p,f"{j:02d}"))
            for w in words(item["text"]):
                one(counts[groups[j].get(w,"absent")],w,bank,presented)
    total = Counter()
    for g,c in counts.items():
        old = previous["counts"][g]
        for x,y in (("total","total"),("strip","strip"),("available","available"),
                    ("original","shown"),("original_related","related_shown")):
            check(c[x]==old[y])
        for m in METHODS:
            check(c[m]==c["original"]+c[m+"_gain"]-c[m+"_loss"])
        total.update(c)
    absent = counts["absent"]
    check((total["total"],absent["total"],absent["available"])==(615,66,30))
    proceed = (absent["matched"]>max(absent["original"],absent["shifted"]) and
               total["matched"]>=total["original"])
    return dict(counts=counts,total=total,volume=volume,proceed=proceed,receipts=pins)


def evaluate(root,base,ledger):
    return summarize(root,base,*seal(root,base,ledger))


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
