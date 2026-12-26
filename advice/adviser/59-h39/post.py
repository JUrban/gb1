"""Publishable counts and private TSVs after a completed, independently replayed Qwen arm."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re

from export_votes import IDS, PANEL, emit
from items import check,digest,prepare,ending
from physical import verified
from judge import decode, run as replay_arm, pair, validate, BUDGET, LIMIT, ALIAS

PLANS = dict(ink="a2ffae532528e3f672f4fdf5b79421341625f1c8d43fe83a1dcf5a94cef1dafd",
             german="a6bbc98990ce4cdbeebb0028f8ef6948f0669fca6721af4bc0cf1d15de428020")


def count(items,rows):
    totals = {"all":Counter(),"endings":Counter(),"others":Counter()}
    for uid,r in rows.items():
        v = "choice" if r in ("A","B") else r
        check(v in ("choice","unstable","neither","unclear","missing"))
        totals["all"][v] += 1
        totals["endings" if ending(*items[uid].pair) else "others"][v] += 1
    check([sum(t.values()) for t in totals.values()]==[135,71,64])
    return totals


def verified_arm(work,arm):
    path = work/arm
    plan = decode(verified(path/"plan.json",PLANS[arm]))
    check(plan["model"]==ALIAS and plan["budget"]==BUDGET and plan["limit"]==LIMIT and
          plan["archive"]==PANEL and plan["arm"]==arm)
    check(set(plan["items"])==set(IDS))
    raw = (path/"votes.json").read_bytes()
    answers = decode(raw)
    check(answers["plan"]==PLANS[arm] and answers["arm"]==arm and set(answers["items"])==set(IDS))
    panel,_,_ = prepare(work/"packet.tar",PANEL)
    tally = Counter()
    rows = {}
    for uid in IDS:
        logs = answers["items"][uid]["orders"]
        check(len(logs)==2)
        replies = []
        for j,r in enumerate(logs):
            check(r is not None and r["request"]==plan["items"][uid][j])
            rec = decode(verified(path/"cache"/(r["request"]+".json"),r["reply"]))
            check(rec["key"]==r["request"] and rec["model"]==ALIAS)
            ans = None
            if r["status"]=="read":
                ans = decode(rec["content"])
                check(rec["finish"]=="stop" and validate(ans))
            check(r["status"] in ("read","length","invalid"))
            tally[r["status"]] += 1
            replies.append(ans)
        rows[uid] = pair(panel[uid],replies)
        check(rows[uid]==answers["items"][uid]["vote"])
    check(sum(tally.values())==270)
    return rows,dict(arm=arm,plan=PLANS[arm],seal=digest(raw),requests=tally,counts=count(panel,rows))


def export(work,base,arm):
    if arm in PLANS:
        replay_arm(work/"packet.tar",PANEL,work,arm,"replay")
        rows,report = verified_arm(work,arm)
        files = [("q4_"+arm,report["seal"],rows)]
    else:
        from dependency import run
        run(work/"packet.tar",PANEL,base,work,"replay")
        panel,_,_ = prepare(work/"packet.tar",PANEL)
        q = (work/"language/queries.json").read_bytes()
        v = (work/"language/verdicts.json").read_bytes()
        data = decode(v)
        check(data["parent"]==digest(q))
        check(set(data["items"])<={k for k,it in panel.items() if ending(*it.pair)})
        files = []
        for s in ("requested","control"):
            rows = {k:data["items"][k]["votes"][s] if k in data["items"] else "missing" for k in IDS}
            files.append(("q4_dependency_"+s,digest(v),rows))
        check(all(re.fullmatch("[a-z_]+",k) and type(n) is int and n>=0 for k,n in data["counts"].items()))
        report = dict(arm=arm,requests=digest(q),seal=digest(v),counts=data["counts"])
    report["tsvs"] = emit(work/"returns"/arm,files)
    return report


if __name__=="__main__":
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("work",type=Path)
    ap.add_argument("base",type=Path)
    ap.add_argument("arm",choices=(*PLANS,"dependency"))
    opt = ap.parse_args()
    result = export(**vars(opt))
    path = opt.work/"returns"/(opt.arm+".json")
    raw = (json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    if not path.exists():
        with path.open("xb") as f:
            f.write(raw)
    check(path.read_bytes()==raw)
    print("Verified",opt.arm,digest(raw))
