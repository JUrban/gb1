"""Audit already offered whole-row conjectures, after the primary score is sealed."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from compare import (panel, gate, reader, archive, projection, word_edits, canon, normalize,
                     roster, digest, decode, check, verify, receipt, two_pass, RESERVED)
from correct import row_block

RUNS = {"pilot":"paired12-words","complete":"paired75-words"}
HISTORICAL = {0:191,1:194,2:218}


def clean(text):
    return " ".join(normalize(text).split())


def offered(row):
    """Use exactly the original eight distinct alternatives, excluding raw."""
    shown,_ = row_block(row)
    return [clean(s.split(": ",1)[1]) for s in shown if s.startswith("  alt ")]


def readings(first,prior):
    text,ink = two_pass(first,*prior)
    guesses = canon(prior[0])
    return {k:(clean(text[k]),clean(guesses.get(k,{}).get("best") or text[k]),clean(ink[k]))
            for k in first}


def errors(ref,hyp):
    return word_edits(ref,hyp)["errors"]


def tally(ref,values,original,optimum):
    strict,best,ink = values
    s,b,i = (errors(ref,h) for h in values)
    before = min(original,s,i)
    after = min(before,b)
    out = Counter(strict=s,best=b,ink=i,without_best=before,without_ink=min(original,s,b),
                  all_four=after,extra_best=before-after,extra_ink=min(original,s,b)-after,
                  beyond_optical_text=max(0,optimum-min(s,b)),
                  beyond_optical_all=max(0,optimum-min(s,b,i)))
    if best!=strict:
        kind = "better" if b<s else "worse" if b>s else "tie"
        decision = "best" if ink==best else "strict" if ink==strict else "other"
        out.update({"distinct":1,kind:1,kind+"_"+decision:1,
                    "saved":max(s-b,0),"lost":max(b-s,0)})
    return out


def primary(root,base,ledger,mode):
    check(mode in RUNS)
    answer,receipts = gate(root,ledger,mode)
    run = RUNS[mode]
    verify(root,ledger,run,"batch")
    raw = (ledger/receipt(run,"batch")).read_bytes()
    receipts[run] = digest(raw)
    file = base/f"counts-{mode}-a.json"
    frozen = file.read_bytes()
    check(decode(raw)["outputs"][file.relative_to(root).as_posix()]==digest(frozen))
    report = decode(frozen)
    check(report["panel"]==mode and report["receipts"]=={k:v for k,v in receipts.items() if k!=run})
    return answer,receipts,report["by_page"]


def evaluate(root,base,ledger,mode):
    answer,receipts,previous = primary(root,base,ledger,mode)
    pages,names = panel(mode)
    check(not RESERVED.intersection(pages) and set(previous)==set(map(str,pages)))
    data = root/"data"
    counts = {n:Counter() for n in ["opus"]+names}
    optical,folds = Counter(),Counter()
    for p in pages:
        k = roster()[1][p]
        original,pin = projection(data,p)
        source = {f'{r["line"]:02d}':r for r in original}
        first = {key:r.get("lm_text") or "" for key,r in source.items()}
        stages = {"opus":readings(first,archive(data,p,k))}
        for name in names:
            stages[name] = readings(first,reader(base,answer,name,p,k)[0])
        body = (data/f"cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(pin==digest(body))
        old = previous[str(p)]
        score = Counter()
        for line in decode(body)["lines"]:
            if not line.get("text") or line.get("approx"):
                continue
            key = f'{line["line"]:02d}'
            ref = line["text"]
            f = errors(ref,first[key])
            o = min([f]+[errors(ref,s) for s in offered(source[key])])
            score.update(rows=1,words=len(ref.split()),first=f,alternative_floor=o,
                         rows_helped=int(o<f))
            for n,v in stages.items():
                res = tally(ref,v[key],f,o)
                counts[n].update(res)
                score[n+"_text"] += res["strict"]
                score[n+"_ink"] += res["ink"]
                if n=="opus":
                    folds[k] += res["best"]
        for field in ("rows","words"):
            check(score[field]==old[field])
        for field in ("first",*(n+t for n in stages for t in ("_text","_ink"))):
            check(score[field]==old["errors"][field])
        optical.update({key:score[key] for key in ("rows","words","first","alternative_floor","rows_helped")})
    if mode=="complete":
        check(dict(folds)==HISTORICAL)
    return dict(panel=mode,readers=counts,optical=optical,opus_best_by_fold=folds,receipts=receipts)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("mode",choices=RUNS)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.mode),
                     sort_keys=True,indent=2))
