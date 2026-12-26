"""Private anonymous A/B predictions. Print only counts and file digests."""
import argparse
from collections import Counter
import json
from pathlib import Path
import math
import os

from items import check,digest

PANEL = "f645c575a80023449060b38ed36c86ba5af4236a282f846e21df5e8e7b270c49"
IDS = [f"i{i:04d}" for i in range(1,136)]
VOCAB = {"A","B","other","neither","unclear","unstable","missing","tie"}


def side(margin):
    if margin is None:
        return "missing"
    check(type(margin) in (float,int) and math.isfinite(margin))
    return "A" if margin>0 else "B" if margin<0 else "tie"


def tab(rows):
    check(set(rows)==set(IDS) and all(v in VOCAB for v in rows.values()))
    return ("item\tvote\n"+"".join(k+"\t"+rows[k]+"\n" for k in IDS)).encode("ascii")


def confirmed(work,name):
    a,b = [(work/(name+"-"+i+".json")).read_bytes() for i in "ab"]
    check(a==b,"independent replays differ")
    return json.loads(a),digest(a)


def prior_votes(v,both):
    if both and not v["both"]:
        return "missing"
    vote = v["vote"]
    if vote in ("A","B","other"):
        return vote
    check(vote in ("mask","not_single","empty","ambiguous","gap","no_anchor",
                   "compound","same","unlocated"))
    return "missing"


def early(work):
    prior,h = confirmed(work,"prior")
    visual,g = confirmed(work,"visual")
    check(prior["archive"]==visual["sources"]["archive"]==PANEL)
    check(prior["schema"]=="h39-prior-v1" and visual["schema"]=="h39-visual-v1")
    check(set(prior["items"])==set(visual["scores"])==set(IDS))
    for layer in ("astra","strict","optical"):
        for context,where,both in (("current","current",False),("current","both",True),
                                    ("shifted","shifted",False)):
            yield "prior_"+layer+"_"+where,h,{
                k:prior_votes(v[context][layer],both) for k,v in prior["items"].items()}
    for layer in ("template","ctc"):
        for mode in ("observed","shifted","adjusted"):
            yield layer+"_"+mode,g,{
                k:side(v.get(layer,{}).get(mode)) for k,v in visual["scores"].items()}


def emit(dest,streams):
    dest.mkdir(parents=True,exist_ok=True,mode=0o700)
    summary = {}
    for name,pin,rows in streams:
        raw = tab(rows)
        f = dest/(name+".tsv")
        if not f.exists():
            with f.open("xb") as out:
                out.write(raw)
        check(f.read_bytes()==raw)
        counts = Counter("choice" if v in ("A","B") else v for v in rows.values())
        summary[name] = dict(sha256=digest(raw),parent=pin,counts=dict(counts))
    return summary


if __name__=="__main__":
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("work",type=Path)
    opt = cli.parse_args()
    print(json.dumps(emit(opt.work/"early",early(opt.work)),sort_keys=True,indent=2))
