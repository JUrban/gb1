"""Independently recount the crossover by request digest and check duration at each concurrency."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path


def check(ok):
    if not ok:
        raise ValueError("Inconsistent crossover")


def partition(length, intervals):
    """Count directly between successive endpoints, independent of the original event sweep."""
    check(type(length) is int and length>0)
    ends = {0,length}
    for a,b in intervals:
        check(type(a) is type(b) is int and 0<=a<b<=length)
        ends.update((a,b))
    ends = sorted(ends)
    times = Counter()
    for l,r in zip(ends,ends[1:]):
        times[sum(a<=l and b>=r for a,b in intervals)] += r-l
    check(sum(times.values())==length and sum(k*v for k,v in times.items())==sum(b-a for a,b in intervals))
    return times


def recount(rounds, reference):
    check(len(rounds)==32 and not reference.get("withheld") and
          reference["dual_rounds_with_overlap"]==16 and reference["failures"]==reference["retries"]==0)
    choices = defaultdict(dict)
    addresses, hashes = {}, {}
    wall, generated = Counter(), Counter()
    overlap = {"S":Counter(),"D":Counter()}
    for i,r in enumerate(rounds):
        block,slot = divmod(i,4)
        arm = ("SDDS" if block%2==0 else "DSSD")[slot]
        run = slot//2
        parts = []
        check(len(r["rows"])==len(r["intervals"])==16)
        for row,attempts in zip(r["rows"],r["intervals"]):
            check(len(attempts)==1 and row["ceiling"]==64 and row["condition"]=="image")
            a,b,h = attempts[0]
            check(h==row["call"]["sha256"] and row["answer"] in ("draft","rival","unsure"))
            addr = block,row["page"],row["row"],row["reverse"]
            check(type(addr[-1]) is bool and addresses.setdefault(h,addr)==addr and hashes.setdefault(addr,h)==h)
            check((arm,run) not in choices[h])
            choices[h][arm,run] = row["answer"]
            generated[arm] += row["call"]["usage"]["completion_tokens"]
            parts.append((a,b))
        use = partition(r["ns"],parts)
        check(max(use)==(1 if arm=="S" else 2))
        overlap[arm].update(use)
        wall[arm] += r["ns"]
    check(len(choices)==128 and all(len(c)==4 for c in choices.values()))
    places = {k[:3] for k in hashes}
    check(len({(p,i) for _,p,i in places})==len(places)==64)
    check(Counter(b for b,_,_ in places)==Counter({i:8 for i in range(8)}))
    summaries = {}
    shifts = {}
    for arm in "SD":
        shifts[arm] = Counter(addresses[h][0] for h,c in choices.items() if c[arm,0]!=c[arm,1])
        edits = [{k for k in places if all(choices[hashes[k+(rev,)]][arm,n]=="rival" for rev in (True,False))}
                 for n in (0,1)]
        ref = reference[arm]
        check([len(r) for r in edits]==ref["replacements"] and
              len(edits[0]^edits[1])==ref["different_edits"] and
              sum(shifts[arm].values())==ref["different"] and
              sum(k["generated"] for k in ref["calls"])==generated[arm] and
              round(wall[arm]/1e9,3)==reference["seconds"][arm])
        check([shifts[arm][j] for j in range(8)]==[b[arm] for b in reference["blocks"]])
        summaries[arm] = dict(round_ns=wall[arm], outstanding_ns=[overlap[arm][i] for i in range(3)],
                              double_percent=round(100*overlap[arm][2]/wall[arm],3),
                              output_tokens=generated[arm], tokens_per_s=round(1e9*generated[arm]/wall[arm],3))
    wins = sum(shifts["S"][j]<shifts["D"][j] for j in range(8))
    passed = sum(shifts["S"].values())<=6 and sum(shifts["D"].values())>=16 and wins>=6 and 2*wall["S"]<=5*wall["D"]
    check(wins==reference["single_wins"] and passed is reference["qualified"])
    return summaries


def audit(folder):
    pins = (folder/"answers.sha256").read_text().splitlines()
    frozen = (folder/"frozen.json").read_bytes()
    seal = (folder/"seal.json").read_bytes()
    check([p.split()[0] for p in pins]==[sha256(v).hexdigest() for v in (frozen,seal)])
    check(json.loads(seal)["frozen.json"]==sha256(frozen).hexdigest())
    main = (folder/"counts.json").read_bytes()
    check(main==(folder/"again.json").read_bytes())
    return recount(json.loads(frozen),json.loads(main))


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("folder",type=Path)
    print(json.dumps(audit(cli.parse_args().folder),indent=2,sort_keys=True))
