"""Score frozen reader passes on exactly the historical hand-aligned rows. Counts only."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import random

import editdistance

from proof_pass import THIRD, sources
from roster import check, digest, decode, roster, FIRST, RESERVED, TEXT, LOOK, projection
from look_again import merged
from reader_ledger import receipt, verify
from htr.charset import normalize

DIAGNOSTIC = {(8,22),(9,6),(9,7),(10,4),(18,1),(29,11),(41,4),(42,9),
              (82,15),(87,18),(90,11),(94,6),(123,16)}
HISTORY = {0:(186,1076,327,205,155),1:(165,1078,303,204,175),2:(189,1093,321,221,161)}
PILOT = ["astra-r56-text","astra-r56-look","proof-astra-predict","proof-astra-return",
         "q4-r56-pilot-text","q4-r56-pilot-look","proof-q4-predict","proof-q4-return"]
EXTRA = ["q4-r56-extension-text","q4-r56-extension-look"]
ASTRA2 = ["astra-f2-text","astra-f2-look"]


def split_fold():
    rest = sorted(set(roster()[0][2])-set(FIRST))
    check(len(rest)==20)
    return {f"r{i+1}":rest[i*5:i*5+5] for i in range(4)}


def word_edits(ref,hyp):
    """Minimum word edits. Resolve ties by diagonal, then deletion, then insertion."""
    a,b = ref.split(),hyp.split()
    dp = [list(range(len(b)+1))]
    for i,x in enumerate(a,1):
        row = [i]
        for j,y in enumerate(b,1):
            row.append(min(dp[-1][j-1]+(x!=y),dp[-1][j]+1,row[-1]+1))
        dp.append(row)
    i,j = len(a),len(b)
    errors = dp[i][j]
    check(errors==editdistance.eval(b,a))
    sub = drop = add = 0
    while i or j:
        if i and j and dp[i][j]==dp[i-1][j-1]+(a[i-1]!=b[j-1]):
            sub += a[i-1]!=b[j-1]
            i -= 1
            j -= 1
        elif i and dp[i][j]==dp[i-1][j]+1:
            drop += 1
            i -= 1
        else:
            check(j>0 and dp[i][j]==dp[i][j-1]+1)
            add += 1
            j -= 1
    check(sub+drop+add==errors and len(a)+add-drop==len(b))
    return dict(errors=errors,sub=sub,missing=drop,added=add,exact=int(errors==0))


def gate(root,ledger,mode):
    """Check all participating receipts and exact answer paths before touching any references."""
    check(mode in {"pilot","complete","fold2"})
    runs = PILOT + ([] if mode=="pilot" else EXTRA) + (ASTRA2 if mode=="fold2" else [])
    bound = {}
    files = {}
    for run in runs:
        verify(root,ledger,run,"batch")
        path = ledger/receipt(run,"batch")
        raw = path.read_bytes()
        files[run] = digest(raw)
        obj = decode(raw)
        check(obj["run"]==run)
        for key,pin in obj["outputs"].items():
            check(key not in bound)
            bound[key] = (run,pin)
    def answer(path,run):
        name = path.relative_to(root).as_posix()
        check(name in bound and bound[name][0]==run)
        raw = path.read_bytes()
        check(digest(raw)==bound[name][1])
        return decode(raw)
    return answer,files


def canon(rows):
    result = {f"{int(k):02d}":v for k,v in rows.items()}
    check(len(result)==len(rows))
    return result


def two_pass(first,a,b):
    # Rebuild the merge in two ways. A blank image answer retains the strict reading.
    a,b = canon(a),canon(b)
    rows = merged(a,b)
    text,ink = {},{}
    for key,value in first.items():
        previous = a.get(key,{}).get("strict") or value
        checked = (b.get(key,{}).get("final") or "").strip() or previous
        check(checked==(rows.get(key,{}).get("strict") or value))
        text[key] = normalize(previous)
        ink[key] = normalize(checked)
    return text,ink


def archive(data,p,fold):
    check(roster()[1][p]==fold)
    files = [data/"correct/a1_lmb"/f"{stage}_v1_opus/f{fold}/p{p:03d}.json" for stage in ("text","look")]
    values = []
    for path in files:
        obj = decode(path.read_bytes())
        check(int(str(obj.get("page",p)).removeprefix("p"))==p)
        values.append(obj["rows"])
    return values


def reader(base,answer,name,p,k):
    folder = base/name
    lab = f"p{p:03d}.json"
    extra = p not in FIRST
    if name=="qwen":
        group = "extension" if extra else "pilot"
        keys = [f"q4-r56-{group}-{part}" for part in ("text","look")]
        paths = [folder/"text/answers"/lab,folder/group/f"look/f{k}/answers"/lab]
        a,b = "proof-q4-predict","proof-q4-return"
        forecast,proof = folder/"forecast",folder/"proof"/f"f{k}"
    elif extra:
        check(name=="astra" and k==2)
        team, = [t for t,g in split_fold().items() if p in g]
        paths = [folder/f"fold2/text/{team}/answers"/lab,folder/f"fold2/look/{LOOK[team]}/answers"/lab]
        keys = ASTRA2
    else:
        check(name=="astra")
        paths = sources(folder,p,name)
        keys = PILOT[:2]
        team, = [t for t,g in THIRD.items() if p in TEXT[g]]
        forecast,proof = folder/f"forecast/{team}",folder/f"proof/{team}/f{k}"
        a,b = "proof-astra-predict","proof-astra-return"
    def get(path,key):
        x = answer(path,key)
        check(x["page"]==p)
        return x["rows"]
    prior = [get(path,key) for path,key in zip(paths,keys,strict=True)]
    if extra:
        return prior,{},{}
    predicted = get(forecast/"answers"/lab,a)
    final = get(proof/"answers"/lab,b)
    check(final.keys()==predicted.keys() or (not final and name=="qwen"))
    return prior,predicted,final


def panel(mode):
    if mode=="pilot":
        return FIRST,["astra","qwen"]
    if mode=="fold2":
        return sorted(roster()[0][2]),["astra","qwen"]
    check(mode=="complete")
    return sorted(roster()[1]),["qwen"]


def collect(data,base,answer,mode):
    pages,names = panel(mode)
    folds = roster()[1]
    check(not RESERVED.intersection(pages))
    packets = {}
    for p in pages:
        packets[p] = {n:reader(base,answer,n,p,folds[p]) for n in names}
    output,checks = {},{}
    for p in pages:
        k = folds[p]
        rows,pin = projection(data,p)
        first = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in rows}
        stages = {"first":first}
        stages["opus_text"],stages["opus_ink"] = two_pass(first,*archive(data,p,k))
        for name,(prior,predicted,final) in packets[p].items():
            text,ink = two_pass(first,*prior)
            stages[name+"_text"],stages[name+"_ink"] = text,ink
            if mode=="pilot":
                proof = ink.copy()
                check(predicted.keys()<=first.keys())
                for key,entry in predicted.items():
                    review = final.get(key)
                    status = review["decision"] if review else "failed"
                    if status=="change":
                        proof[key] = normalize(review["final"])
                    elif review:
                        check(status in ("keep","open") and normalize(review["final"])==ink[key])
                    checks[name,p,int(key)] = entry["kind"],status
                stages[name+"_proof"] = proof
        raw = (data/f"cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(pin==digest(raw))
        for item in decode(raw)["lines"]:
            if not item.get("text") or item.get("approx"):
                continue
            line = item["line"]
            key = f"{line:02d}"
            ref = item["text"]
            measure = {n:word_edits(ref,v[key]) for n,v in stages.items()}
            output[p,line] = dict(words=len(ref.split()),measures=measure)
    return output,checks


def summary(rows,names):
    metrics = {}
    for name in names:
        totals = Counter()
        for row in rows.values():
            totals.update(row["measures"][name])
        metrics[name] = dict(totals)
    return dict(pages=len({p for p,_ in rows}),rows=len(rows),
                words=sum(r["words"] for r in rows.values()),metrics=metrics)


def paired(rows,left,right):
    pages = {}
    results = Counter()
    for (p,_),row in rows.items():
        a,b = (row["measures"][m]["errors"] for m in (left,right))
        d = b-a
        results["better" if d<0 else "worse" if d else "equal"] += 1
        results["saved"] += max(0,-d)
        results["lost"] += max(0,d)
        results["spoiled_exact"] += int(a==0 and b>0)
        results["made_exact"] += int(a>0 and b==0)
        item = pages.setdefault(p,[0,0])
        item[0] += d
        item[1] += row["words"]
    diffs = list(pages.values())
    results["page_better"] = sum(d<0 for d,_ in diffs)
    results["page_worse"] = sum(d>0 for d,_ in diffs)
    results["delta"] = sum(d for d,_ in diffs)
    check(results["delta"]==results["lost"]-results["saved"])
    if diffs:
        rng = random.Random(562930)
        bs = []
        for _ in range(10000):
            sample = rng.choices(diffs,k=len(diffs))
            denom = sum(w for _,w in sample)
            if denom:
                bs.append(100*sum(d for d,_ in sample)/denom)
        bs.sort()
        results["interval_pp"] = [round(bs[int(q*len(bs))],3) for q in (.025,.975)]
    return dict(results)


def historical(rows,k):
    total = summary(rows,["first","opus_text","opus_ink"])
    check((total["rows"],total["words"],*(v["errors"] for v in total["metrics"].values()))==HISTORY[k])


def subset(rows,pages):
    return {key:v for key,v in rows.items() if key[0] in pages}


def report(rows,checks,mode):
    pages,readers = panel(mode)
    names = list(next(iter(rows.values()))["measures"])
    result = dict(panel=mode,overall=summary(rows,names),comparisons={},by_page={},folds={})
    for p in pages:
        group = summary(subset(rows,[p]),names)
        result["by_page"][str(p)] = dict(rows=group["rows"],words=group["words"],
                errors={n:m.get("errors",0) for n,m in group["metrics"].items()})
    for k,g in roster()[0].items():
        if mode=="complete" or (mode=="fold2" and k==2):
            selected = subset(rows,g)
            historical(selected,k)
            result["folds"][str(k)] = summary(selected,names)
    if mode=="complete":
        check(result["overall"]["pages"]==70)
    if mode=="pilot":
        check(DIAGNOSTIC<=rows.keys())
        result["diagnostic"] = summary({key:rows[key] for key in sorted(DIAGNOSTIC)},names)
        result["checks"] = {}
        for n in readers:
            tests = {(p,r):v for (model,p,r),v in checks.items() if model==n}
            classified = []
            for (p,r),(kind,decision) in sorted(tests.items()):
                row = rows.get((p,r))
                entry = dict(page=p,row=r,kind=kind,decision=decision,scored=bool(row))
                if row:
                    entry["delta"] = (row["measures"][n+"_proof"]["errors"]-
                                      row["measures"][n+"_ink"]["errors"])
                classified.append(entry)
            result["checks"][n] = dict(tests=classified,totals=summary(
                {k:v for k,v in rows.items() if k in tests},names))

    for n in ["opus",*readers]:
        text,ink,proof = (n+"_"+stage for stage in ("text","ink","proof"))
        pairs = [("first",text),(text,ink),("first",ink)]
        if n!="opus":
            pairs += [("opus_text",text),("opus_ink",ink)]
            if mode=="pilot":
                pairs += [(ink,proof),("opus_ink",proof)]
        for a,b in pairs:
            result["comparisons"][a+"_to_"+b] = paired(rows,a,b)
    return result


def evaluate(root,base,ledger,mode):
    answer,receipts = gate(root,ledger,mode)
    rows,checks = collect(root/"data",base,answer,mode)
    return dict(report(rows,checks,mode),receipts=receipts)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("mode",choices=["pilot","complete","fold2"])
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.mode),
                     sort_keys=True,indent=2))
