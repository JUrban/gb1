"""What can two independent second readers add to the historical Opus row?"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys

from compare import (panel, gate, reader, archive, projection, word_edits, paired, summary,
                     roster, digest, decode, check, verify, receipt, two_pass)
from roster import ROOT
sys.path.insert(0,str(ROOT/"advice/adviser/44-local-qwen"))
from shared_words import unique_pairs


def protect(seq):
    return any("¤" in token for token in seq)


def bounds(words,ref):
    """Minimum edit costs at every reference prefix after complete alternative phrases."""
    state = list(range(len(ref)+1))
    for options in words:
        ends = []
        for option in options:
            row = state
            for token in option:
                nxt = [row[0]+1]
                for i,x in enumerate(ref,1):
                    nxt.append(min(row[i]+1,nxt[-1]+1,row[i-1]+(x!=token)))
                row = nxt
            ends.append(row)
        state = list(map(min,zip(*ends,strict=True)))
    return state[-1]


def regions(base,a,b,optical,whole):
    am,bm,om = [unique_pairs(base,z) for z in (a,b,optical)]
    shared = [] if whole else [(i,am[i],bm[i]) for i in sorted(am.keys()&bm.keys())
                               if base[i]==a[am[i]]==b[bm[i]]]
    prev = (0,0,0)
    left = 0
    for end in shared+[(len(base),len(a),len(b))]:
        check(all(l<=r for l,r in zip(prev,end)))
        i = end[0]
        if i==len(base):
            right = len(optical)
        else:
            right = om.get(i)
            if right is not None and optical[right]!=base[i]:
                right = None
        first = None if left is None or right is None else optical[left:right]
        pieces = [x[l:r] for x,l,r in zip((base,a,b),prev,end,strict=True)]
        yield pieces,first
        if i<len(base):
            yield [[base[i]]]*3,None
            prev = tuple(z+1 for z in end)
            left = right+1 if right is not None else None


def choices(base,a,b,optical,whole=False,ref=None):
    picked,paths = [],[]
    changes = Counter()
    start = 0
    for (old,x,y),first in regions(base,a,b,optical,whole):
        candidates = [old] + [old if protect(old+z) else z for z in (x,y)]
        paths.append(candidates)
        if old!=x and x==y and not protect(old+x):
            picked.extend(x)
            changes["accepted"] += 1
            if first is not None:
                changes["bounded"] += 1
                changes["optical"] += int(first==x)
                if ref is not None and first==x:
                    replacement = base[:start]+x+base[start+len(old):]
                    delta = (word_edits(ref," ".join(replacement))["errors"] -
                             word_edits(ref," ".join(base))["errors"])
                    changes["reversion_better" if delta<0 else
                            "reversion_worse" if delta>0 else "reversion_tie"] += 1
        else:
            picked.extend(old)
        start += len(old)
    check(start==len(base))
    return picked,paths,changes


def compare_row(strings,ref,counts):
    row = dict(zip(("opus","astra","qwen","optical"),strings,strict=True))
    measure = {k:word_edits(ref,v) for k,v in row.items()}
    for label,whole in (("span",False),("row",True)):
        picked,paths,stats = choices(*[x.split() for x in strings],whole,ref=ref)
        for k,v in stats.items():
            counts[label+"_"+k] += v
        measure[label] = word_edits(ref," ".join(picked))
        floors = {}
        for case,ids in (("astra",(0,1)),("qwen",(0,2)),("both",(0,1,2))):
            options = [[p[i] for i in ids] for p in paths]
            floor = bounds(options,ref.split())
            check(floor<=measure["opus"]["errors"])
            counts[label+"_"+case+"_floor"] += floor
            floors[case] = floor
        check(floors["both"]<=min(floors["astra"],floors["qwen"],measure[label]["errors"]))
    return dict(words=len(ref.split()),measures=measure)

def evaluate(root,base,ledger,mode):
    check(mode in ("pilot","fold2"))
    answer,receipts = gate(root,ledger,mode)
    run = "paired12-words" if mode=="pilot" else "paired25-words"
    verify(root,ledger,run,"batch")
    raw = (ledger/receipt(run,"batch")).read_bytes()
    receipts[run] = digest(raw)
    file = base/f"counts-{mode}-a.json"
    frozen = file.read_bytes()
    check(decode(raw)["outputs"][file.relative_to(root).as_posix()]==digest(frozen))
    previous = decode(frozen)["by_page"]
    data = root/"data"
    rows = {}
    counts = Counter()
    for p in panel(mode)[0]:
        k = roster()[1][p]
        original,pin = projection(data,p)
        first = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in original}
        outputs = [two_pass(first,*archive(data,p,k))[1]]
        for name in ("astra","qwen"):
            readings,_,_ = reader(base,answer,name,p,k)
            outputs.append(two_pass(first,*readings)[1])
        outputs.append(first)
        body = (data/f"cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(pin==digest(body))
        for line in decode(body)["lines"]:
            if not line.get("text") or line.get("approx"):
                continue
            key = f'{line["line"]:02d}'
            strings = [stage[key] for stage in outputs]
            rows[p,line["line"]] = compare_row(strings,line["text"],counts)
        old = previous[str(p)]
        items = [v for (q,_),v in rows.items() if q==p]
        check(old["rows"]==len(items) and old["words"]==sum(v["words"] for v in items))
        for left,right in zip(("opus","astra","qwen","optical"),
                              ("opus_ink","astra_ink","qwen_ink","first")):
            check(old["errors"][right]==sum(v["measures"][left]["errors"] for v in items))
    names = list(next(iter(rows.values()))["measures"])
    return dict(panel=mode,overall=summary(rows,names),counts=dict(counts),
                versus_opus={n:paired(rows,"opus",n) for n in ("span","row")},receipts=receipts)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("mode",choices=["pilot","fold2"])
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.mode),
                     sort_keys=True,indent=2))
