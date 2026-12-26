"""Cross-check sign and row rotation sensitivity on held-out A1. No reader calls."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import json
import numpy as np

from optical68 import ctc, encode, infer, sequences, sign
from panel68 import contests, load, sites, vote


def forward(lp, target):
    """Sum paths in a blank-expanded state space, including optional blank skips."""
    states = np.zeros(2*len(target)+1, dtype=int)
    states[1::2] = target
    skip = np.zeros(len(states),dtype=bool)
    skip[2:] = (states[2:]!=0) & (states[2:]!=states[:-2])
    a = np.full(len(states),-np.inf)
    a[0] = 0
    for frame in lp:
        b = a.copy()
        b[1:] = np.logaddexp(b[1:],a[:-1])
        b[2:] = np.logaddexp(b[2:],np.where(skip[2:],a[:-2],-np.inf))
        a = b + frame[states]
    return np.logaddexp(a[-1],a[-2])


def check(lp, pair):
    v = ctc(lp,pair)
    labels = [encode(s.replace("$","¤")) for s in pair]
    if labels[0]==labels[1] or not all(labels):
        assert v is None
        return "no_side"
    a,b = [forward(lp.numpy().astype(float),t) for t in labels]
    if not np.isfinite(a) or not np.isfinite(b):
        assert v is None
        return "no_side"
    assert abs((a-b)-v)<1e-7 and sign(v)==sign(a-b)
    return sign(a-b)


def stable(a,b):
    return a if a==b else "no_side"


def confirm(samples,frames,refs=None):
    rows = defaultdict(list)
    for r,s in samples:
        rows[r.address].append(s)
    pages = defaultdict(Counter)
    count = Counter()
    for r,s in samples:
        a,b = sequences(s,rows[r.address])
        real = stable(check(frames[r.address],a),check(frames[r.address],b))
        count["checked"] += 1
        if refs is None:
            count[real] += 1
            if vote(s,r.first)==vote(s,r.text)=="a":
                count["inherited_"+real] += 1
            continue
        key = vote(s,refs[r.address])
        final = vote(s,r.final)
        if key not in ("a","b","other"):
            count["unplaced"] += 1
            continue
        page = pages[r.page]
        page["net"] += int(final==key and key!="other")-int(real==key)
        if key=="other":
            count["neither_offered"] += 1
            continue
        count["offered"] += 1
        count["actual_right"] += int(real==key)
        count["final_right_among_offered"] += int(final==key)
        count["shorter_right"] += int(len(s.pair[0 if key=="a" else 1])<len(s.pair[1 if key=="a" else 0]))
        count["equal_length"] += int(len(s.pair[0])==len(s.pair[1]))
        votes = Counter()
        for k in rows:
            if k!=r.address and k[0]==r.fold:
                v = stable(sign(ctc(frames[k],a)),sign(ctc(frames[k],b)))
                votes[v] += 1
        assert sum(votes.values())>0
        count["mean_wrong_row_right"] += votes[key]/sum(votes.values())
        count["mean_wrong_row_abstain"] += votes["no_side"]/sum(votes.values())
    if pages:
        net = sum(p["net"] for p in pages.values())
        diffs = [net-p["net"] for p in pages.values()]
        count.update(pages=len(pages),net_final=net,omit_page_min=min(diffs),omit_page_max=max(diffs))
    return {k:round(v,6) for k,v in count.items()}


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("models",type=Path)
    cli.add_argument("lines",type=Path)
    args = cli.parse_args()
    rows,refs = load()
    panel = contests(rows)
    errors = [(r,s) for r in rows for s in sites(r.final,refs[r.address])]
    frames,meta = infer({r.address for r,_ in panel+errors},args.models,args.lines)
    print(json.dumps(dict(inputs=meta,disputes=confirm(panel,frames,refs),
                          errors=confirm(errors,frames)),indent=2,sort_keys=True))
