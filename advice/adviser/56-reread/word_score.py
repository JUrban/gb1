"""Evaluate the H27 forecast and image steps with optional multiword proposals."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json

import editdistance

from word_pass import sw, PAIRS, draft, spots
from compare import gate, reader, two_pass, receipt, verify
from roster import check, digest, decode, roster
from correct import pairs


def variants(words,proposals):
    """Emit the original choice first, then whole proposed phrases at this site."""
    sites = {}
    for entry in proposals:
        key = entry["k"],entry["ins"]
        check(key not in sites and int(not key[1])<=key[0]<=len(words))
        sites[key] = [() if c=="-" else tuple(sw.clean(c).split()) for c in entry["cands"]]
    for k in range(len(words)+1):
        if k:
            yield [(words[k-1],),*sites.get((k,False),[])]
        if (k,True) in sites:
            yield [(),*sites[k,True]]


def best(ref,words,proposals):
    """Word edit minimum over a concatenation of sets of alternative phrases."""
    state = list(range(len(ref)+1))
    for options in variants(words,proposals):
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


def errors(ref,out):
    d = editdistance.eval(ref,out)
    check(sw.errors(ref,out)==d)
    return d


def address(item):
    return item["row"],item["k"],item["ins"]

def row_score(ref,words,short,forecasts,decisions):
    count = Counter(rows=1,words=len(ref),before=errors(ref,words),short=errors(ref,short))
    alignment = {j:i for i,j in pairs(ref,words) if j is not None}
    proposed = {address(f) for f in forecasts}
    for f in forecasts:
        if f["ins"]:
            count["forecast_gap"] += 1
            continue
        count["forecast_word"] += 1
        j = f["k"]-1
        i = alignment[j]
        if i is None or ref[i]!=words[j]:
            count["forecast_wrong"] += 1
            choices = [sw.clean(c) for c in f["cands"]]
            count["candidate_matches"] += int(i is not None and ref[i] in choices)
            count["first_matches"] += int(i is not None and ref[i]==choices[0])
    after = sw.apply_decisions(words,decisions)
    count["after"] = errors(ref,after)
    eligible = []
    for item in decisions:
        key = item["verdict"]
        count["decided_"+key] += 1
        if key!="change" or item["cert"]<60:
            continue
        eligible.append(dict(item,cands=[item["new"]]))
        count["accepted"] += 1
        count["unpredicted_site"] += int(address(item) not in proposed)
        delta = errors(ref,sw.apply_decisions(words,[item]))-count["before"]
        count["isolated_delta"] += delta
        count["fixed" if delta<0 else "broken" if delta>0 else "neutral"] += 1
    count["first_floor"] = best(ref,words,[dict(f,cands=f["cands"][:1]) for f in forecasts])
    count["all_floor"] = best(ref,words,forecasts)
    count["accepted_floor"] = best(ref,words,eligible)
    check(count["all_floor"]<=count["first_floor"]<=count["before"])
    check(count["accepted_floor"]<=min(count["before"],count["after"]))
    return count

def evaluate(root,base,ledger,model):
    check(model in ("astra","qwen"))
    name = "astra" if model=="astra" else "q4"
    answer,pins = gate(root,ledger,"pilot")
    logs = {}
    for stage in ("paired12-words",name+"-h27-forecast",name+"-h27-ink"):
        verify(root,ledger,stage,"batch")
        raw = (ledger/receipt(stage,"batch")).read_bytes()
        pins[stage] = digest(raw)
        logs[stage] = decode(raw)["outputs"]

    def bound(path,stage):
        key = path.relative_to(root).as_posix()
        check(logs[stage][key]==digest(path.read_bytes()))

    previous = base/"counts-pilot-a.json"
    bound(previous,"paired12-words")
    pilot = decode(previous.read_bytes())
    summary = Counter()
    baseline = Counter()
    pages = {}
    for team,group in PAIRS.items():
        rd = base/model/"h27"/team/"readers"/team
        for p in group:
            data = root/"data"
            rows,parents = draft(data,base/model,model,p)
            first = {f'{r["row"]:02d}':" ".join(r["first"]) for r in rows}
            prior,_,review = reader(base,answer,model,p,roster()[1][p])
            _,ink = two_pass(first,*prior)
            d = rd/f"page{p:03d}"
            for file in ("forecasts.tsv","argument.md"):
                bound(d/file,name+"-h27-forecast")
            bound(d/"decisions.tsv",name+"-h27-ink")
            keys = spots(d,rows,"forecasts")
            spots(d,rows,"decisions",keys)
            forecasts,decisions = sw.forecasts(d),sw.decisions(d)
            raw = (data/f"cv/a1_lmb/p{p:03d}.json").read_bytes()
            check(digest(raw)==parents[0])
            ref = {r["line"]:r["text"].split() for r in decode(raw)["lines"]
                   if r.get("text") and not r.get("approx")}
            count = Counter(forecasts=len(forecasts),decisions=len(decisions))
            for row in rows:
                i = row["row"]
                words = row["toks"]
                key = f"{i:02d}"
                check(ink[key].split()==words)
                fs = [f for f in forecasts if f["row"]==i]
                ds = [x for x in decisions if x["row"]==i]
                count["fallback"] += sum(x["argument"]=="Pipeline fallback" for x in ds)
                if i not in ref:
                    count["unscored_forecasts"] += len(fs)
                    count["unscored_decisions"] += len(ds)
                    count["unscored_changes"] += sum(x["verdict"]=="change" and x["cert"]>=60 for x in ds)
                    continue
                short = sw.clean(review[key]["final"]).split() if key in review else words
                count.update(row_score(ref[i],words,short,fs,ds))
            old = pilot["by_page"][str(p)]
            check(count["words"]==old["words"] and count["rows"]==old["rows"] and
                  count["before"]==old["errors"][model+"_ink"] and
                  count["short"]==old["errors"][model+"_proof"])
            baseline.update(dict(rows=old["rows"],words=old["words"],errors=old["errors"]["opus_ink"]))
            summary.update(count)
            pages[str(p)] = dict(count)
    check(baseline==dict(rows=66,words=361,errors=63))
    return dict(model=model,totals=dict(summary),pages=pages,opus=dict(baseline),receipts=pins)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("model",choices=["astra","qwen"])
    a = cli.parse_args()
    print(json.dumps(evaluate(a.root.resolve(),a.base.resolve(),a.ledger.resolve(),a.model),
                     sort_keys=True,indent=2))
