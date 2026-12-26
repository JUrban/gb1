"""Matched single-client returns to the ink with the reader's own disputed words."""
from argparse import ArgumentParser
from collections import Counter
import os
from pathlib import Path

from passage import ARMS, VERSION, FIRST, lp, check, decode, digest, factory, drafts
from reader_ledger import receipt, verify
from roster import roster
from material import tree

LOOKUP = "q4-disputed-examples-v1"
SIDES = ("repeat","target")
look = lp.look


def terms(s):
    return look.WORD.findall(s.lower().replace("ß","ss"))


def options(row,draft,gallery):
    """Exact candidates before stem neighbours. Test rivals precede tentative text."""
    now = set(terms(row.now))
    rivals = [w for t in draft.get("tests",[]) if t["row"]==row.key for w in terms(t["rival"])]
    provisional = terms(draft.get("readings",{}).get(row.key,""))
    ranked = [w for source in (rivals,provisional) for w in sorted(source,key=len,reverse=True)
              if w not in now]
    for w in dict.fromkeys(ranked):
        if w in gallery:
            yield w
    for w in dict.fromkeys(ranked):
        if len(w)>=4 and w not in gallery:
            stem = look._stems(w)
            possible = [s for s in gallery if s not in now and stem & look._stems(s)]
            if possible:
                yield min(possible,key=lambda s:(abs(len(s)-len(w)),s))


def select(rows,draft,gallery,original):
    """Replace at most one slot per target. Never evict another desired example."""
    if not original or not draft:
        return list(original)
    labels = [word for word,_ in original]
    check(len(labels)==len(set(labels)))
    current = {w for row in rows for w in terms(row.now)}
    candidates = [list(dict.fromkeys(options(row,draft,gallery))) for row in rows]
    protected = {w for items in candidates for w in items}
    free = sorted((i for i,w in enumerate(labels) if w not in protected),
                  key=lambda i:(labels[i] in current,-i))
    result = list(original)
    used = set(labels)
    for items in candidates:
        if not free:
            break
        for word in items:
            if word not in used:
                result[free.pop(0)] = word,gallery[word][0]
                used.add(word)
                break
    return result


def revise(req,original,selected):
    if selected==original:
        return req
    check(0<len(original)==len(selected)<=look.GALLERY_LIMIT)
    labels = lambda examples:"Labels in order: "+", ".join(w for w,_ in examples)+"."
    before,after = map(labels,(original,selected))
    check(before!=after and req["prompt"].count(before)==1)
    check(req["images"][-1]==look._gallery_sheet(original))
    return dict(req,prompt=req["prompt"].replace(before,after,1),
                images=req["images"][:-1]+[look._gallery_sheet(selected)])


def pair_order(n):
    return SIDES if n%2==0 else SIDES[::-1]


def prepare(root,base,ledger,arm):
    check(arm in ARMS)
    source = base/arm
    pins = {}
    for step in ("draft","text","look"):
        run = f"q4-passage-{arm}-{step}"
        verify(root,ledger,run,"batch")
        path = ledger/receipt(run,"batch")
        pins[step] = digest(path.read_bytes())
        outputs = decode(path.read_bytes())["outputs"]
        log = source/"pilot"/(step+"-log")
        seal = log/"sealed.json"
        check(outputs[seal.relative_to(root).as_posix()]==digest(seal.read_bytes()))
        check(decode(seal.read_bytes())["mode"]==VERSION+arm)
    records = drafts(root/"data",source,arm)
    factory_fn = factory(root/"data",arm,records)
    parent = decode((log/"plan.json").read_bytes())
    client = lp.Client(replay=True)
    check(parent["pipeline"]==VERSION+arm and parent["passage"]=="look")
    jobs = []
    manifest = []
    for p in FIRST:
        k = roster()[1][p]
        folder = source/f"pilot/look/f{k}"
        info = decode((source/f"pilot/material-{k}.json").read_bytes())
        check(info["inputs"]==tree(folder))
        bank = look._gallery_index(folder,p)
        path = folder/f"answers/p{p:03d}.json"
        check(outputs[path.relative_to(root).as_posix()]==digest(path.read_bytes()))
        previous = decode(path.read_bytes())["rows"]
        generator = factory_fn(folder,"look",p)
        for (targets,req),original_pins in zip(generator,parent["requests"][str(p)],strict=True):
            check(lp.identity(client,req)==original_pins)
            old = look._gallery_examples(folder,targets,bank)
            chosen = select(targets,records[p],bank,old)
            chosen = [(w,look._prepared_file(folder,path)) for w,path in chosen]
            check(all(path is not None for w,path in chosen))
            revised = revise(req,old,chosen)
            keys = [r.key for r in targets]
            carried = {key:previous[key] for key in keys if key in previous}
            bodies = dict(repeat=req,target=revised)
            hashes = {s:lp.identity(client,q) for s,q in bodies.items()}
            check((chosen==old)==(hashes["repeat"]==hashes["target"]))
            unit = dict(page=p,keys=keys,pins=hashes,changed=chosen!=old,
                        labels=dict(repeat=[w for w,_ in old],target=[w for w,_ in chosen]))
            manifest.append(unit)
            jobs.append((unit,targets,bodies,carried))
    return dict(pipeline=LOOKUP,arm=arm,parents=pins,requests=manifest,budget=lp.BUDGET),jobs


