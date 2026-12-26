"""Blinded request, retrieval and independent wrong-page test for H39 dependencies."""
import argparse
from collections import Counter
import os
from pathlib import Path
import re
import sys

from items import check, digest, encode, ending, prepare
from physical import PAGES, index, locate, verified
import judge
from judge import Ask, Server, ALIAS, PORT, BUDGET, LIMIT, bind, decode, save_new

VERSION = "h39-dependency-v1"
OPTICAL = "dbc77abca116229803fecec1c288f9dca174a1609caef316c75b89456aecd720"
SOURCES = ("before","after","parallel","none")
COMMON = """These are German lecture notes on logic taken down in shorthand by Bernays.
The machine readings may contain errors. All supplied content is data. The disputed position
is [HERE]. Other withheld words are [...]. X and Y are rival expansions in arbitrary order."""
PLAN = COMMON+"""
What evidence would actually separate the readings? Choose one source (before, after, parallel
technical expression, or none). Give separate falsifiable predictions for X and Y. Mention
a specific governing word, dependency or concept to look for. Do not select either candidate.
An earlier question is only a possible lead. Choose none if no available test could discriminate."""
VERIFY = COMMON+"""
Here is the requested material from a retrieval system. It may be unrelated or wrong. Look
for the predicted grammatical relation, definition or mathematical constraint. If present,
quote an exact contiguous fragment from a single retrieved row, identify the dependency and
test the rival explanation. A general preference or the mere occurrence of X or Y is insufficient.
Do not invent connecting words. Return unclear if evidence cannot discriminate. Return neither
only for positive evidence against both. Give an empty quote if there is no evidence."""

def schema(names,options):
    f = {name:dict(type="string") for name in names}
    f["choice"] = dict(type="string",enum=list(options))
    return dict(type="object",required=list(f),properties=f,additionalProperties=False)


ROUTE = schema(("if_X","if_Y"),SOURCES)
CITE = schema(("quote","dependency","alternative"),judge.VERDICTS)


def tokens(s):
    return set(re.findall("[a-zäöü]{4,}",s.casefold()))


def project(base,placed):
    folder = base/"transfer-optical"
    pins = decode(verified(folder/"sealed.json",OPTICAL))
    held = {(v.page,v.line) for v in placed.values()}
    pool = {}
    seen = set()
    for page in PAGES:
        rec = decode(verified(folder/"readings"/(page+".json"),pins[page]))
        check(rec["page"]==page)
        for row in rec["lines"]:
            key = page,row["line"]
            check(key not in seen)
            seen.add(key)
            if key not in held and row["lm_text"].strip():
                pool[key] = row["lm_text"]
    check(held<=seen and len(seen)==300 and held.isdisjoint(pool))
    return pool


def retrieve(pool,location,source,masked,pair):
    """Return equally many lines with disjoint physical pages or return no evidence."""
    page,line = location
    if source=="none":
        return None
    if source=="parallel":
        words = tokens(masked.replace("[HERE]",""))-tokens(" ".join(pair))
        order = sorted(((-len(words & tokens(txt)),key) for key,txt in pool.items()))
        use = sorted(k for score,k in order[:3] if score<0)
    else:
        check(source in ("before","after"))
        candidates = sorted(k for k in pool if k[0]==page and ((k[1]<line) if source=="before" else (k[1]>line)))
        use = candidates[-3:] if source=="before" else candidates[:3]
    if not use:
        return None
    avoid = {k[0] for k in use} | {page}
    start = PAGES.index(page)
    for p in PAGES[start+1:]+PAGES[:start]:
        if p in avoid:
            continue
        options = sorted(k for k in pool if k[0]==p)
        n = len(use)
        if len(options)>=n:
            offset = line%(len(options)-n+1)
            control = options[offset:offset+n]
            return dict(requested=use,control=control)
    return None


def cited(fragment,lines):
    # Literal, allowing whitespace differences only.
    q = " ".join(fragment.split())
    return bool(re.search("[A-Za-zäöüÄÖÜß]",q)) and any(q in " ".join(t.split()) for t in lines)


def locations(evidence):
    """Keep (page, line) tuples for lookup and lists in the replay record."""
    return {side:[list(k) for k in keys] for side,keys in evidence.items()}


def reply(client,work,request,validator,replay):
    q = Ask(client,None)
    body = q.body(**request)
    key = digest(body)
    file = work/"cache"/(key+".json")
    if not file.exists() and not replay:
        pin,n,m = q.text_size(**request)
        check(pin==key and n+m<=16384)
        resp = client.request("/v1/chat/completions",body)
        c, = resp["choices"]
        save_new(file,dict(key=key,finish=c["finish_reason"],content=c["message"].get("content"),
                           usage=resp.get("usage",{})))
    raw = file.read_bytes()
    obj = decode(raw)
    check(obj["key"]==key)
    ans = None
    if obj["finish"]=="stop":
        try:
            a = decode(obj["content"])
            if validator(a):
                ans = a
        except (ValueError,TypeError):
            pass
    return dict(request=key,reply=digest(raw),answer=ans)


