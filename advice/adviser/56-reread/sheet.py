"""Preserve original Qwen images and add a separate six-example sheet."""
from argparse import ArgumentParser
from itertools import permutations
import os
from pathlib import Path

from native_read import prepare as original_plan
from native_size import panel, Client, identity, check, digest, decode, verify, receipt
from local_pass import BUDGET, look
from roster import roster, save_new

VERSION = "q4-extra-sheet-v1"
ARMS = ("repeat","matched","shifted")
COUNT = 6


def select(original,ranks):
    used = set(original)
    chosen = []
    queues = [iter(row) for row in ranks]
    while len(chosen)<COUNT:
        n = len(chosen)
        for q in queues:
            word = next((w for w in q if w not in used),None)
            if word is not None:
                chosen.append(word)
                used.add(word)
                if len(chosen)==COUNT:
                    break
        check(len(chosen)>n)
    return chosen


def append(req,original,extra,bank,folder):
    check(len(extra)==len(set(extra))==COUNT and not set(original)&set(extra))
    examples = [(w,look._prepared_file(folder,bank[w][0])) for w in extra]
    check(all(f is not None for w,f in examples))
    jpeg = look._gallery_sheet(examples)
    intro = ("The last image is a gallery grid, read left to right then top to bottom. Labels in order: "
             +", ".join(original)+".")
    check(req["prompt"].count(intro)==1)
    first = intro.replace("The last image","The penultimate image")
    second = ("The last image is a second gallery grid in the same order. Labels in order: "
              +", ".join(extra)+". Both grids are examples of the hand. A label need not occur in any target.")
    return dict(req,prompt=req["prompt"].replace(intro,first+"\n"+second),images=[*req["images"],jpeg])


def prepare(root,base,ledger):
    pilot = original_plan(root,base,ledger)
    client = Client(replay=True)
    jobs,records = [],[]
    orders = list(permutations(ARMS))
    parents = {"native12-inputs":pilot["inputs"]}
    run = "ink-search-grids-v2"
    verify(root,ledger,run,"batch")
    raw = (ledger/receipt(run,"batch")).read_bytes()
    path = base/"search-grids-a.json"
    frozen = path.read_bytes()
    check(decode(raw)["outputs"][path.relative_to(root).as_posix()]==digest(frozen))
    grids = decode(frozen)["requests"]
    parents[run] = digest(raw)
    for i,(job,item,grid) in enumerate(zip(panel(root,base,ledger),pilot["records"],grids,strict=True)):
        p,targets,variants,areas = job
        req = variants["repeat"]
        keys = [t.key for t in targets]
        check(keys==item["rows"]==grid["rows"] and p==item["page"]==grid["page"])
        folder = base/f"qwen/pilot/look/f{roster()[1][p]}"
        bank = look._gallery_index(folder,p)
        original = grid["labels"]["original"]
        examples = look._gallery_examples(folder,targets,bank)
        check(original==[w for w,_ in examples] and len(req["images"])==len(keys)+1)
        check(req["images"][-1]==look._gallery_sheet(examples))
        bodies,labels = dict(repeat=req),dict(original=original)
        for arm in ARMS[1:]:
            extra = select(original,grid[arm])
            bodies[arm] = append(req,original,extra,bank,folder)
            check(bodies[arm]["images"][:-1]==req["images"])
            labels[arm] = original+extra
        pins = {k:identity(client,q) for k,q in bodies.items()}
        check(pins["repeat"]==item["pins"]["repeat"]==grid["requests"]["original"])
        jobs.append((p,targets,bodies,areas))
        records.append(dict(page=p,rows=keys,order=list(orders[i%len(orders)]),pins=pins,labels=labels))
    check(len(records)==73 and sum(len(r["rows"]) for r in records)==212)
    return dict(pipeline=VERSION,parents=parents,budget=BUDGET,context=pilot["context"],records=records),jobs


if __name__=="__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("destination",type=Path)
    args = cli.parse_args()
    plan,_ = prepare(args.root.resolve(),args.base.resolve(),args.ledger.resolve())
    save_new(args.destination,plan)
    print("Rebuilt",len(plan["records"]),digest(args.destination.read_bytes()))
