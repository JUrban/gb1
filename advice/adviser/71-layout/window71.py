"""Private geometry queue and blind order proposals. Publish counts and commitments only."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import sys
import numpy as np

from geometry71 import HERE, ROOT, plain
from learn71 import features, fit, merge, samples
from score71 import lexical, material, tokens
from qwen71 import combine, local_rows
sys.path.insert(0,str(ROOT/"scripts"))
from qwen_local import encoded, save_new

DEMO = {24,26,40,42,51,62,87}
MODES = ("middle","full","shuffled")


def pin(raw):
    return hashlib.sha256(raw).hexdigest()


def lock(path,value):
    raw = encoded(value)+b"\n"
    if not path.exists():
        save_new(path,value)
    if path.read_bytes()!=raw:
        raise ValueError("Frozen experiment changed")
    return pin(raw)


def alternative(prob):
    n,m = prob.shape
    physical = plain(n,m)
    order = merge(prob)
    forced = order==physical
    if forced:
        changed = prob.copy()
        changed[-1,0] = prob.size+1
        order = merge(changed)
    assert order!=physical and sorted(order)==physical
    lower = []
    margin = 0.
    for side,i in order:
        if side:
            lower.append(i)
        else:
            margin += sum(2*float(prob[i,j])-1 for j in lower)
    return order,forced,margin


def proposals(model,e,n,m):
    x = features(e.profile,n,m,True)
    p = model.predict_proba(x)[:,1].reshape(n,m)
    return alternative(p)


def blocks(row):
    """Attach nonlexical tokens to the next word. Keep trailing ones with the last."""
    result = []
    buf = []
    for token in row:
        buf.append(token)
        if token.isalpha():
            result.append(buf)
            buf = []
    if result:
        result[-1].extend(buf)
        assert [x for b in result for x in b]==list(row)
    return result


def display(seq,path,ids):
    table = [blocks(row) for row in seq]
    return [[ids[s,j]," ".join(table[s][j])] for s,j in path]


def make_card(e,seq,flanks,model):
    words = [lexical(row) for row in seq]
    n,m = map(len,words)
    if not n or not m:
        return None
    original = plain(n,m)
    order,forced,margin = proposals(model,e,n,m)
    if [words[s][j] for s,j in order]==list(words[0]+words[1]):
        return None
    rng = random.Random("layout-71-"+e.tag)
    labels = rng.sample(range(100,999),n+m)
    ids = {x:"w"+str(label) for x,label in zip(original,labels,strict=True)}
    return dict(page=e.page,line=e.line,path=order,forced=forced,margin=margin,
                orders=[display(seq,p,ids) for p in (original,order)],
                left=" ".join(flanks[0]),right=" ".join(flanks[1]),flip=rng.randrange(2))


def select(cards):
    out,used = [],set()
    for c in sorted(cards,key=lambda x:(-x["margin"],x["page"],x["line"])):
        rows = {(c["page"],c["line"]+j) for j in (0,1)}
        if not rows & used:
            out.append(c)
            used.update(rows)
    out.sort(key=lambda c:(c["page"],c["line"]))
    assert len({c["page"] for c in out})>=2
    for i,c in enumerate(out):
        donor = next(x for x in out[i+1:]+out[:i] if x["page"]!=c["page"] and x["right"]!=c["right"])
        c["shuffled"] = donor["right"]
    return out


def view(c,mode,flip):
    assert mode in MODES and flip in (0,1)
    i = c["flip"]^flip
    data = {"X":c["orders"][i],"Y":c["orders"][1-i]}
    if mode!="middle":
        data["preceding"] = c["left"]
        data["following"] = c["right" if mode=="full" else "shuffled"]
    return data


def prepare(profiles,paths,dest):
    with np.load(profiles,allow_pickle=False) as data:
        all_rows = list(samples(data))
    overlap = [e for e in all_rows if e.profile is not None]
    assert len(overlap)==137
    queue = []
    train = [e for e in all_rows if e.page not in DEMO]
    fitted = {f:fit([e for e in train if e.fold!=f],True) for f in range(5)}
    for e in overlap:
        path,forced,_ = proposals(fitted[e.fold],e,e.n,e.m)
        queue.append(dict(page=e.page,upper=e.line,lower=e.line+1,
                          detector=plain(e.n,e.m),alternative=path,forced=forced))
    counts = dict(queue=len(queue),demo_in_queue=sum(q["page"] in DEMO for q in queue))
    counts["queue_sha256"] = lock(dest/"queue.json",queue)
    _,panel,refs = material()
    frozen = combine(panel,refs,local_rows(paths))
    from roster import projection
    pool = {k:r.final for k,r in frozen.items()}
    active = [e for e in overlap if e.page not in DEMO and e.readings]
    assert len(active)==27
    for p in sorted({e.page for e in active}):
        rows,_ = projection(paths[0]/"data",p)
        for row in rows:
            pool.setdefault((p,row["line"]),tokens(row.get("lm_text") or ""))
    count = Counter(eligible=len(active))
    cards = []
    for e in active:
        p,i = e.page,e.line
        flanks = (pool.get((p,i-1)),pool.get((p,i+2)))
        if not all(flanks):
            count["no_flank"] += 1
            continue
        seq = [frozen[p,i+j].final for j in (0,1)]
        c = make_card(e,seq,flanks,fitted[e.fold])
        if c:
            cards.append(c)
        else:
            count["empty_or_same"] += 1
    chosen = select(cards)
    count.update(used_elsewhere=len(cards)-len(chosen),retained=len(chosen),
                 forced=sum(c["forced"] for c in chosen),pages=len({c["page"] for c in chosen}))
    assert count["eligible"]==sum(count[k] for k in ("no_flank","empty_or_same","used_elsewhere","retained"))
    counts.update(count)
    counts["panel_sha256"] = lock(dest/"panel.json",chosen)
    return counts


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profiles",type=Path)
    cli.add_argument("dest",type=Path)
    cli.add_argument("paths",type=Path,nargs=3)
    args = cli.parse_args()
    print(json.dumps(prepare(args.profiles,[p.resolve() for p in args.paths],args.dest),
                     sort_keys=True,indent=2))
