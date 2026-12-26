"""Run the registered two-step proof check on Qwen4, with independent cache-only replay."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os

from proof_pass import (FIRST, check, decode, digest, roster, seal_answers, packet,
                        target, validate, forecast, return_packet, tree, context, sources)
from local_pass import Client, Ask, BUDGET, one, bind, identity, look, text

MODE = "q4-forecast-ink-v1"
STRING = {"type":"string"}


def choice(items):
    return dict(type="string",enum=list(items))


def schema(p,keys,read):
    if read:
        item = look._object(dict(decision=choice(("keep","change","open")),
                                 final=STRING,seen=STRING,conjecture=STRING))
        rows = look._object({key:item for key in keys})
    else:
        item = look._object(dict(row=choice(keys),prediction=STRING,
                                 kind=choice(("math","language")),constraint=STRING,
                                 expect=STRING,against=STRING))
        rows = dict(type="array",items=item,minItems=1,maxItems=min(3,len(keys)))
    return look._object(dict(page=dict(type="integer",enum=[p]),rows=rows))


def folder(base,stage,p):
    return base/stage if stage=="forecast" else base/stage/f"f{roster()[1][p]}"


def readfile(path):
    return decode(path.read_bytes())


def request(base,stage,p):
    d = folder(base,stage,p).resolve()
    data = packet(d,p)
    now = target(data,p)
    system = (d/"INSTRUCTIONS.md").read_text()
    prompt = json.dumps(data,ensure_ascii=False,separators=(",",":"))
    images = []
    read = stage=="proof"
    if read:
        checks = data["forecast"]
        if not checks:
            return data,None
        keys = sorted(checks)
        system += "\nHere are conventions for this hand.\n"+(d/"SCRIPT.md").read_text()
        label = f"p{p:03d}"
        images.append(look._jpeg(look._thumbnail(d/f"original/{label}.png",(960,1216))))
        rows = []
        for key in keys:
            images.append((d/f"rows/{label}/r{key}.jpg").read_bytes())
            fields = dict(now=[now[key]],guess=[checks[key]["prediction"]])
            rows.append(look.Row(key,"",fields))
        prompt += "\nFirst image is a page overview. The next images are full-resolution strips "
        prompt += "in this order: "+", ".join(keys)+"."
        examples = look._gallery_examples(d,rows,look._gallery_index(d,p))
        if examples:
            images.append(look._gallery_sheet(examples))
            prompt += " Last is a comparison grid in reading order: "+", ".join(w for w,_ in examples)+"."
    else:
        keys = sorted(now)
        system = system[:system.index("For each target return")] + (
            "Return JSON with page (integer) and rows (array of one to three distinct tests). "
            "Each has string fields row (two-digit TARGET row ID), prediction (full proposed row), "
            "kind (math or language), constraint, expect and against.")
    system += "\nUse only the supplied material. Return the specified JSON only."
    return data,dict(system=system,prompt=prompt,images=images,schema=schema(p,keys,read),
                     max_tokens=2048,tag=f"{stage}-p{p:03d}")


def accept(stage,p,data,req,reply):
    now = target(data,p)
    check(type(reply) is dict and reply.keys()=={"page","rows"})
    if stage=="forecast":
        items = reply["rows"]
        check(type(items) is list and all(type(r) is dict and type(r.get("row")) is str
                                          for r in items))
        rows = {r["row"]:{k:v for k,v in r.items() if k!="row"} for r in items}
        check(len(rows)==len(items))
        reply = dict(reply,rows=rows)
    else:
        check(type(reply["rows"]) is dict and reply["rows"].keys()==data["forecast"].keys())
        # Retention is authoritative. Never introduce a different reading by recopying a kept line.
        for key,row in reply["rows"].items():
            check(type(row) is dict and type(row.get("final")) is str)
            if row.get("decision") in ("keep","open"):
                row["final"] = now[key]
            else:
                row["final"] = text.restore_spacing(now[key],look._canonical(row["final"]))
    return validate(reply,p,now,data.get("forecast"))


def prepare(data,base,stage,create):
    prior = base/"pilot/look-log/sealed.json"
    initial = base/"pilot/text-log/sealed.json"
    priors = [readfile(f)["pages"] for f in (initial,prior)]
    for p in FIRST:
        for i,path in enumerate(sources(base,p,"qwen")):
            check(digest(path.read_bytes())==priors[i][str(p)]["answer"])
    path = base/"forecast"
    meta = base/"forecast-inputs.json"
    if create and stage=="forecast" and not meta.exists():
        bind(meta,forecast(data,base,"qwen",path,FIRST),False)
    inputs = readfile(meta)
    check(tree(path)==inputs)
    sources_map = readfile(path/"sources.json")["pages"]
    for p in FIRST:
        check((packet(path,p),sources_map[str(p)])==context(data,base,"qwen",p))
    if stage=="forecast":
        return
    seal = seal_answers(path,FIRST,inputs,allow_missing=True)
    check(readfile(base/"forecast-log/sealed.json")["answers"]==seal["answers"])
    for k,g in roster()[0].items():
        selected = sorted(set(g)&set(FIRST))
        out = base/"proof"/f"f{k}"
        mark = base/f"proof-inputs-{k}.json"
        if create and not mark.exists():
            pins = return_packet(data,base.parent/"gallery",path,seal,out,selected)
            bind(mark,pins,False)
        check(readfile(mark)==tree(out))


def run(data,base,stage,mode):
    check(stage in {"forecast","proof"})
    prepare(data,base,stage,mode=="prepare")
    if mode=="prepare":
        print("Prepared",stage,len(FIRST),flush=True)
        return
    client = Client(replay=mode!="read",timeout=1800)
    work = base/(stage+"-log")
    tasks = {p:request(base,stage,p) for p in FIRST}
    plan = {str(p):identity(client,req) if req else [] for p,(_,req) in tasks.items()}
    active = sum(bool(v) for v in plan.values())
    if mode=="plan":
        print("Planned",stage,active,flush=True)
        return
    if not client.replay:
        client.check()
        check(not (work/"sealed.json").exists())
    pin = bind(work/"plan.json",dict(mode=MODE,stage=stage,budget=BUDGET,requests=plan),client.replay)
    if not client.replay:
        ask = Ask(client,None)
        ctx = client.request("/props")["default_generation_settings"]["n_ctx"]
        sizes = {}
        for p,(_,req) in tasks.items():
            if not req:
                continue
            count = ask.image_size if req["images"] else ask.text_size
            key,n,limit = count(**dict(req,max_tokens=4096))
            check(key==plan[str(p)][1] and n+limit<=ctx)
            sizes[str(p)] = dict(prompt=n,limit=limit,context=ctx,images=len(req["images"]))
        bind(work/"sizes.json",sizes,False)


    def process(p):
        current,req = tasks[p]
        dest = folder(base,stage,p)/f"answers/p{p:03d}.json"
        if req:
            rows,decision = one(client,work,stage,p,current,req,plan[str(p)],dest.exists(),accept)
        else:
            rows,decision = {},dict(status="no forecast")
        answer = bind(dest,dict(page=p,rows=rows),client.replay)
        return answer,decision

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(process,FIRST))
    answers = {str(p):a for p,(a,_) in zip(FIRST,results,strict=True)}
    counts = Counter(d["status"] for _,d in results)
    check(sum(counts.values())==len(FIRST))
    seal = dict(plan=pin,answers=answers,counts=counts,mode=MODE,
                sizes=digest((work/"sizes.json").read_bytes()))
    token = bind(work/"sealed.json",seal,client.replay)
    print("Completed",stage,mode,active,dict(counts),token,flush=True)


if __name__=="__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("data",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("stage",choices=["forecast","proof"])
    cli.add_argument("mode",choices=["prepare","plan","read","replay"])
    run(**vars(cli.parse_args()))
