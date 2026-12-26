"""Lexical recovery with exact-match bounds over all cheapest word alignments."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re
import string

from compare import (panel, reader, archive, projection, word_edits, roster, digest,
                     decode, check, two_pass, RESERVED)
from conjectures import primary, offered
from correct import row_block

GROUPS = ("first","alternative","raw","page","absent")
EDGE = string.punctuation+"„“”‚‘’«»…–—"
WORD = re.compile(r"[a-zäöü]+")


def words(s):
    out = []
    for token in s.lower().replace("ß","ss").split():
        core = token.strip(EDGE)
        if WORD.fullmatch(core):
            out.append(core)
    return out


def availability(row):
    """Use only the fields that were actually displayed on this page."""
    if not row_block(row)[1]:
        return set(),set(),set()
    return (set(words(row["lm_text"])),set(w for s in offered(row) for w in words(s)),
            set(words(row.get("greedy") or "")))


def classes(rows):
    tokens = {r["line"]:availability(r) for r in rows}
    page = set().union(*(s for row in tokens.values() for s in row))
    result = {}
    for line,sets in tokens.items():
        by_word = {}
        for name,group in zip(GROUPS[:4],(*sets,page),strict=True):
            for word in group:
                by_word.setdefault(word,name)
        result[line] = by_word
    return result


def bounds(ref,hyp,selected):
    """Minimum errors and least/most exact hits in this group over optimal paths."""
    prev = [(j,0,0) for j in range(len(hyp)+1)]
    for i,r in enumerate(ref,1):
        row = [(i,0,0)]
        for j,h in enumerate(hyp,1):
            d,lo,hi = prev[j-1]
            hit = int(r==h and r in selected)
            options = [(d+(r!=h),lo+hit,hi+hit)]
            options.extend((d+1,lo,hi) for d,lo,hi in (row[-1],prev[j]))
            cost = min(d for d,_,_ in options)
            row.append((cost,min(x for d,x,_ in options if d==cost),
                        max(y for d,_,y in options if d==cost)))
        prev = row
    return prev[-1]


def add(counts,ref,hyp,groups):
    source = set(ref)|set(hyp)
    cost = word_edits(" ".join(ref)," ".join(hyp))["errors"]
    for label in GROUPS:
        chosen = {w for w in source if groups.get(w,"absent")==label}
        n,m = (sum(w in chosen for w in seq) for seq in (ref,hyp))
        d,lo,hi = bounds(ref,hyp,chosen)
        check(d==cost and 0<=lo<=hi<=min(n,m))
        counts[label].update(reference=n,emitted=m,low=lo,high=hi)


def evaluate(root,base,ledger,mode):
    answer,receipts,previous = primary(root,base,ledger,mode)
    pages,names = panel(mode)
    check(not RESERVED.intersection(pages) and set(previous)==set(map(str,pages)))
    data = root/"data"
    counts = {}
    n = 0
    for p in pages:
        k = roster()[1][p]
        original,pin = projection(data,p)
        first = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in original}
        outputs = {"first":first}
        outputs["opus_text"],outputs["opus_ink"] = two_pass(first,*archive(data,p,k))
        for name in names:
            prior,_,_ = reader(base,answer,name,p,k)
            outputs[name+"_text"],outputs[name+"_ink"] = two_pass(first,*prior)
        groups = classes(original)
        body = (data/f"cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(pin==digest(body))
        check_page = Counter()
        for item in decode(body)["lines"]:
            if not item.get("text") or item.get("approx"):
                continue
            line = item["line"]
            key = f"{line:02d}"
            ref = item["text"]
            lexical = words(ref)
            n += len(lexical)
            check_page.update(rows=1,words=len(ref.split()))
            for label,values in outputs.items():
                check_page[label] += word_edits(ref,values[key])["errors"]
                if label not in counts:
                    counts[label] = {g:Counter() for g in GROUPS}
                add(counts[label],lexical,words(values[key]),groups[line])
        old = previous[str(p)]
        check(check_page["rows"]==old["rows"] and check_page["words"]==old["words"])
        check(all(check_page[label]==old["errors"][label] for label in outputs))
    for row in counts.values():
        check(sum(c["reference"] for c in row.values())==n)
        check(all(row[g]["reference"]==counts["first"][g]["reference"] for g in GROUPS))
    check(all(counts["first"][g]["emitted"]==0 for g in GROUPS[1:]))
    return dict(panel=mode,lexical_tokens=n,counts=counts,receipts=receipts)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("mode",choices=("pilot","complete"))
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.mode),
                     sort_keys=True,indent=2))
