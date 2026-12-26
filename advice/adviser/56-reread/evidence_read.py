"""Rotate fresh visual readers. Change only schema order or the registered example grid."""
from argparse import ArgumentParser
from copy import deepcopy
from itertools import permutations
import os
from pathlib import Path

from native_read import execute, prepare as original_plan
from native_size import panel, Ask, Client, identity, check, digest
from local_pass import bind, BUDGET, look

VERSION = "q4-check-order-v1"
ARMS = ("repeat","evidence")


def transpose(req):
    # The serialised wire order, not Python dictionary equality, matters here.
    schema = deepcopy(req["schema"])
    rows = schema["properties"]["rows"]["properties"]
    check(rows)
    # qwen_look shares one schema object across the target rows.
    for key,template in rows.items():
        row = rows[key] = deepcopy(template)
        fields = row["properties"]
        check(list(fields)==row["required"]==["final","checks"])
        row["properties"] = {k:fields[k] for k in ("checks","final")}
        row["required"] = list(row["properties"])
    return dict(req,schema=schema)


def prepare(root,base,ledger):
    pilot = original_plan(root,base,ledger)
    client = Client(replay=True)
    jobs,records = [],[]
    orders = list(permutations(ARMS))
    parents = {"native12-inputs":pilot["inputs"]}
    for i,(job,item) in enumerate(zip(panel(root,base,ledger),pilot["records"],strict=True)):
        p,targets,variants,areas = job
        req = variants["repeat"]
        keys = [t.key for t in targets]
        check(keys==item["rows"] and p==item["page"])
        bodies = dict(repeat=req,evidence=transpose(req))
        pins = {k:identity(client,q) for k,q in bodies.items()}
        check(pins["repeat"]==item["pins"]["repeat"] and pins["repeat"]!=pins["evidence"])
        check(tuple(bodies)==ARMS)
        jobs.append((p,targets,bodies,areas))
        records.append(dict(page=p,rows=keys,order=list(orders[i%len(orders)]),pins=pins))
    check(len(records)==73 and sum(len(r["rows"]) for r in records)==212)
    return dict(pipeline=VERSION,parents=parents,budget=BUDGET,context=pilot["context"],records=records),jobs


def sizes(server,plan,jobs):
    server.check()
    ctx = server.request("/props")["default_generation_settings"]["n_ctx"]
    check(ctx==plan["context"])
    ask = Ask(server,None)
    counts = []
    for item,(_,_,bodies,_) in zip(plan["records"],jobs,strict=True):
        row = {}
        for arm,q in bodies.items():
            key,n,limit = ask.image_size(**dict(q,max_tokens=4096))
            check(key==item["pins"][arm][1] and n+limit<=ctx)
            row[arm] = [n,limit]
        if "evidence" in row:
            check(row["repeat"]==row["evidence"])
        counts.append(row)
    return counts


def run(root,base,ledger,mode):
    plan,jobs = prepare(root,base,ledger)
    if mode=="plan":
        print("Planned",len(jobs)*len(ARMS))
        return
    server = Client(replay=mode=="replay",timeout=1800)
    folder = base/"evidence"
    path = folder/"sizes.json"
    if not server.replay:
        bind(path,sizes(server,plan,jobs),False)
    plan["sizes"] = digest(path.read_bytes())
    pin,counts = execute(folder,plan,jobs,server,ARMS,VERSION)
    print("Completed",mode,counts,pin,flush=True)


if __name__=="__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("mode",choices=("plan","read","replay"))
    args = cli.parse_args()
    run(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.mode)
