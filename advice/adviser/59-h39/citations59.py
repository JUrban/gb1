"""Aggregate citation checks after H39. Never export votes, locations or quotations."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from dependency import OPTICAL, cited, decode, verified
from items import check


def lexical(text):
    return re.findall("[a-zäöü]+",text.casefold())


def contains(needle,lines):
    tokens = lexical(needle)
    if not tokens:
        return False
    for line in lines:
        words = lexical(line)
        if any(words[j:j+len(tokens)]==tokens for j in range(len(words))):
            return True
    return False


def status(answer,lines):
    if not answer:
        return "invalid"
    if answer["choice"] not in ("X","Y"):
        return "abstain"
    q = answer["quote"]
    if cited(q,lines):
        return "literal"
    if not q.strip():
        return "empty"
    if contains(q,lines):
        return "lexical_only"
    return "unmatched"


def same_pair(replies,allowed):
    # The second request always reverses the order of the two words.
    return (len(replies)==2 and all(kind in allowed for kind,choice in replies)
            and {choice for kind,choice in replies}=={"X","Y"})


def audit(work,base):
    root = Path(__file__).resolve().parents[3]
    meta = decode((root/"annotations/ms1927/exchange_h39/adviser/q4_dependency.json").read_bytes())
    data = decode(verified(work/"language/verdicts.json",meta["seal"]))
    check(data["parent"]==meta["requests"] and data["counts"]==meta["counts"])
    optical = base/"transfer-optical"
    pins = decode(verified(optical/"sealed.json",OPTICAL))
    pages = {}
    def line(key):
        p,r = key
        if p not in pages:
            doc = decode(verified(optical/"readings"/(p+".json"),pins[p]))
            check(doc["page"]==p)
            pages[p] = {t["line"]:t["lm_text"] for t in doc["lines"]}
        return pages[p][r]

    result = {}
    for arm in ("requested","control"):
        counts = Counter()
        for case in data["items"].values():
            lines = [line(k) for k in case["locations"][arm]]
            replies = []
            for r in case["replies"][arm]:
                ans = r["answer"]
                kind = status(ans,lines)
                check(r["supported"]==(kind in ("literal","abstain")))
                counts[kind] += 1
                replies.append((kind,ans["choice"] if ans else None))
            check(len(replies)==2)
            stable = same_pair(replies,{"literal"})
            check(stable==(case["votes"][arm] in ("A","B")))
            counts["stable_literal"] += int(stable)
            counts["stable_lexical_or_literal"] += int(same_pair(replies,{"literal","lexical_only"}))
            counts["stable_even_without_checking"] += int(same_pair(
                replies,{"literal","lexical_only","empty","unmatched"}))
        check(counts["stable_literal"]==meta["counts"][arm+"_decided"])
        check(sum(counts[k] for k in ("empty","lexical_only","unmatched"))==
              meta["counts"][arm+"_invalid_citation"])
        result[arm] = counts
    return result


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("work",type=Path)
    cli.add_argument("base",type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.work,opt.base),sort_keys=True,indent=2))