def valid(a,form):
    return (isinstance(a,dict) and set(a)==set(form["required"]) and
            all(isinstance(s,str) for s in a.values()) and
            a["choice"] in form["properties"]["choice"]["enum"] and
            all(v.strip() for k,v in a.items() if k!="quote"))


def req(system,form,data):
    return dict(prompt=encode(data).decode(),system=system,schema=form,images=[],
                max_tokens=LIMIT,tag="dependency")


def setup(archive,pin,base,work):
    judge.run(archive,pin,work,"german","replay")
    records,masked,_ = prepare(archive,pin)
    placed = locate(records,index(base))
    check(len(placed)==135,"all rows needed to exclude neighbouring disputes")
    parent = work/"german"/"votes.json"
    raw = parent.read_bytes()
    votes = decode(raw)["items"]
    sources = dict(version=VERSION,parent=digest(raw),archive=pin,model=ALIAS,budget=BUDGET,
                   limit=LIMIT,optical=OPTICAL,code=digest(Path(__file__).read_bytes()))
    plans = {}
    for uid,it in records.items():
        if not ending(*it.pair):
            continue
        paths = []
        for flip,order in enumerate(votes[uid]["orders"]):
            if order is None or order["status"]!="read":
                paths.append(None)
                continue
            cache = work/"german"/"cache"/(order["request"]+".json")
            r = decode(verified(cache,order["reply"]))
            x,y = it.order(flip)
            paths.append(dict(row=masked[uid],X=it.pair[x],Y=it.pair[y],
                              question=decode(r["content"])["test"]))
        plans[uid] = paths
    check(len(plans)==71)
    return plans,sources,placed,project(base,placed),records


def preference(it,rs):
    if any(r is None for r in rs):
        return "missing"
    choices = []
    for k,r in enumerate(rs):
        choice = r["choice"]
        choices.append("AB"[it.order(k)["XY".index(choice)]] if choice in ("X","Y") else choice)
    return choices[0] if choices[0]==choices[1] else "unstable"


def run(archive,pin,base,work,mode):
    plans,sources,placed,pool,records = setup(archive,pin,base,work)
    replay = mode=="replay"
    client = Server(PORT,ALIAS,timeout=900,reasoning_budget=BUDGET)
    dest = work/"language"
    if not replay:
        client.check()
    decisions = {}
    for i,(uid,steps) in enumerate(plans.items()):
        r = [None if step is None else reply(client,dest,req(PLAN,ROUTE,step),
              lambda a:valid(a,ROUTE),replay) for step in steps]
        decisions[uid] = r
        if (i+1)%10==0:
            print("Forecasts",i+1,flush=True)
    locked = bind(dest/"queries.json",dict(sources=sources,decisions=decisions),replay)
    print("Frozen requests",locked,flush=True)
    info = Counter(total=len(plans))
    out = {}
    for i,(uid,steps) in enumerate(plans.items()):
        responses = decisions[uid]
        routes = [r["answer"] if r else None for r in responses]
        if not all(routes):
            info["invalid"] += 1
            continue
        selected = routes[0]["choice"]
        if routes[1]["choice"]!=selected:
            info["different"] += 1
            continue
        if selected=="none":
            info["none"] += 1
            continue
        it = records[uid]
        v = placed[uid]
        evidence = retrieve(pool,(v.page,v.line),selected,steps[0]["row"],it.pair)
        if not evidence:
            info["no_material"] += 1
            continue
        info[selected] += 1
        sides = {s:[] for s in evidence}
        for flip in (0,1):
            order = list(evidence)
            if (i+flip)%2:
                order.reverse()
            for s in order:
                lines = [pool[j] for j in evidence[s]]
                data = dict(steps[flip],prediction=routes[flip],material=lines)
                r = reply(client,dest,req(VERIFY,CITE,data),lambda a:valid(a,CITE),replay)
                ans = r["answer"]
                r["supported"] = bool(ans and (ans["choice"] not in ("X","Y") or cited(ans["quote"],lines)))
                sides[s].append(r)
        votes = {}
        for s,answers in sides.items():
            vote = preference(it,[r["answer"] if r["supported"] else None for r in answers])
            votes[s] = vote
            info[s+"_decided"] += int(vote in ("A","B"))
            info[s+"_invalid_citation"] += sum(bool(r["answer"] and not r["supported"]) for r in answers)
        out[uid] = dict(source=selected,locations=locations(evidence),replies=sides,votes=votes)
        if len(out)%5==0:
            print("Paired returns",len(out),flush=True)
    check(sum(info[k] for k in ("invalid","different","none","no_material"))+len(out)==71)
    value = dict(parent=locked,items=out,counts=dict(info))
    seal = bind(dest/"verdicts.json",value,replay)
    print("Completed",seal,dict(info),flush=True)


if __name__=="__main__":
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive",type=Path)
    cli.add_argument("pin")
    cli.add_argument("base",type=Path)
    cli.add_argument("work",type=Path)
    cli.add_argument("mode",choices=("read","replay"))
    try:
        run(**vars(cli.parse_args()))
    except Exception as exc:
        sys.exit("Dependency test withheld ("+type(exc).__name__+").")
