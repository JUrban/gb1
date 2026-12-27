"""Verify every private response before bringing in the grading table. Output counts only."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import contextlib
import io
import json
from pathlib import Path
import random
import subprocess

from read92 import ARMS, check, choose, digest, request, run
import repair92 as repair

PLAN = "ffb5a7e9ecfbeeabd1943c2e80b3b1263ffd92c45238858e9d58476e2466b2d0"
SIZES = "17ffa862d91197362e69bf58869a87b309b260b4925b6d548687041acf264f43"


def paired(rows,left,right):
    pages = defaultdict(list)
    result = Counter()
    for c in rows:
        a,b = c[left],c[right]
        before,after = a==c["truth"],b==c["truth"]
        result["before_right"] += int(before)
        result["after_right"] += int(after)
        result["gained"] += int(after and not before)
        result["lost"] += int(before and not after)
        result["changed_miss"] += int(not before and not after and a!=b)
        result["invalid_either"] += int(a is None or b is None)
        pages[c["page"]].append(int(after)-int(before))
    samples = [(sum(v),len(v)) for _,v in sorted(pages.items())]
    n = len(samples)
    check(n>0 and result["gained"]-result["lost"]==sum(s for s,_ in samples))
    result.update(words=len(rows),pages=n,better_pages=sum(s>0 for s,_ in samples),
                  worse_pages=sum(s<0 for s,_ in samples))
    rng = random.Random(920041)
    draws = []
    for _ in range(10000):
        sample = rng.choices(samples,k=n)
        draws.append(100*sum(s for s,_ in sample)/sum(k for _,k in sample))
    draws.sort()
    return dict(result,interval_pp=[round(draws[j],3) for j in (250,9750)])


def summary(rows,arms):
    check(len(rows)>0)
    return dict(words=len(rows),correct={k:sum(r[k]==r["truth"] for r in rows) for k in arms},
                invalid={k:sum(r[k] is None for r in rows) for k in arms})


def score(cards,plan,replies,final):
    # This point is reached only after run(...,"replay") in the host CLI.
    table = repair.panel()
    rows = []
    for field in ("left","row","ahead"):
        lines = subprocess.check_output(["node","run.mjs",field],cwd=repair.STUDY).decode().splitlines()
        for i,(card,line) in enumerate(zip(cards,lines,strict=True)):
            check(str(i+1)+" "+request(card,field)["prompt"]==line)
    for c,r in zip(cards,table,strict=True):
        check(c["root"]==r["root"] and (r["more"]=="true")==(c["other"] is not None))
        rows.append(dict(page=int(r["id"].split(".")[0]),root=r["root"],truth=r["truth"],
                         more=c["other"] is not None,edge=not c["same"]))
    groups = defaultdict(list)
    for job,reply in zip(plan,replies,strict=True):
        i,k = job["index"],job["arm"]
        value = choose(reply)
        check(k not in rows[i] and (k!="other" or rows[i]["more"]))
        rows[i][k] = rows[i]["root"]+value if value is not None else None
        groups[job["pin"]].append(value)
    check(all(set(ARMS)&r.keys()==set(ARMS if r["more"] else ARMS[:3]) for r in rows))
    more = [r for r in rows if r["more"]]
    edge = [r for r in rows if r["edge"]]
    check((len(rows),len(more),len(edge),len(groups))==(83,63,4,302))
    reps = [v for v in groups.values() if len(v)>1]
    shapes = lambda tokens:["word" if x not in ("?","|") else x for x in tokens]
    check(sum(c["other"] is not None and shapes(c["next"])==shapes(c["other"]) for c in cards)==51)
    cuts = [
        ("row_vs_left",rows,"left","row"),
        ("ahead_vs_row",rows,"row","ahead"),
        ("ahead_vs_row_more",more,"row","ahead"),
        ("ahead_vs_other",more,"other","ahead"),
        ("other_vs_row",more,"row","other")]
    return dict(plan=PLAN,replay=final,overall=summary(rows,ARMS[:3]),more=summary(more,ARMS),
                edge=summary(edge,ARMS[:3]),
                families={k:summary([r for r in rows if r["root"]==k],ARMS[:3])
                          for k in sorted({r["root"] for r in rows})},
                contrasts={k:paired(sample,a,b) for k,sample,a,b in cuts},
                repeats=dict(groups=len(reps),complete_equal=sum(None not in v and len(set(v))==1 for v in reps)),
                repair=repair.compare(table,{a:[r[a] for r in rows] for a in ARMS[:3]}))


def evaluate(dest):
    check(digest((dest/"plan.json").read_bytes())==PLAN and digest((dest/"sizes.json").read_bytes())==SIZES)
    with contextlib.redirect_stdout(io.StringIO()):
        data=run(dest,"replay")
    return score(*data)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest",type=Path)
    opt = cli.parse_args()
    print(json.dumps(evaluate(opt.dest.resolve()),sort_keys=True,indent=2))
