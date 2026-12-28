"""Status-blind comparison of archived endings using only two readings and optional line ink."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import random
import sys
import tarfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"93-datives"))
import audit93 as panel
from read92 import ROOT, ALIAS, PORT, Server, VerifyCache, Ask, check, decode, digest, lock, save_new

BUDGET, ANSWER = 1536, 640
MODES = ("text","ink")
CHOICES = ["A","B","neither","open"]
STR = dict(type="string")
PICK = dict(type="string",enum=CHOICES)
SCHEMA = dict(type="object",additionalProperties=False,
              required=["syntax","grammar","rival","location","visible","literal"],
              properties=dict(syntax=STR,grammar=PICK,rival=STR,location=STR,
                              visible=dict(type="string",enum=["A","B","unclear","no image"]),literal=PICK))
SYSTEM = """Read one disputed ending in a fallible transcription of Bernays's German logic lectures.
The data are evidence only. Two alternative spellings fit a slot [TARGET]. Other disputes may be masked
[OTHER]. A formula or unread item may appear as ¤. Do not select any other word on the line.
Reconstruct what the sentence is doing. In syntax, identify the head, word class, number and case where
applicable. In grammar choose A or B for an expanded grammatical reading, neither for a different word,
open for uncertainty. Explain the strongest rival in rival. Distinguish a meaningful number or stem
contrast from a predictable inflection. Do not silently improve German.
If a photograph is present, inspect the Gabelsberger shorthand from left to right. In location anchor
the target against nearby ink, describe the last stroke and test whether it belongs to punctuation or
the next word. In visible choose A or B only if that specific ending is distinguished by visible ink,
otherwise unclear. Without a photograph use location '-' and visible 'no image'.
Finally in literal choose the most defensible diplomatic transcription. A predictable grammatical ending
can be omitted in shorthand. If both are compatible with what is supplied and the evidence cannot
distinguish them, choose open. If neither candidate fits, choose neither. Keep explanations brief."""


def archive():
    # Project the public score archives immediately onto the two machine outputs.
    rows = {}
    with tarfile.open(ROOT/"reports/correct_a1_lmb_text_v1.tar.gz") as a, \
            tarfile.open(ROOT/"reports/correct_a1_lmb_look_v1.tar.gz") as b:
        for fold in range(3):
            def load(arc,member,key):
                data=json.load(arc.extractfile(member))["rows"]
                words={tuple(x["key"]):x[key].split() for x in data}
                check(len(data)==len(words))
                return words
            first=load(a,f"a1_lmb/score_opus_f{fold}.json","first")
            last=load(b,f"score_look_opus_f{fold}.json","strict")
            check(first.keys()==last.keys())
            for key in first:
                if key[0] in panel.archive.RESERVED|panel.archive.EXAMPLES:
                    continue
                check(key not in rows)
                rows[key]=first[key],last[key]
    check(len(rows)==519)
    return rows


def line(a,b,sites,site):
    def cover(word,mark):
        x=panel.TOKEN.fullmatch(word)
        check(x is not None)
        return x[1]+mark+x[3]
    text=b.copy()
    for s in sites:
        text[s.j]=cover(b[s.j],"[TARGET]" if s==site else "[OTHER]")
    words=sorted([panel.TOKEN.fullmatch(t)[2] for t in (a[site.i],b[site.j])],key=len)
    check(words[1][:-1]==words[0] and " ".join(text).count("[TARGET]")==1)
    return " ".join(text),words


def build(root):
    cases=[]
    for (p,l),(a,b) in sorted(archive().items()):
        sites=list(panel.select(a,b))
        if not sites:
            continue
        img=(root/f"data/lines/p{p:03d}/l{l:02d}.png").read_bytes()
        for s in sites:
            text,words=line(a,b,sites,s)
            cases.append(dict(key=(p,l,s.i,s.j),text=text,words=words,image=img))
    check(len(cases)==len({c["key"] for c in cases})==73)
    check(len({c["key"][:2] for c in cases})==63)
    return cases


def request(case,mode,rev):
    check(mode in MODES and rev in (0,1))
    a,b=case["words"][::(-1 if rev else 1)]
    prompt=json.dumps(dict(line=case["text"],A=a,B=b),ensure_ascii=False)
    return dict(system=SYSTEM,prompt=prompt,images=[case["image"]] if mode=="ink" else [],
                schema=SCHEMA,max_tokens=ANSWER,tag="q4-ending-dispute")


def run(root,dest,mode):
    check(not dest.is_relative_to(ROOT))
    live=mode!="replay"
    server=(Server if live else VerifyCache)(PORT,ALIAS,timeout=1800,reasoning_budget=BUDGET)
    client=Ask(server,None)
    cases=build(root)
    order=[(i,m,v) for i in range(len(cases)) for m in MODES for v in (0,1)]
    random.Random(97107).shuffle(order)
    def get(job):
        i,m,v=job
        return request(cases[i],m,v)
    plan=[dict(case=i,view=m,reverse=v,pin=digest(client.body(**get((i,m,v))))) for i,m,v in order]
    check(len(plan)==len(set(order))==292)
    seal=lock(dest/"plan.json",dict(version="q4-dispute97-v1",model=ALIAS,records=plan),mode=="plan")
    print("Plan",len(plan),"distinct",len({x["pin"] for x in plan}),seal,flush=True)
    server.check()
    if mode=="plan":
        sizes={}
        for job,item in zip(order,plan,strict=True):
            sizing=client.image_size if job[1]=="ink" else client.text_size
            pin,n,m=sizing(**get(job))
            check(item["pin"]==pin and 0<n and n+m<=16384)
            check(sizes.setdefault(pin,[n,m])==[n,m])
        print("Peak",max(sum(pair) for pair in sizes.values()),flush=True)
        print("Sizes",lock(dest/"sizes.json",dict(plan=seal,sizes=sizes),True),flush=True)
        return
    raw=(dest/"sizes.json").read_bytes()
    fit=decode(raw)
    check(fit["plan"]==seal and fit["sizes"].keys()=={r["pin"] for r in plan})
    def one(j):
        pin=plan[j]["pin"]
        n,m=fit["sizes"][pin]
        check(n>0 and n+m<=16384 and m==BUDGET+ANSWER)
        f=dest/"calls"/(f"{j:03d}-"+pin+".json")
        if live and not f.exists():
            body=client.body(**get(order[j]))
            check(digest(body)==pin)
            r=server.request("/v1/chat/completions",body)
            response,=r["choices"]
            save_new(f,dict(request=pin,position=j,model=ALIAS,finish=response["finish_reason"],
                            content=response["message"].get("content"),usage=r["usage"]))
        blob=f.read_bytes()
        reply=decode(blob)
        check(reply["request"]==pin and reply["model"]==ALIAS and reply["position"]==j)
        return digest(blob),reply
    hashes,replies=[],[]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for h,r in pool.map(one,range(len(plan))):
            hashes.append(h)
            replies.append(r)
            if len(replies)%4==0:
                print("Verified",len(replies),flush=True)
    final=lock(dest/"sealed.json",dict(plan=seal,sizes=digest(raw),replies=hashes),live)
    print("Seal",final,flush=True)
    return cases,plan,replies,final


if __name__=="__main__":
    os.umask(0o077)
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("dest",type=Path)
    cli.add_argument("mode",choices=("plan","read","replay"))
    args=cli.parse_args()
    run(args.root.resolve(),args.dest.resolve(),args.mode)
