"""Match spelling changes before comparing Bernays's actual ink with predicted sign collisions."""
import argparse
from collections import defaultdict
from itertools import combinations, product
import json
from os.path import commonprefix
from pathlib import Path

import numpy as np

from items import check, digest, ending, pictures
from production import gallery, profile, INDEX
from signs import encoder, forms, relation, SHARED

IMAGES = "012583b30bffbc08ddc076a54aa44d0a5e471c835dfcf5f9ae2d8333dd16710e"
METRICS = ("right","left","difference")


def key(x,y):
    a,b = sorted((x,y),key=lambda w:(len(w),w))
    n = len(commonprefix([a,b]))
    return n,(a[n:],b[n:])


def candidates(words,b1):
    signs = {w:forms(b1,w) for w in words}
    choices = defaultdict(lambda:[[],[]])
    for a,b in combinations(sorted(words),2):
        if not ending(a,b):
            continue
        kind = relation(signs[a],signs[b])
        if kind!="outside":
            choices[key(a,b)][int(kind in SHARED)].append(((a,b),kind))
    return {k:v for k,v in choices.items() if all(v)}


def load(g):
    manifest = []
    features = defaultdict(lambda:defaultdict(list))
    for w in sorted(g):
        for page,path in g[w]:
            raw = path.read_bytes()
            manifest.append(path.name+" "+digest(raw)+"\n")
            features[w][page].append(profile(pictures(raw)))
    check(digest("".join(manifest).encode())==IMAGES)
    return features


def distances(left,right):
    out = {}
    for p,xs in left.items():
        for q,ys in right.items():
            if p==q:
                continue
            d = np.array([np.mean((x-y)**2,axis=1) for x,y in product(xs,ys)])
            r,l = d.mean(axis=0)
            out[p,q] = np.array([r,l,r-l])
    return out


def means(dists,omit=None):
    out = {}
    for pair,pages in dists.items():
        vals = [v for k,v in pages.items() if omit not in k]
        if vals:
            out[pair] = np.mean(vals,axis=0)
    return out


def scores(rows):
    a = np.array(rows)
    return {k:round(float(v),6) for k,v in zip(METRICS,a.mean(axis=0),strict=True)}


def comparison(groups,mu,both_only=False):
    strata,by_tail = [],defaultdict(list)
    used = [set(),set()]
    n = 0
    for (_,suffix),(distinct,shared) in groups.items():
        values = []
        for (u,_),(v,kind) in product(distinct,shared):
            if (both_only and kind!="both_drop") or set(u)&set(v) or u not in mu or v not in mu:
                continue
            used[0].add(u)
            used[1].add(v)
            values.append(.5+.5*np.sign(mu[u]-mu[v]))
        if values:
            n += len(values)
            strata.append(np.mean(values,axis=0))
            by_tail[suffix].append(strata[-1])
    if not strata:
        return None
    return dict(strata=len(strata),tails=len(by_tail),comparisons=n,
                distinct=len(used[0]),shared=len(used[1]),primary=scores(strata),
                tail_weight=scores([np.mean(v,axis=0) for v in by_tail.values()]),
                majority={k:dict(above=int((v>.5).sum()),below=int((v<.5).sum()))
                          for k,v in zip(METRICS,np.array(strata).T,strict=True)})


def evaluate(gallery_dir,data):
    g = gallery(gallery_dir)
    groups = candidates(g,encoder(data))
    check(len(groups)==45 and [sum(len(t[i]) for t in groups.values()) for i in (0,1)]==[86,115])
    features = load(g)
    dists = {p:distances(features[p[0]],features[p[1]])
             for choices in groups.values() for side in choices for p,_ in side}
    pages = sorted({p for lot in features.values() for p in lot})
    all_mu = means(dists)
    records = [comparison(groups,means(dists,p)) for p in pages]
    return dict(gallery=INDEX,images=IMAGES,pages=len(pages),without_cross_page=len(dists)-len(all_mu),
                all=comparison(groups,all_mu),both_drop=comparison(groups,all_mu,True),
                leave_page={k:[f(r["primary"][k] for r in records) for f in (min,max)] for k in METRICS},
                strata_range=[f(r["strata"] for r in records) for f in (min,max)])


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("gallery_dir",type=Path)
    cli.add_argument("data",type=Path)
    print(json.dumps(evaluate(**vars(cli.parse_args())),sort_keys=True,indent=2))
