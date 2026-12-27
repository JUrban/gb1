"""Replayable local-only Qwen reader for the two sheets, with a within-answer control."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import os
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/"scripts"),str(ROOT/"src")]
import g01_trial as trial
from qwen_local import ALIAS, PORT, Server, VerifyCache, decode, encoded, save_new

BUDGET, ANSWER = 4096, 2048
TWO = {(90,17),(90,18)}
SYSTEM = "Answer the supplied lecture exercise in English. Quote German as given. Use only the supplied material. You have no tools. Return your answer here."


def check(ok):
    if not ok:
        raise ValueError("Check failed on private study material")


def pin(raw):
    return sha256(raw).hexdigest()


def sheets(rows):
    first = trial.render(rows,False)
    full = trial.render(rows,True)
    check(TWO <= rows.keys())
    reduced = trial.render({k:v for k,v in rows.items() if k not in TWO},True)
    check(all(f"p90 r{i} |" in full and f"p90 r{i} |" not in reduced for _,i in TWO))
    check("p90 r" not in first)
    return dict(first=first,full=full,reduced=reduced)


def request(s,arm,prior=None):
    messages = [dict(role="system",content=SYSTEM),dict(role="user",content=s["first"])]
    if arm!="first":
        check(arm in ("full","reduced") and isinstance(prior,str))
        messages += [dict(role="assistant",content=prior),dict(role="user",content=s[arm])]
    else:
        check(prior is None)
    return encoded(dict(model=ALIAS,temperature=0.0,seed=4441,stream=False,cache_prompt=True,
                max_tokens=BUDGET+ANSWER,reasoning_effort="low",reasoning_budget_tokens=BUDGET,
                chat_template_kwargs=dict(enable_thinking=True),messages=messages))


def size(server,body):
    rendered = server.request("/apply-template",body)["prompt"]
    check(isinstance(rendered,str) and rendered)
    n = len(server.request("/tokenize",encoded(dict(content=rendered,add_special=True,
                                                   parse_special=True)))["tokens"])
    check(0<n<=16384-BUDGET-ANSWER)
    return n


def lock(path,value,write):
    if write and not path.exists():
        save_new(path,value)
    raw = path.read_bytes()
    check(decode(raw)==value)
    return pin(raw)


def phase(server,dest,tag,requests,write,parents):
    order = list(requests)
    random.Random("80-"+tag).shuffle(order)
    pins = {k:pin(requests[k]) for k in order}
    check(len(set(pins.values()))==len(order))
    plan = lock(dest/(tag+"-plan.json"),dict(model=ALIAS,budget=BUDGET,answer=ANSWER,
                order=order,pins=pins,parents=parents),write)
    print(tag,"plan",len(order),plan,flush=True)
    file = dest/(tag+"-sizes.json")
    if write:
        sizes = {k:size(server,requests[k]) for k in order}
    else:
        sizes = decode(file.read_bytes())["sizes"]
    check(sizes.keys()==pins.keys() and all(0<n<=16384-BUDGET-ANSWER for n in sizes.values()))
    sizing = lock(file,dict(plan=plan,sizes=sizes),write)

    def one(k):
        key = pins[k]
        path = dest/"calls"/(key+".json")
        if write and not path.exists():
            result = server.request("/v1/chat/completions",requests[k])
            response, = result["choices"]
            save_new(path,dict(model=ALIAS,request=key,finish=response["finish_reason"],
                                answer=response["message"].get("content") or "",usage=result["usage"]))
        raw = path.read_bytes()
        reply = decode(raw)
        check(reply["request"]==key and reply["model"]==ALIAS and isinstance(reply["answer"],str))
        return k,reply,pin(raw)
    replies,hashes = {},{}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for k,r,h in pool.map(one,order):
            replies[k],hashes[k] = r,h
            print(tag,"saved",len(replies),flush=True)
    seal = lock(dest/(tag+"-seal.json"),dict(plan=plan,sizing=sizing,replies=hashes),write)
    summary = Counter(r["finish"] if r["answer"].strip() else "empty" for r in replies.values())
    print(tag,"sealed",seal,dict(summary),flush=True)
    return replies,seal


def run(dest,write):
    check(not dest.is_relative_to(ROOT))
    if write:
        dest.mkdir(mode=0o700,parents=True,exist_ok=True)
    server = (Server if write else VerifyCache)(PORT,ALIAS,timeout=1800,reasoning_budget=BUDGET)
    server.check()
    variants,report = trial.make()
    check([report[k] for k in ("paired","usable","shown")]==[16,12,27])
    data = {a:sheets(rows) for a,rows in variants.items()}
    check(len(data)==5 and len({data[a]["full"] for a in ("image","reversed","missing")})==1)
    first,seal = phase(server,dest,"first",{a:request(s,"first") for a,s in data.items()},write,{})
    second = {a+"-"+branch:request(s,branch,first[a]["answer"]) for a,s in data.items()
              for branch in ("full","reduced")}
    return phase(server,dest,"second",second,write,dict(first=seal))


if __name__=="__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest",type=Path)
    cli.add_argument("mode",choices=("read","replay"))
    args = cli.parse_args()
    run(args.dest.resolve(),args.mode=="read")
