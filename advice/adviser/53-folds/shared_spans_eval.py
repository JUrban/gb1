"""Check both sealed derived readings and the original context study before comparison."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from shared_spans import ARMS, args, assemble, check, decode, primary, require
from score import word_edits, formula_edits


def qualifies(panels):
    main = panels["main"]["errors"]
    folds = [panels[p]["errors"] for p in ("main3","main4")]
    return (main["spans"]+5<=min(main["first"],main["full"]) and main["spans"]+2<=main["row"]
            and all(f["spans"]<=min(f["first"],f["full"]) for f in folds)
            and not any(panels["all"]["formulas"]["spans"].values()))


def measure(pages, refs, strings, derived):
    items = {(r["page"],r["line"]):r for r in derived if r["page"] in pages}
    require(len(items)==sum(k[0] in pages for k in strings["optical"]),"Lost rows")
    edits = Counter()
    formulas = {name:Counter(added=0,removed=0,moved=0) for name in ("spans","row")}
    counts = {p:0 for p in sorted(pages)}
    errors = {name:{} for name in (*strings,*formulas)}
    for k,item in items.items():
        identical = item["same_request"] is True
        source = strings["optical"][k]
        different = item["spans"]!=item["row"]
        accepted = item["detail"]["accepted"]
        edits.update(accepted=accepted,same_request_accepted=accepted*identical,
                     accepted_rows=int(accepted>0),rows_different=int(different),
                     scored_different=int(different and k in refs))
        for name,c in formulas.items():
            c.update(formula_edits(source,item[name]))
        if k not in refs:
            continue
        ref = refs[k]
        counts[k[0]] += len(ref.split())
        for name,by_row in errors.items():
            candidate = strings[name][k] if name in strings else item[name]
            by_row[k] = word_edits(ref,candidate)["total"]
    contrasts = {name:primary.difference(before,errors["spans"],counts)
                 for name,before in errors.items() if name!="spans"}
    return dict(pages=len(pages),rows=len(items),scored=len(errors["optical"]),words=sum(counts.values()),
                edits=edits,formulas=formulas,errors={a:sum(es.values()) for a,es in errors.items()},
                spans_vs=contrasts)


def evaluate(folds,out,data,previous):
    frozen = primary.seal(out)
    derived,inputs,strings = assemble(folds)
    check(out,derived)
    require(frozen==primary.seal(out),"Changed derived seal")
    # No reference calls occur here until all three seals and the derived text agree.
    prior = decode(previous.read_bytes())
    original = primary.evaluate(data,folds[3],folds[4])
    require(prior==json.loads(json.dumps(original,allow_nan=False)),"Changed primary result")
    refs = {(p,i):text for p,lines in inputs.items() for i,text in primary.references(data,p,lines).items()}
    report = {}
    for name,pages in primary.panels().items():
        result = measure(pages,refs,strings,derived["records"])
        old = prior["panels"][name]
        require(all(result[key]==old[key] for key in ("pages","rows","scored","words")) and
                all(result["errors"][a]==old["errors"][a] for a in ("optical",*ARMS)),
                "Unmatched baseline")
        report[name] = result
    check(out,derived)
    require(primary.seal(out)==frozen,"Derived readings changed")
    for k,files in folds.items():
        require(derived["pins"][str(k)]==[primary.seal(f) for f in (files[0],files[3])],"Changed sources")
    return dict(panels=report,usage=prior["usage"],qualified=qualifies(report))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--data",type=Path,required=True)
    cli.add_argument("--previous",type=Path,required=True)
    opt = args(cli)
    result = evaluate({3:opt.fold3,4:opt.fold4},opt.out,opt.data,opt.previous)
    print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
