"""Evaluate the frozen readers at H39 locations. No new reader or key."""
import argparse
from collections import Counter
import re
from pathlib import Path
import sys

from items import check, digest, prepare
from physical import PAGES, index, locate, verified

HERE = Path(__file__).resolve().parent
D = HERE.parent/"44-local-qwen"
sys.path.insert(0,str(D))
import notebook_gate as gate
import notebook_checkpoint as ck
import paired_content as C
from paired_adapter import ROLE_MAP, decode, page_counts
from paired_regions import Region, link
from visible_words import retain
from qwen_local import save_new

LAYERS = ("astra","optical","strict")
TARGET = "[HERE]"
OTHER = "[...]"
WORD = re.compile(r"\[HERE\]|\[\.\.\.\]|"+C.WORD.pattern)


def tokenize(masked):
    body = re.sub(r"\$[^$]*\$"," ",masked)
    if "$" in body:
        return []
    return [w if w in (TARGET,OTHER) else w.casefold() for w in WORD.findall(body)]


def locate_word(text,sequence):
    """Minimum cost, union of target locations and intersection of exact known anchors."""
    # State: cost, all possible wildcard positions, unavoidable anchors.
    prev = [(j,frozenset(),frozenset()) for j in range(len(sequence)+1)]
    for i,w in enumerate(text):
        row = []
        for j in range(len(sequence)+1):
            d,pos,anchors = prev[j]
            options = [(d+1,pos|{-1} if w==TARGET else pos,anchors)]
            if j:
                d,pos,anchors = row[-1]
                options.append((d+1,pos,anchors))
                d,pos,anchors = prev[j-1]
                known = w not in (TARGET,OTHER)
                same = known and w==sequence[j-1]
                options.append((d+int(known and not same),pos|{j-1} if w==TARGET else pos,
                                anchors|{(i,j-1)} if same else anchors))
            best = min(v[0] for v in options)
            opt = [v for v in options if v[0]==best]
            row.append((best,frozenset.union(*(v[1] for v in opt)),
                        frozenset.intersection(*(v[2] for v in opt))))
        prev = row
    return prev[-1]


def position(masked,seq):
    text = tokenize(masked) if masked else []
    if text.count(TARGET)!=1:
        return "mask",False
    if seq is None:
        return "not_single",False
    if not seq:
        return "empty",False
    cost,pos,fixed = locate_word(text,seq)
    if len(pos)!=1:
        return "ambiguous",False
    j, = pos
    if j<0:
        return "gap",False
    if not fixed:
        return "no_anchor",False
    i = text.index(TARGET)
    left = (i==0 and j==0) or any(t<i for t,_ in fixed)
    right = (i==len(text)-1 and j==len(seq)-1) or any(t>i for t,_ in fixed)
    return j,left and right


def decide(j,pair,seq):
    if type(j) is not int:
        return j
    a,b = (tuple(w.casefold() for w in C.WORD.findall(s)) for s in pair)
    if len(a)!=1 or len(b)!=1:
        return "compound"
    if a==b:
        return "same"
    return "A" if seq[j]==a[0] else "B" if seq[j]==b[0] else "other"


def sources(root,base,ledger):
    order = gate.order()
    hashes,records = gate.complete(ledger,order)
    check(len(hashes)==1041 and ck.summary(ck.complete(order),hashes)==
          decode((D/"complete-notebooks.json").read_bytes()))
    def manifest(name,run):
        raw = verified(gate.checked(root,name),records[run]["outputs"][name.as_posix()])
        return decode(raw)
    packet = manifest(base/"astra-reader/inputs.json","packet-prep/batch")
    name = base/"transfer-input/pages.json"
    settings = records[gate.nr.stages(1927)["optical"]+"/settings"]
    strips = decode(verified(gate.checked(root,name),settings["inputs"][name.as_posix()]))
    _,optical = gate.sealed(root/base/"transfer-optical",order)
    _,qwen = gate.sealed(root/base/"transfer-qwen",order)
    result = {}
    for key in PAGES:
        paths = gate.inputs(base,key)
        bind = gate.assignment(key,paths,records,packet[key],strips[key],optical[key],qwen[key])
        data = {field:verified(gate.checked(root,file),getattr(bind,field)) for field,file in paths.items()}
        page_counts(key,bind,**data)
        doc = decode(data["diplomatic"])["lines"]
        regs = [Region(r["id"],tuple(r["rows"]),tuple(r["bbox"])) for r in doc]
        content = {r["id"]:C.Diplomatic(r["text"],ROLE_MAP[r["role"]],r["confidence"]) for r in doc}
        lines = {}
        for op,q in zip(decode(data["optical"])["lines"],decode(data["strict"])["lines"],strict=True):
            lines[op["line"]] = dict(astra=None,optical=C.project(op["lm_text"],False).words,
                                     strict=C.project(q["text"],False).words)
        for group in link(lines,regs):
            if len(group.rows)==1:
                lines[group.rows[0]]["astra"] = retain([content[n] for n in group.regions])[0]
        result.update({(key,i):v for i,v in lines.items()})
    check(len(result)==300 and hashes==gate.complete(ledger,order)[0])
    return result


def compare(records,masked,placed,prior):
    keys = sorted({(s.page,s.line) for s in placed.values()})
    check(len(keys)>1)
    other = dict(zip(keys,keys[1:]+keys[:1]))
    report = {}
    for uid,it in records.items():
        key = (placed[uid].page,placed[uid].line) if uid in placed else None
        row = {}
        for name,location in (("current",key),("shifted",other.get(key))):
            row[name] = values = {}
            for layer in LAYERS:
                seq = prior[location][layer] if location else None
                j,both = position(masked[uid],seq) if location else ("unlocated",False)
                values[layer] = dict(vote=decide(j,it.pair,seq),both=both)
        report[uid] = row
    return report


def run(root,base,ledger,archive,pin,out):
    prior = sources(root,base,ledger)
    records,masked,counts = prepare(archive,pin)
    placed = locate(records,index(root/base))
    scores = compare(records,masked,placed,prior)
    value = dict(schema="h39-prior-v1",archive=pin,source=digest(Path(__file__).read_bytes()),
                 panel=digest((D/"complete-notebooks.json").read_bytes()),items=scores)
    if not out.exists():
        save_new(out,value)
    raw = out.read_bytes()
    check(decode(raw)==value)
    print("Verified",len(scores),digest(raw))
    for k in LAYERS:
        print(k,dict(Counter("choice" if v["current"][k]["vote"] in ("A","B") else
                             v["current"][k]["vote"] for v in scores.values())))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("root","base","ledger","archive"):
        cli.add_argument(key,type=Path)
    cli.add_argument("pin")
    cli.add_argument("out",type=Path)
    run(**vars(cli.parse_args()))
