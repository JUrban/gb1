"""H34 A. Count first diplomatic letters only at precommitted places. Output counts only."""
import argparse
from collections import Counter
import os
from pathlib import Path

from receive import CANDIDATES, MAP, verified, pinned_map
from map_places import LOCATIONS, ADDENDUM, LETTER, require, spans, fnorm, encode, decode
from compare_rows import fold

SIDES = ("collator","second")
TIERS = ("all","both","direct")


def symbol(tex):
    tokens = fnorm(tex)
    require(len(tokens)==1 and LETTER.fullmatch(tokens[0]),"unexpected candidate type")
    return tokens[0]


def validate(table,mapping):
    require(table["schema"]=="gb1-h15d-candidates-v1" and table["locations_sha256"]==LOCATIONS
            and table["addendum_list_sha256"]==ADDENDUM and set(table["rows"])==set(mapping["rows"]),
            "wrong candidate table")
    verdicts,judgments = {},Counter()
    for rid,row in table["rows"].items():
        loc = mapping["rows"][rid]
        group = row["group"]
        require(group==loc["group"] and row["asked"] is loc["asked"],"wrong location")
        judge,win = row["judge_for_the_row"],row["verdict_of_the_question"]
        require(win in (*SIDES,None) and verdicts.setdefault(group,win)==win,"inconsistent verdict")
        require(symbol(row["collator"])!=symbol(row["second"]),"same candidates")
        require(row["judged_letter"]==(row[win] if win else None),"verdict mismatch")
        if loc["asked"]:
            require(judge in SIDES and type(row["certainty"]) is int and 0<=row["certainty"]<=100,"bad vote")
            judgments[judge] += 1
        else:
            require(judge is None and row["certainty"] is None,"judgment on unasked row")
    require(judgments=={"second":32,"collator":6} and Counter(verdicts.values())=={"second":5,"collator":2,None:1},
            "vote totals do not reconcile")


def extract(doc,point,tier):
    if point["status"]!="located":
        return None
    if tier!="all" and point["axis"]!="both":
        return None
    if tier=="direct" and point["kind"]!="direct":
        return None
    region,j,i = point["target"]
    src = doc["lines"][region-1]
    require(src["id"]==region,"changed region")
    tex = spans(src["text"])[j-1]
    value = fnorm(tex)[i]
    require(LETTER.fullmatch(value) and "cancelled" not in point["flags"] and "doubt" not in point["flags"],
            "unusable location")
    return value


def choice(value,pair):
    if value is None:
        return "abstain"
    sides = [k for k in SIDES if value==pair[k]]
    return "both" if len(sides)==2 else sides[0] if sides else "third"


def complete(labels):
    if "abstain" in labels:
        return "abstain"
    return labels[0] if len(set(labels))==1 else "mixed"


def tally(c,labels,candidate):
    verdict = candidate["verdict_of_the_question"]
    judge = candidate["judge_for_the_row"]
    use = bool(candidate["asked"] and verdict and judge==verdict and candidate["certainty"]>=60)
    c.update(rows=1,places=len(labels),applied_rows=int(use))
    for unit,values in (("row",[complete(labels)]),("place",labels)):
        for v in values:
            c[f"{unit}_{v}"] += 1
            if v=="abstain":
                continue
            c[f"{unit}_located"] += 1
            if judge:
                c[f"{unit}_judge_match"] += int(v in (judge,"both"))
            if verdict:
                c[f"{unit}_verdict_available"] += 1
                c[f"{unit}_verdict_match"] += int(v in (verdict,"both"))
            if v in SIDES:
                c[f"{unit}_chooses_one"] += 1
                if verdict:
                    c[f"{unit}_decided_with_verdict"] += 1
                    c[f"{unit}_agrees_with_verdict"] += int(v==verdict)
            before = v in ("collator","both")
            after = v in (verdict,"both") if use else before
            c[f"{unit}_gain"] += int(after and not before)
            c[f"{unit}_loss"] += int(before and not after)


def compare(mapping,docs,table,tier,folded):
    report = {}
    for rid,loc in mapping["rows"].items():
        candidate = table["rows"][rid]
        norm = fold if folded else lambda s:s
        pair = {k:norm(symbol(candidate[k])) for k in SIDES}
        letters = [extract(docs[loc["page"]],s,tier) for s in loc["places"]]
        labels = [choice(None if v is None else norm(v),pair) for v in letters]
        groups = ["unasked"]
        if loc["asked"]:
            win = candidate["verdict_of_the_question"]
            groups = ["asked","group_"+loc["group"],"no_verdict" if not win else
                      "agrees" if win==candidate["judge_for_the_row"] else "dissents"]
        for group in groups:
            tally(report.setdefault(group,Counter()),labels,candidate)
    require((report["asked"]["rows"],report["asked"]["places"],report["unasked"]["places"])==(38,79,1),
            "lost a position")
    return report


def score(folder,path,candidates):
    mapping = pinned_map(folder,path)
    docs = {p:decode(verified(folder/(p+".json"),h)) for p,h in mapping["files"].items()}
    table = decode(verified(candidates,CANDIDATES))
    validate(table,mapping)
    results = {tier:{name:compare(mapping,docs,table,tier,folded)
                     for name,folded in (("exact",False),("folded",True))} for tier in TIERS}
    return dict(schema="gb1-h34-letters-v1",map_sha256=MAP,candidates_sha256=CANDIDATES,counts=results)


if __name__=="__main__":
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("dip","mapping","candidates","output"):
        ap.add_argument(key,type=Path)
    args = ap.parse_args()
    report = score(args.dip,args.mapping,args.candidates)
    with args.output.open("xb") as f:
        f.write(encode(report))
