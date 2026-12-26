"""Count how often Qwen's ink confirmations agree with word positions in the key."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from compare import (panel, word_edits, projection, check, decode, digest, roster,
                     reader, two_pass, FIRST)
from conjectures import primary
from recovered import words


def hits(source,ref,positions):
    # A cell is (distance, fewest hits, most hits) over optimal prefix alignments.
    prev = [(j,0,0) for j in range(len(ref)+1)]
    for i,word in enumerate(source):
        row = [(i+1,0,0)]
        for j,target in enumerate(ref):
            d,lo,hi = prev[j]
            hit = int(word==target and i in positions)
            options = [(d+(word!=target),lo+hit,hi+hit)]
            options.extend((e+1,l,h) for e,l,h in (prev[j+1],row[-1]))
            cost = min(d for d,_,_ in options)
            row.append((cost,min(l for d,l,_ in options if d==cost),
                        max(h for d,_,h in options if d==cost)))
        prev = row
    distance,lo,hi = prev[-1]
    check(distance==word_edits(" ".join(source)," ".join(ref))["errors"])
    check(0<=lo<=hi<=len(positions))
    return lo,hi


def classify(now,ref,span):
    source,query = words(now),words(span)
    n = len(query)
    if not n:
        return "nonlexical"
    starts = [i for i in range(len(source)) if source[i:i+n]==query]
    if not starts:
        return "not_found"
    if len(starts)>1:
        return "repeated"
    lo,hi = hits(source,words(ref),range(starts[0],starts[0]+n))
    return "contradicted" if hi<n else "supported" if lo==n else "ambiguous"


def category(reply):
    if reply is None:
        return "no_answer"
    kinds = {v["verdict"] for v in reply["checks"]}
    if kinds & {"corrected","reverted"}:
        return "proposal"
    if "unsure" in kinds:
        return "unsure"
    check(kinds<={"confirmed"})
    return "confirmed" if kinds else "no_checks"


def tally(row,groups,ref,strict,ink,reply):
    before,after = (word_edits(ref,v)["errors"] for v in (strict,ink))
    row.update(rows=1,words=len(ref.split()),before=before,after=after,wrong_before=int(before>0),
               wrong_after=int(after>0),saved=max(0,before-after),lost=max(0,after-before),
               changed=int(strict!=ink))
    for item in (reply or {}).get("checks",[]):
        verdict = item["verdict"]
        if verdict in ("confirmed","unsure"):
            label = classify(strict,ref,item["word"])
            groups[verdict][label] += 1
            if verdict=="confirmed" and item["sure"]>=90:
                groups["confirmed90"][label] += 1


def original_replies(base,answer,p,rows):
    stage = "pilot" if p in FIRST else "extension"
    run = f"q4-r56-{stage}-look"
    work = base/"qwen"/stage/"look-log"
    plan = answer(work/"plan.json",run)["requests"][str(p)]
    decisions = answer(work/f"pages/p{p:03d}.json",run)["decisions"]
    stats,seen = Counter(),set()
    for pins,item in zip(plan,decisions,strict=True):
        check(pins==item["pins"])
        stats["requests"] += 1
        if item["status"]!="read":
            stats["failed"] += 1
            continue
        key = pins[int(item["retry"])]
        path = work/"requests"/(key+".json")
        obj = answer(path,run)
        check(digest(path.read_bytes())==item["response"] and obj["sha256"]==key)
        check(obj["answer"]["page"]==p)
        for k,r in obj["answer"]["rows"].items():
            check(k not in seen and rows[k]["checks"]==r["checks"])
            seen.add(k)
            stats.update(rows=1,final_first=int(list(r)==["final","checks"]))
            stats.update(c["verdict"] for c in r["checks"])
    check(seen==set(rows))
    return stats


def evaluate(root,base,ledger,mode):
    answer,pins,previous = primary(root,base,ledger,mode)
    groups = {k:Counter() for k in ("confirmed","confirmed90","unsure")}
    classes = {k:Counter() for k in ("no_answer","no_checks","confirmed","unsure","proposal")}
    all_rows = Counter()
    for p in panel(mode)[0]:
        prior,_,_ = reader(base,answer,"qwen",p,roster()[1][p])
        all_rows.update(original_replies(base,answer,p,prior[1]))
        original,pin = projection(root/"data",p)
        first = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in original}
        strict,ink = two_pass(first,*prior)
        body = (root/f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(digest(body)==pin)
        page = Counter()
        for item in decode(body)["lines"]:
            if not item.get("text") or item.get("approx"):
                continue
            k = f'{item["line"]:02d}'
            reply = prior[1].get(k)
            row = Counter()
            tally(row,groups,item["text"],strict[k],ink[k],reply)
            page.update(row)
            classes[category(reply)].update(row)
        old = previous[str(p)]
        check(page["rows"]==old["rows"] and page["words"]==old["words"])
        check(page["before"]==old["errors"]["qwen_text"] and page["after"]==old["errors"]["qwen_ink"])
    missed = Counter()
    for name in ("confirmed","no_checks","no_answer"):
        missed.update(classes[name])
    return dict(panel=mode,receipts=pins,all_replies=all_rows,scored_rows=classes,
                spans=groups,missed=missed)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("mode",choices=("pilot","complete"))
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.mode),
                     sort_keys=True,indent=2))
