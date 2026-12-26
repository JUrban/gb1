"""Evaluate the two sealed passage reconstructions on the original 12-page panel."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from compare import (archive, check, decode, digest, paired, projection, reader, receipt,
                     roster, subset, summary, two_pass, verify, word_edits)
from conjectures import clean, offered, primary, readings
from passage import ARMS, STAGES, FIRST, VERSION

FIELDS = ("draft","strict","best","ink")


def outcomes(root,base,ledger):
    """Require a complete receipt for every stage of both arms before scoring."""
    records,counts,pins = {},{},{}
    for arm in ARMS:
        records[arm] = {p:{} for p in FIRST}
        for stage in STAGES:
            run = "q4-passage-"+arm+"-"+stage
            verify(root,ledger,run,"batch")
            raw = (ledger/receipt(run,"batch")).read_bytes()
            info = decode(raw)
            check(info["run"]==run)
            pins[run] = digest(raw)

            def read(f):
                data = f.read_bytes()
                check(info["outputs"][f.relative_to(root).as_posix()]==digest(data))
                return decode(data),digest(data)

            work = base/arm/"pilot"/(stage+"-log")
            seal,_ = read(work/"sealed.json")
            check(seal["mode"]==VERSION+arm and set(seal["pages"])==set(map(str,FIRST)))
            counts[run] = seal["counts"]
            statuses = Counter()
            for p in FIRST:
                marker,mark = read(work/f"pages/p{p:03d}.json")
                folder = base/arm/stage
                if stage=="look":
                    folder = base/arm/f"pilot/look/f{roster()[1][p]}"
                record,pin = read(folder/f"answers/p{p:03d}.json")
                check(record["page"]==p and marker["answer"]==pin)
                check(seal["pages"][str(p)]==dict(answer=pin,receipt=mark))
                statuses.update(d["status"] for d in marker["decisions"])
                records[arm][p][stage] = record["rows"]
            check(dict(statuses)==counts[run])
    return records,counts,pins


def stages(first,answers):
    proposed = answers["draft"].get("readings",{})
    check(proposed.keys()<=first.keys())
    later = readings(first,[answers["text"],answers["look"]])
    return {key:dict(zip(FIELDS,(clean(proposed.get(key,"").strip() or f),*later[key]),strict=True))
            for key,f in first.items()}


def additions(values,measures,floor,initial):
    e = {k:v["errors"] for k,v in measures.items()}
    checks = Counter()
    before = min(initial["errors"],e["strict"],e["best"],e["ink"])
    checks.update(without_draft=before,with_draft=min(before,e["draft"]),
                  extra_from_draft=max(0,before-e["draft"]),
                  draft_beats_optical=int(e["draft"]<floor),
                  draft_saving_vs_optical=max(0,floor-e["draft"]),
                  distinct_best=int(values["best"]!=values["strict"]))
    if e["draft"]<floor:
        checks["ink_also_beats_optical" if e["ink"]<floor else "ink_loses_advantage"] += 1
        checks["ink_same_as_draft"] += int(values["ink"]==values["draft"])
        checks["ink_as_good_as_draft"] += int(e["ink"]<=e["draft"])
    return checks


def evaluate(root,base,ledger):
    packets,calls,pins = outcomes(root,base,ledger)
    answer,prior,previous = primary(root,base,ledger,"pilot")
    check(set(previous)==set(map(str,FIRST)))
    rows = {}
    counts = {a:Counter() for a in ARMS}
    data = root/"data"
    for p in FIRST:
        k = roster()[1][p]
        original,pin = projection(data,p)
        source = {f'{r["line"]:02d}':r for r in original}
        first = {j:r.get("lm_text") or "" for j,r in source.items()}
        old = {"first":first,"opus_ink":two_pass(first,*archive(data,p,k))[1],
               "qwen_ink":two_pass(first,*reader(base,answer,"qwen",p,k)[0])[1]}
        versions = {a:stages(first,packets[a][p]) for a in ARMS}
        for a in ARMS:
            for j,f in first.items():
                for field,value in versions[a][j].items():
                    counts[a][field+"_formula_changed_all"] += int(f.count("¤")!=value.count("¤"))
        body = (data/f"cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(pin==digest(body))
        for line in decode(body)["lines"]:
            if not line.get("text") or line.get("approx"):
                continue
            j = f'{line["line"]:02d}'
            ref = line["text"]
            measures = {name:word_edits(ref,v[j]) for name,v in old.items()}
            floor = min([measures["first"]["errors"]]+
                        [word_edits(ref,v)["errors"] for v in offered(source[j])])
            for a in ARMS:
                options = versions[a][j]
                scores = {name:word_edits(ref,v) for name,v in options.items()}
                counts[a].update(additions(options,scores,floor,measures["first"]))
                for field,v in options.items():
                    counts[a][field+"_formula_changed_scored"] += int(first[j].count("¤")!=v.count("¤"))
                measures.update({a+"_"+name:v for name,v in scores.items()})
            rows[p,line["line"]] = dict(words=len(ref.split()),measures=measures)
        current = summary(subset(rows,[p]),old)
        prev = previous[str(p)]
        check(current["words"]==prev["words"] and current["rows"]==prev["rows"])
        for name in old:
            check(current["metrics"][name]["errors"]==prev["errors"][name])
    overall = summary(rows,list(next(iter(rows.values()))["measures"]))
    check((overall["pages"],overall["rows"],overall["words"])==(12,146,743))
    comparisons = {"delayed_vs_immediate":paired(rows,"immediate_ink","delayed_ink")}
    for a in ARMS:
        for control in ("opus_ink","qwen_ink",a+"_strict"):
            comparisons[a+"_vs_"+control] = paired(rows,control,a+"_ink")
    return dict(overall=overall,counts=counts,comparisons=comparisons,calls=calls,receipts={**pins,**prior})


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
