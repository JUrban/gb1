"""On the 66 missing tokens, did the reader use a newly available label?"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from compare import check, decode, digest, projection
from native_score import collect
from recovered import bounds, classes, words
from sheet_read import ARMS
from sheet_score import gate


def exposure(labels, w):
    if labels is None:
        return "no_request"
    if w in labels["original"]:
        return "original"
    matches = [k for k in ("matched","shifted") if w in labels[k]]
    return "_and_".join(matches) or "neither"


def evaluate(root, base, ledger):
    choices, requests, pins, sizes = gate(root, base, ledger)
    check(all(requests[k]["read"] == 73 for k in ARMS))
    raw = (base/"sheet-plan-a.json").read_bytes()
    check(decode(raw)["records"] == decode((base/"sheet-read/plan.json").read_bytes())["records"])
    panels, optical = {}, {}
    for item in decode(raw)["records"]:
        page = item["page"]
        if page not in optical:
            optical[page] = classes(projection(root/"data",page)[0])
        for key in item["rows"]:
            check((page,key) not in panels)
            panels[page,key] = item["labels"]
    check(panels.keys() == sizes.keys())
    data = {}
    agreement = Counter()

    def observe(page, key, ref, values):
        tokens = words(ref)
        shown = panels.get((page,key))
        missing = Counter(w for w in tokens if w not in optical[page][int(key)])
        for w, n in missing.items():
            label = exposure(shown,w)
            c = data.setdefault(label, Counter())
            c.update(reference=n)
            hits = {}
            for arm in ARMS:
                hyp = words(values[arm])
                _, lo, hi = bounds(tokens,hyp,{w})
                hits[arm] = lo,hi
                c.update({arm+"_emitted":hyp.count(w), arm+"_low":lo, arm+"_high":hi})
            if len(set(hits.values())) == 1:
                agreement["same_bounds"] += n
            else:
                agreement["different_bounds"] += n

    _,_,total,_ = collect(root,base,ledger,choices,sizes,observe)
    check(sum(c["reference"] for c in data.values()) == total["absent"] == 66)
    for k,n in (("matched",7),("shifted",2)):
        check(sum(c["reference"] for g,c in data.items() if k in g or g=="original")==n)
    for arm in ARMS:
        for part in ("_low","_high"):
            field = arm+part
            check(sum(c[field] for c in data.values()) == total[field])
    return dict(by_exposure=data, agreement=agreement, plan=digest(raw),
                receipts={k:v for k,v in pins.items() if k.startswith("q4-sheet12-")})


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("paths", type=Path, nargs=3)
    print(json.dumps(evaluate(*(p.resolve() for p in cli.parse_args().paths)),
                     sort_keys=True, indent=2))
