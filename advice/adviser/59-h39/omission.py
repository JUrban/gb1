"""Evaluate the optional-ending prediction on the same held-out pairs as production.py."""
import argparse
import json
from pathlib import Path

import numpy as np

from items import check, digest, pictures
from production import gallery, INDEX


def shape(im):
    a = np.asarray(im)>80
    y,x = np.nonzero(a)
    if not len(x):
        return np.zeros((2,4))
    a = a[y.min():y.max()+1,x.min():x.max()+1]
    n = (a.shape[1]+3)//4
    def edge(b):
        rows = np.flatnonzero(b.any(axis=1))
        span = int(rows[-1]-rows[0]+1) if len(rows) else 0
        runs = b[0].sum()+(b[1:] & ~b[:-1]).sum()
        return [b.sum()/a.sum(),span/a.shape[0],b.mean()/a.mean(),runs/n]
    return np.array([edge(a[:,-n:]),edge(a[:,:n])])


def data(samples,pairs,omit,page):
    """Equal mass per other pair. Each side is normalized independently within the pair."""
    groups = []
    for pair in pairs:
        if set(pair).intersection(omit):
            continue
        arms = [[x for p,x in samples[w] if p!=page] for w in pair]
        if all(arms):
            groups.append(arms)
    check(len(groups)>=2)
    for side in (0,1):
        a,b = [],[]
        for group in groups:
            a.extend(group[side])
            b.extend([1/(len(groups)*len(group[side]))]*len(group[side]))
        yield np.array(a),np.array(b)[:,None,None]


def log_ratio(x,shift):
    return ((x-.5*shift)*shift).sum(axis=-1)


def fit(base,extended):
    b,v = base
    e,w = extended
    check(np.allclose(v.sum(),1) and np.allclose(w.sum(),1))
    mean = (v*b).sum(axis=0)
    sigma = np.sqrt(np.maximum(1e-4,(v*(b-mean)**2).sum(axis=0)))
    z = (e-mean)/sigma
    fixed = (w*z).sum(axis=0)
    shift = fixed.copy()
    p = np.full(fixed.shape[0],.75)
    for _ in range(50):
        likelihood = log_ratio(z,shift)+np.log(p)-np.log1p(-p)
        weights = w*np.exp(-np.logaddexp(0,-likelihood))[:,:,None]
        mass = weights.sum(axis=0)
        shift = (weights*z).sum(axis=0)/np.maximum(mass,1e-20)
        p = np.clip(mass[:,0],.05,.95)
    return mean,sigma,fixed,shift,p


def predict(model,x):
    mu,sd,fixed,shift,p = model
    z = (x-mu)/sd
    fixed_log = log_ratio(z,fixed)
    optional = np.logaddexp(np.log1p(-p),np.log(p)+log_ratio(z,shift))
    return np.stack((fixed_log,optional),axis=1)


def scores(logodds,label):
    signed = (2*label-1)*logodds
    loss = np.logaddexp(0,-signed)
    hit = (np.sign(signed)+1)/2
    brier = np.exp(-2*np.logaddexp(0,signed))
    confidence = np.exp(-np.logaddexp(0,-np.abs(logodds)))
    return np.stack([loss,hit,brier,confidence],axis=-1)


def collapse(a):
    mean = a.mean(axis=0)
    out = {}
    for i,edge in enumerate(("right","left")):
        result = {}
        for j,name in enumerate(("fixed","optional")):
            loss,acc,brier,conf = mean[i,j]
            result[name] = {k:round(float(v),6) for k,v in dict(loss=loss,accuracy=acc,
                            brier=brier,confidence=conf,confidence_gap=conf-acc).items()}
        delta = a[:,i,1,0]-a[:,i,0,0]
        result.update(improved=int((delta<0).sum()),worsened=int((delta>0).sum()))
        out[edge] = result
    return out


def evaluate(folder,trainer=fit,scorer=predict):
    g = gallery(folder)
    samples,manifest = {},[]
    for w in sorted(g):
        samples[w] = []
        for page,path in g[w]:
            raw = path.read_bytes()
            manifest.append(path.name+" "+digest(raw)+"\n")
            samples[w].append((page,shape(pictures(raw))))
    pin = digest("".join(manifest).encode())
    earlier = json.loads(Path(__file__).with_name("edges.json").read_bytes())
    check(pin==earlier["images"] and earlier["gallery"]==INDEX)
    table,averages = {},[]
    for ending in "sner":
        pairs = sorted((w,w+ending) for w in samples if len(w)>=3 and w+ending in samples)
        result = []
        n = 0
        for pair in pairs:
            means = []
            cache = {}
            for side,w in enumerate(pair):
                rows = []
                for p,x in samples[w]:
                    if p not in cache:
                        cache[p] = trainer(*data(samples,pairs,pair,p))
                    rows.append(scores(scorer(cache[p],x),side))
                    n += 1
                means.append(np.mean(rows,axis=0))
            result.append(np.mean(means,axis=0))
        check(dict(pairs=len(pairs),queries=n)==earlier["counts"][ending]["panel"])
        values = np.stack(result)
        averages.append(values.mean(axis=0))
        table[ending] = dict(pairs=len(pairs),queries=n,**collapse(values))
    return dict(schema="h39-optional-v1",images=pin,counts=table,by_ending=collapse(np.stack(averages)))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("gallery",type=Path)
    opt = cli.parse_args()
    print(json.dumps(evaluate(opt.gallery),sort_keys=True,allow_nan=False,indent=2))
