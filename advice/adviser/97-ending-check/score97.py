"""Aggregate evaluation after offline replay. Single-site effects and joint row edits are distinct."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import contextlib
import io
import json
from pathlib import Path

from read97 import CHOICES, MODES, SCHEMA, check, decode, digest, panel, run

PLAN="cb8b3636d9ca70a339b3c078d6656db7ee2980bf983e5b0e7cdb6bace180a306"
SIZES="64790bc13630c0debcf60153e01fa593cfb04de5d6e93f4ee3b0e07c7da49db4"
FIELDS=("grammar","literal","visible")


def parse(raw,mode):
    try:
        v=decode(raw["content"]) if raw["finish"]=="stop" else None
    except (ValueError,TypeError,KeyError):
        return None
    if not isinstance(v,dict) or set(v)!=set(SCHEMA["required"]) or not all(type(x)==str for x in v.values()):
        return None
    if any(v[k] not in CHOICES for k in ("grammar","literal")):
        return None
    if v["visible"] not in (("A","B","unclear") if mode=="ink" else ("no image",)):
        return None
    return {k:v[k] for k in FIELDS}


def pair(a,b,direction):
    # A in the first order is the shorter spelling, B in the second.
    if not a or not b:
        return dict.fromkeys(FIELDS,"invalid")
    def align(value,rev):
        if value not in ("A","B"):
            return value
        shorter=(value=="A")!=rev
        return "a1" if (direction=="add")==shorter else "final"
    out={}
    for k in FIELDS:
        x,y=align(a[k],False),align(b[k],True)
        out[k]=x if x==y else "order_differs"
    return out


def describe(pairs):
    counts={k:Counter(x[k] for x in pairs) for k in FIELDS}
    counts["opposite_grammar_literal"]=sum({x["grammar"],x["literal"]}=={"a1","final"} for x in pairs)
    counts["grammar_resolved_literal_open"]=sum(x["grammar"] in ("a1","final") and x["literal"]=="open" for x in pairs)
    return counts


def apply(ids,records,base):
    tally=Counter(fix=0,harm=0,tie=0)
    edits=defaultdict(list)
    for i in sorted(ids):
        addr,fold,short_or_long,start,ref,s=records[i]
        alt=start.copy()
        alt[s.j]=short_or_long[s.i]
        d=panel.distance(ref,start)-panel.distance(ref,alt)
        tally[{1:"fix",-1:"harm",0:"tie"}[d]]+=1
        edits[addr].append(i)
    net=[0,0,0]
    for addr,batch in edits.items():
        _,f,_,start,ref,_=records[batch[0]]
        edited=start.copy()
        positions=set()
        for i in batch:
            _,fold,first,_,_,s=records[i]
            check(fold==f and s.j not in positions)
            positions.add(s.j)
            edited[s.j]=first[s.i]
        net[f]+=panel.distance(ref,start)-panel.distance(ref,edited)
    return dict(switches=len(ids),**tally,edited_rows=len(edits),net_saved=sum(net),
                errors=base-sum(net),fold_net=net)


def evaluate(cases,plan,replies,seal):
    records=[]
    base=Counter()
    for p,l,f,_,a,b,sites,ref in panel.decisions():
        base.update(rows=1,words=len(ref),final=panel.distance(ref,b),a1=panel.distance(ref,a))
        for s in sites:
            case=cases[len(records)]
            check(case["key"]==(p,l,s.i,s.j))
            check(case["words"]==sorted([panel.TOKEN.fullmatch(w)[2] for w in (a[s.i],b[s.j])],key=len))
            records.append(((p,l),f,a,b,ref,s))
    check(base==dict(rows=519,words=3082,final=466,a1=905) and len(records)==len(cases)==73)
    items={}
    for job,reply in zip(plan,replies,strict=True):
        pos=(job["case"],job["view"],job["reverse"])
        check(pos not in items)
        items[pos]=parse(reply,job["view"])
    check(len(items)==292)
    groups=defaultdict(set)
    pairs={m:{} for m in MODES}
    for i,rec in enumerate(records):
        s=rec[-1]
        groups["familiar" if s.panel else "primary"].add(i)
        if not s.panel and s.direction=="add" and s.letter=="n":
            groups["n_cue" if s.cue else "n_other"].add(i)
        for m in MODES:
            pairs[m][i]=pair(items[i,m,0],items[i,m,1],s.direction)
    check({k:len(v) for k,v in groups.items()}==dict(primary=69,familiar=4,n_cue=8,n_other=15))
    result={}
    for tag,group in groups.items():
        def switched(m):
            return {i for i in group if pairs[m][i]["literal"]=="a1"}
        text,ink=map(switched,MODES)
        by_rule=dict(always=group,keep=set(),text=text,ink=ink,visible={i for i in ink if pairs["ink"][i]["visible"]=="a1"},
                     both=text&ink,text_only=text-ink,ink_only=ink-text)
        revised={k:apply(v,records,base["final"]) for k,v in by_rule.items()}
        result[tag]=dict(n=len(group),paired={m:describe([pairs[m][i] for i in group]) for m in MODES},rules=revised)
        check(revised["always"]["errors"]=={"primary":512,"familiar":462,"n_cue":465,"n_other":477}[tag])
    return dict(plan=PLAN,replay=seal,baseline=base,invalid_replies=sum(x is None for x in items.values()),groups=result)


def audit(root,dest):
    check(digest((dest/"plan.json").read_bytes())==PLAN and digest((dest/"sizes.json").read_bytes())==SIZES)
    with contextlib.redirect_stdout(io.StringIO()):
        data=run(root,dest,"replay")
    return evaluate(*data)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("dest",type=Path)
    opt=cli.parse_args()
    print(json.dumps(audit(opt.root.resolve(),opt.dest.resolve()),sort_keys=True,indent=2))
