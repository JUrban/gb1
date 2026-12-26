"""Rotate the three paired image requests. One local client and three isolated caches."""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations
import os
from pathlib import Path

from native_size import ARMS, FIRST, panel, identity, Client, digest, decode, check, verify, receipt
from local_pass import one, bind, BUDGET

VERSION = "q4-native-images-v1"
ORDERS = list(permutations(ARMS))


def prepare(root,base,ledger):
    run = "native12-inputs"
    verify(root,ledger,run,"batch")
    raw = (ledger/receipt(run,"batch")).read_bytes()
    path = base/"native-sizes.json"
    frozen = path.read_bytes()
    check(decode(raw)["outputs"][path.relative_to(root).as_posix()]==digest(frozen))
    sizes = decode(frozen)
    check(all(stats["overflow"]==0 for stats in sizes["stats"].values()))
    client = Client(replay=True)
    records = []
    for i,(job,item) in enumerate(zip(panel(root,base,ledger),sizes["calls"],strict=True)):
        p,targets,bodies,areas = job
        check(p==item["page"] and [t.key for t in targets]==item["rows"] and areas==item["sizes"])
        pins = {}
        for arm,q in bodies.items():
            pins[arm] = identity(client,q)
            info = item["details"][arm]
            check(pins[arm]==info["pins"] and info["prompt"]+info["limit"]<=sizes["context"])
        records.append(dict(page=p,rows=item["rows"],order=list(ORDERS[i%len(ORDERS)]),pins=pins))
    check(len(records)==73 and sum(len(r["rows"]) for r in records)==212)
    return dict(pipeline=VERSION,inputs=digest(raw),budget=BUDGET,context=sizes["context"],records=records)


def execute(dest,plan,jobs,server,arms=ARMS,version=VERSION):
    orders = list(permutations(arms))
    checks = {a:Counter() for a in arms}
    answers = {a:{p:{} for p in FIRST} for a in arms}
    seen = set()
    if not server.replay:
        server.check()
        check(not (dest/"sealed.json").exists())
        check(plan["context"]==server.request("/props")["default_generation_settings"]["n_ctx"])
    pin = bind(dest/"plan.json",plan,server.replay)
    for i,(record,job) in enumerate(zip(plan["records"],jobs,strict=True)):
        p,targets,bodies,_ = job
        keys = [t.key for t in targets]
        check(record["page"]==p and record["rows"]==keys and
              record["order"]==list(orders[i%len(orders)]) and
              set(record["pins"])==set(bodies)==set(arms))
        for key in keys:
            check((p,key) not in seen)
            seen.add((p,key))
        for arm in record["order"]:
            rows,decision = one(server,dest/arm,"look",p,targets,bodies[arm],
                                record["pins"][arm],server.replay)
            check(set(rows)==(set(keys) if decision["status"]=="read" else set()))
            answers[arm][p].update(rows)
            checks[arm][decision["status"]] += 1
    reports = {}
    for arm in arms:
        outputs = {}
        for p in FIRST:
            f = dest/arm/f"answers/p{p:03d}.json"
            outputs[str(p)] = bind(f,dict(page=p,rows=answers[arm][p]),server.replay)
        report = dict(arm=arm,pipeline=version,plan=pin,outputs=outputs,counts=checks[arm])
        reports[arm] = bind(dest/arm/"sealed.json",report,server.replay)
    return bind(dest/"sealed.json",dict(plan=pin,arms=reports),server.replay),checks


def run(root,base,ledger,mode):
    plan = prepare(root,base,ledger)
    if mode=="plan":
        print("Planned",len(plan["records"])*len(ARMS))
        return
    server = Client(replay=mode=="replay",timeout=1800)
    pin,counts = execute(base/"native-read",plan,panel(root,base,ledger),server)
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
