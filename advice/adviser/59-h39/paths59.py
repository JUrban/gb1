"""Anonymous H39 alignment sensitivity. Never read a side key or print a packet."""
import argparse
from collections import Counter
import json
from pathlib import Path

from occurrence import (ROOT, IDS, PANEL, MARK, C, alice, check, corroboration,
                        decide, digest, index, load_votes, locate, original,
                        position, prepare)


def distances(seq, dec):
    """Cost against each prefix of dec."""
    old = list(range(len(dec)+1))
    for i, x in enumerate(seq, 1):
        row = [i]
        for j, y in enumerate(dec, 1):
            row.append(min(row[-1]+1, old[j]+1, old[j-1]+(x!=y)))
        old = row
    return old


def targets(seq, dec, g):
    """All optimal assignments to seq[g]. None denotes deletion."""
    check(0 <= g < len(seq))
    left = distances(seq[:g], dec)
    right = distances(seq[g+1:][::-1], dec[::-1])[::-1]
    # Every edit path consumes the target exactly once, either alone
    # at a boundary of dec or in a pair with a word in dec.
    costs = {None: min(a+1+b for a,b in zip(left,right,strict=True))}
    costs.update({j:left[j]+(seq[g]!=word)+right[j+1] for j,word in enumerate(dec)})
    best = min(costs.values())
    return {j for j,cost in costs.items() if cost==best}


def compare(row, pair, decoded):
    left, mark, right = row.partition(MARK)
    check(mark and MARK not in right)
    left, right, dec = map(alice.words,(left,right,decoded))
    opts, picks = [], []
    for spelling in pair:
        seq = left + [alice.norm(spelling)] + right
        at = alice.link(seq, dec, len(left))
        possible = targets(seq, dec, len(left))
        check(at in possible)
        opts.append(possible)
        picks.append(at)
    j = picks[0] if picks[0]==picks[1] else None
    if j is None:
        return "unresolved", None
    matched = [s for s,w in zip("AB",pair) if alice.norm(w)==dec[j]]
    check(len(matched)<=1)
    alternatives = set.union(*opts) - {j}
    if not alternatives:
        kind = "forced"
    elif None in alternatives:
        kind = "can_drop"
    elif all(dec[k]==dec[j] for k in alternatives):
        kind = "same_spelling"
    else:
        kind = "other_word"
    return kind, matched[0] if matched else "other"


def check_report(report):
    public = json.loads((ROOT/"annotations/ms1927/exchange_h39/upstream_q4.json").read_bytes())
    original_counts = public["all | at the place"]
    c = report["original"]
    check(c["unresolved"]==original_counts["place unresolved"])
    check(c["other"]==original_counts["place resolved: the decoded word there is neither word"])
    check(c["candidate"]==sum(n for k,n in original_counts.items() if k.endswith(": at the place")))
    for arm in ("german","ink"):
        block = public[f"all | q4_{arm} | by the word at the place"]
        for side in ("candidate","other"):
            expected = sum(n for k,n in block.items() if ("is neither:" in k)==(side=="other")
                           and not k.endswith("no side"))
            check(c[arm+"_"+side]==expected)
    earlier = json.loads(Path(__file__).with_name("occurrence.json").read_bytes())
    old = earlier["P"]["all_decoded"]
    check(c["masked"]==old["forced_one"]+old["forced_both"])
    check(c["unique"]==129 and c["tie"]==4)
    # Pooled public totals, never reconstruct individual chain/draft labels.
    german = public["all | q4_german | by the word at the place"]
    def outside(side):
        return sum(n for k,n in german.items() if "is the chain's:" not in k and k.endswith("chose "+side))
    check((outside("chain"),outside("draft"))==(33,2))
    bounds = {}
    for mode in ("forced","unique_forced"):
        sub = report[mode]
        losses = sum(c["german_"+k]-sub["german_"+k] for k in ("candidate","other"))
        bounds[mode] = dict(lost_german_decisions=losses,
                            outside_chain_min=max(0,outside("chain")-losses),
                            outside_draft_max=outside("draft"))
    return bounds


def evaluate(root, base, work):
    items,masks,_ = prepare(work/"packet.tar",PANEL)
    placed = locate(items,index(base))
    check(set(placed)==set(IDS))
    rows = original(root,work,placed)
    votes = {}
    for arm in ("german","ink"):
        name = "q4_"+arm
        report = json.loads((ROOT/"annotations/ms1927/exchange_h39/adviser"/(name+".json")).read_bytes())
        raw = (work/"returns"/arm/(name+".tsv")).read_bytes()
        check(digest(raw)==report["tsvs"][name]["sha256"])
        votes[arm] = load_votes(work/"returns",arm)
    result = {k:Counter() for k in ("original","forced","unique_forced")}
    ties = Counter()
    for uid,it in items.items():
        s = placed[uid]
        ls,r = rows[s.page],s.line
        if not alice.located(it.text,ls,r):
            continue
        row = corroboration(it.text,ls,r)
        check(row in ("unique","tie"))
        decoded = ls[r]["lm_text"]
        item = dict(row=it.text, A=it.pair[0], B=it.pair[1])
        ref = alice.position(item,ls,r)
        kind,at = compare(it.text,it.pair,decoded)
        check((ref is None)==(at is None))
        if ref is not None:
            check({s for s in "AB" if ref[s]=="at the place"}==({at} if at in ("A","B") else set()))
        tokens = C.project(decoded,False).words
        masked = decide(position(masks[uid],tokens)[0],it.pair,tokens)
        present = alice.upstream(item,ls,r)
        masked_hit = masked in ("A","B") and present[masked]=="decoded row"
        token = "unresolved" if at is None else "other" if at=="other" else "candidate"
        ties[kind+"_"+token] += 1
        for mode, counts in result.items():
            label = token if mode=="original" or kind=="forced" and (mode=="forced" or row=="unique") else "unresolved"
            counts.update([label,row])
            counts["masked"] += int(masked_hit)
            counts["both_same_candidate"] += int(masked_hit and label=="candidate" and masked==at)
            if label!="unresolved":
                for arm,table in votes.items():
                    counts[arm+"_"+label] += int(table[uid] in ("A","B"))
    bounds = check_report(result)
    return dict(counts=result, ties=ties, conservative=bounds)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("paths",type=Path,nargs=3)
    print(json.dumps(evaluate(*cli.parse_args().paths),sort_keys=True,indent=2))