def size(jobs,server):
    ask = lp.Ask(server,None)
    ctx = server.request("/props")["default_generation_settings"]["n_ctx"]
    peak = 0
    count = 0
    for item,_,bodies,_ in jobs:
        if item["changed"]:
            for side,req in bodies.items():
                key,n,limit = ask.image_size(**dict(req,max_tokens=4096))
                check(key==item["pins"][side][1] and n+limit<=ctx)
                peak = max(peak,n+limit)
                count += 1
    return dict(calls=count,peak=peak,context=ctx)


def execute(dest,plan,jobs,server):
    """Rerun changed requests on both sides. Unchanged rows share the original answer."""
    seal = dest/"sealed.json"
    if not server.replay:
        check(not seal.exists())
        server.check()
    pin = lp.bind(dest/"plan.json",plan,server.replay)
    if not server.replay:
        lp.bind(dest/"sizes.json",size(jobs,server),False)
    summary = {s:Counter() for s in SIDES}
    answers = {s:{p:{} for p in FIRST} for s in SIDES}
    changed = 0
    seen = set()
    for item,targets,bodies,carried in jobs:
        p = item["page"]
        for key in item["keys"]:
            check((p,key) not in seen)
            seen.add((p,key))
        for side in pair_order(changed):
            if item["changed"]:
                output,decision = lp.one(server,dest/side,"look",p,targets,bodies[side],
                                         item["pins"][side],server.replay)
                summary[side][decision["status"]] += 1
            else:
                summary[side]["shared"] += 1
                output = carried
            check(output.keys()<=set(item["keys"]))
            answers[side][p].update(output)
        changed += item["changed"]
    sizes = (dest/"sizes.json").read_bytes()
    check(decode(sizes)["calls"]==2*changed)
    outputs = {}
    for side in SIDES:
        outputs[side] = {}
        for p,rows in answers[side].items():
            file = dest/side/f"answers/p{p:03d}.json"
            outputs[side][str(p)] = lp.bind(file,dict(page=p,rows=rows),server.replay)
    meta = dict(plan=pin,sizes=digest(sizes),outputs=outputs,changed=changed,counts=summary)
    return lp.bind(seal,meta,server.replay),changed,summary


def run(root,base,ledger,arm,mode):
    plan,jobs = prepare(root,base,ledger,arm)
    if mode=="plan":
        print("Planned",arm,len(jobs),sum(int(m["changed"]) for m in plan["requests"]))
        return
    server = lp.Client(replay=mode=="replay",timeout=1800)
    pin,changed,counts = execute(base/"lookup"/arm,plan,jobs,server)
    print("Completed",arm,mode,changed,counts,pin,flush=True)


if __name__=="__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("arm",choices=ARMS)
    cli.add_argument("mode",choices=("plan","read","replay"))
    args = cli.parse_args()
    run(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.arm,args.mode)
