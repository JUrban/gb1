"""Audit both passage arms against the sealed lexical and primary comparisons."""
import argparse
from collections import Counter
import json
from pathlib import Path

from compare import (RESERVED, digest, decode, check, projection, word_edits)
from lookup_score import locked
from passage_score import ARMS, FIELDS, FIRST, outcomes, stages
from recovered import GROUPS, add, bounds, classes, words


def trajectory(counts, ref, versions, group):
    """Count in-row matched occurrences by spelling. Repeated copies are interchangeable."""
    missing = set(ref)-set(group)
    for word in sorted(missing):
        matched = {k:bounds(ref,v,{word})[1:] for k,v in versions.items()}
        for name,(lo,hi) in matched.items():
            counts[name+"_low"] += lo
            counts[name+"_high"] += hi
        if any(lo!=hi for lo,hi in matched.values()):
            counts["ambiguous"] += ref.count(word)
            continue
        d,s,i = (matched[k][0] for k in ("draft","strict","ink"))
        counts.update(shared_draft_ink=min(d,i), dropped_from_draft=max(0,d-i),
                      beyond_draft=max(0,i-d), dropped_after_strict=max(0,s-i),
                      beyond_strict=max(0,i-s), total=ref.count(word))


def evaluate(root,base,ledger):
    read,p1 = locked(root,ledger,"passage12-words")
    baseline,_ = read(base/"passage-counts-a.json")
    read,p2 = locked(root,ledger,"lexical12-words")
    old,_ = read(base/"recovered-pilot-a.json")
    check(old["panel"]=="pilot" and old["lexical_tokens"]==615)
    check(all(baseline["receipts"][k]==v for k,v in old["receipts"].items()))
    packets,calls,pins = outcomes(root,base,ledger)
    check(not RESERVED.intersection(FIRST) and calls==baseline["calls"])
    check(all(baseline["receipts"][k]==v for k,v in pins.items()))
    totals = {a:{k:{g:Counter() for g in GROUPS} for k in FIELDS} for a in ARMS}
    transitions = {a:Counter() for a in ARMS}
    control = {g:Counter() for g in GROUPS}
    checks = Counter()
    for p in FIRST:
        rows,pin = projection(root/"data",p)
        source = classes(rows)
        first = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in rows}
        versions = {a:stages(first,packets[a][p]) for a in ARMS}
        body = (root/f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(digest(body)==pin)
        for item in decode(body)["lines"]:
            if not item.get("text") or item.get("approx"):
                continue
            j = item["line"]
            key = f"{j:02d}"
            ref = item["text"]
            seq = words(ref)
            checks.update(rows=1,words=len(ref.split()))
            add(control,seq,words(first[key]),source[j])
            for arm in ARMS:
                readings = versions[arm][key]
                lexical = {k:words(v) for k,v in readings.items()}
                trajectory(transitions[arm],seq,lexical,source[j])
                for k,v in readings.items():
                    checks[arm+"_"+k] += word_edits(ref,v)["errors"]
                    add(totals[arm][k],seq,lexical[k],source[j])
    check(control==old["counts"]["first"] and checks["rows"]==146 and checks["words"]==743)
    for a in ARMS:
        t = transitions[a]
        check(t["total"]+t["ambiguous"]==control["absent"]["reference"]==66)
        for k,r in totals[a].items():
            check(checks[a+"_"+k]==baseline["overall"]["metrics"][a+"_"+k]["errors"])
            check(all(r[g]["reference"]==control[g]["reference"] for g in GROUPS))
            # Per-spelling optima can occur on different minimum-cost alignments.
            check(t[k+"_low"]<=r["absent"]["low"]<=r["absent"]["high"]<=t[k+"_high"])
    return dict(counts=totals,absence=transitions,
                receipts={"passage12-words":p1,"lexical12-words":p2})


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("root","base","ledger"):
        cli.add_argument(key,type=Path)
    opt = cli.parse_args()
    print(json.dumps(evaluate(opt.root.resolve(),opt.base.resolve(),opt.ledger.resolve()),
                     sort_keys=True,indent=2))
