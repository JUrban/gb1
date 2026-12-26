"""Evaluate the two context arms offline only after both folds have complete sealed answers."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
from statistics import median

import neighbour_read as reader
from neighbours import ARMS, decode, require, sha, targets, validated
from project_fold import digest
from score import formula_edits, word_edits
from selective1_eval import difference


PILOT = {30,53,118}


def panels():
    per_fold = {k:set(targets(k)) for k in (3,4)}
    pages = per_fold[3] | per_fold[4]
    require(len(pages) == 38 and PILOT <= pages, "Wrong overlap")
    return dict(main=pages-PILOT, all=pages, pilot=PILOT,
                main3=per_fold[3]-PILOT, main4=per_fold[4]-PILOT)


def qualifies(errors, usage):
    full, first = (usage[a] for a in ARMS)
    main = errors["main"]
    return (main["first"] <= main["full"]+2 and main["first"]+10 <= main["optical"] and
            all(errors[k]["first"] <= errors[k]["full"]+3 for k in ("main3","main4")) and
            first["prompt"]*10 <= full["prompt"]*7 and first["generated"]*20 <= full["generated"]*21
            and first["fallback"] == full["fallback"] == 0)


def seal(path):
    h = (path/"answers.sha256").read_text().split()[0]
    require(digest(path/"sealed.json") == h, "Changed seal")
    return h


def blind(k, files):
    src, plan, sizes, out = files
    pin, gpu = seal(src), seal(out)
    with redirect_stdout(io.StringIO()):
        pages, elapsed = reader.run(k, src, pin, plan, sizes, out, "replay")
    require(pin == seal(src) and gpu == seal(out), "Changed during replay")
    inventory = decode((src/"sealed.json").read_bytes())["pages"]
    rows = {}
    for p in targets(k):
        key = f"p{p:03d}.json"
        data = (src/"readings"/key).read_bytes()
        require(sha(data) == inventory[key]["reading"], "Changed optical page")
        rows[p] = validated(p,decode(data))
    return rows, pages, elapsed


def references(data, page, lines):
    require(page in panels()["all"], "Page outside scoring panel")
    key = f"p{page:03d}"
    doc = decode((data/"readings_a1c"/(key+".json")).read_bytes())
    require(doc["page"] == key, "Wrong reference page")
    require([r["line"] for r in doc["lines"]] == [r["line"] for r in lines], "Different detector rows")
    result = {}
    for r in doc["lines"]:
        text = (r.get("text") or "").strip()
        if text and not r.get("approx"):
            require(r.get("spec") == "T" and r.get("align") == "hand" and r["approx"] is False,
                    "Unexpected reference origin")
            result[r["line"]] = text
    return result


def collect(inputs, replies):
    optical = {(p,r["line"]):r["lm_text"].strip() for p,lines in inputs.items() for r in lines}
    strings = {"optical":optical, **{a:optical.copy() for a in ARMS}}
    groups, seen, timing = {}, set(), {a:[] for a in ARMS}
    usage = {a:Counter(dict(fallback=0,groups=0,requests=0,retries=0,prompt=0,generated=0)) for a in ARMS}
    for page in replies:
        a,p = page["arm"],page["page"]
        require((a,p) not in seen and p in inputs and a in ARMS, "Unexpected page")
        seen.add((a,p))
        where = []
        for call in page["calls"]:
            ids = [(p,i) for i in call["targets"]]
            require(ids and len(ids) <= 5 and all(k in optical for k in ids), "Wrong target")
            where.extend(ids)
            attempts = call["attempts"]
            require(len(attempts) in (1,2) and (len(attempts)==1 or attempts[0]["reason"]=="length"),
                    "Unexpected retry")
            usage[a].update(groups=1,requests=len(attempts),fallback=int(call["status"]!="read"),
                            retries=len(attempts)-1)
            for attempt in attempts:
                u = attempt["usage"]
                usage[a].update(prompt=u["prompt_tokens"],generated=u["completion_tokens"])
                if "seconds" in attempt:
                    timing[a].append(attempt["seconds"])
        require(where == sorted(set(where)) and groups.setdefault(p,where) == where, "Target mismatch")
        for key, edit in page["changes"].items():
            address = p,int(key)
            require(address in where and key == f"{address[1]:02d}", "Unexpected change")
            strings[a][address] = edit["strict"]
    require(seen == {(a,p) for a in ARMS for p in inputs}, "Missing page")
    for a,v in usage.items():
        v.update(timed_requests=len(timing[a]))
        v["median_request_seconds"] = median(timing[a]) if timing[a] else None
        v["sum_request_seconds"] = round(sum(timing[a]),3)
    return strings, set().union(*groups.values()), usage


def measure(pages, refs, strings, targeted):
    counts = {p:0 for p in sorted(pages)}
    errors = {a:{} for a in strings}
    formulas = {a:Counter(added=0,removed=0,moved=0) for a in ARMS}
    for k,ref in refs.items():
        p,i = k
        if p not in pages:
            continue
        counts[p] += len(ref.split())
        for a,predictions in strings.items():
            text = predictions[k]
            errors[a][k] = word_edits(ref,text)["total"]
            if a in ARMS:
                formulas[a].update(formula_edits(strings["optical"][k],text))
    scored = set(errors["optical"])
    return dict(pages=len(pages),rows=sum(p in pages for p,_ in strings["optical"]),
                targets=sum(p in pages for p,_ in targeted),scored=len(scored),
                scored_targets=len(scored & targeted),words=sum(counts.values()),
                formulas_vs_optical=formulas,errors={a:sum(v.values()) for a,v in errors.items()},
                comparisons={b+"_vs_"+a:difference(errors[a],errors[b],counts) for a,b in
                             (("optical","full"),("optical","first"),("full","first"))})


def evaluate(data, fold3, fold4):
    inputs, answers, elapsed = {}, [], {}
    for k, files in ((3,fold3),(4,fold4)):
        rows, records, elapsed[k] = blind(k,files)
        require(not rows.keys() & inputs.keys(), "Duplicate page in folds")
        inputs.update(rows)
        answers.extend(records)
    require(set(inputs) == panels()["all"], "Incomplete coverage")
    strings, targeted, usage = collect(inputs,answers)
    refs = {(p,i):text for p,lines in inputs.items() for i,text in references(data,p,lines).items()}
    report = {name:measure(pages,refs,strings,targeted) for name,pages in panels().items()}
    return dict(panels=report,usage=usage,interleaved_wall_seconds=elapsed,
                qualified=qualifies({n:r["errors"] for n,r in report.items()},usage))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--data",type=Path,required=True)
    for k in (3,4):
        cli.add_argument("--fold"+str(k),nargs=4,metavar=("BLIND","PLAN","SIZES","OUT"),type=Path,required=True)
    print(json.dumps(evaluate(**vars(cli.parse_args())),indent=2,sort_keys=True,allow_nan=False))
