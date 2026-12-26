"""Leave both spellings and the query page out of each production estimate."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image

from items import check, digest, pictures

INDEX = "3b173c61e38926f987164f62cadda2b11866b16169efbab09e6eb5236484d955"
RESERVED = {25,45,64,85,91,113}
PATTERN = re.compile(r"Hs973-212_p(\d{3})_l\d+_w\d+\.png")


def gallery(folder):
    raw = (folder/"index.json").read_bytes()
    check(digest(raw)==INDEX,"different gallery")
    result = {}
    seen = set()
    for word,paths in json.loads(raw).items():
        result[word] = []
        for f in paths:
            m = PATTERN.fullmatch(f)
            check(m and int(m[1]) not in RESERVED and f not in seen and not (folder/f).is_symlink())
            result[word].append((int(m[1]),folder/f))
            seen.add(f)
    check(len(seen)==2269 and len(result)==1166)
    return result


def profile(im):
    """Fixed 12-by-8 density grid on each 40% outer edge of the trimmed word."""
    check(im.height==96)
    a = np.asarray(im)
    mask = a>80
    y,x = np.nonzero(mask)
    if not len(x):
        return np.zeros((2,96))
    rect = im.crop((x.min(),y.min(),x.max()+1,y.max()+1))
    grid = np.asarray(rect.resize((20,12),Image.Resampling.BOX),float)/255
    return np.stack((grid[:,-8:].ravel(),grid[:,:8].ravel()))


def centres(samples,pairs,omit,page):
    available = {}
    for pair in pairs:
        if set(pair).intersection(omit):
            continue
        means = []
        for w in pair:
            eligible = [v for p,v in samples[w] if p!=page]
            if not eligible:
                break
            means.append(np.mean(eligible,axis=0))
        if len(means)==2:
            available[pair] = means
    if len(available)<2:
        return None
    return np.mean(list(available.values()),axis=0)


def vote(x,mu):
    scores = ((mu-x)**2).mean(axis=-1)
    return np.sign(scores[0]-scores[1])


def experiment(samples,ending):
    pairs = sorted((w,w+ending) for w in samples if len(w)>=3 and w+ending in samples)
    counts = Counter(pairs=len(pairs))
    rows = []
    for pair in pairs:
        cached = {}
        for label,w in enumerate(pair):
            for p,x in samples[w]:
                counts["queries"] += 1
                if p not in cached:
                    cached[p] = centres(samples,pairs,pair,p)
                mu = cached[p]
                if mu is None:
                    counts["no_training"] += 1
                    continue
                votes = {"shared":vote(x,mu)}
                other = [[v for q,v in samples[k] if q!=p] for k in pair]
                if other[0]:
                    base = np.mean(other[0],axis=0)
                    votes["transfer"] = vote(x,np.stack((base,base+(mu[1]-mu[0]))))
                if all(other):
                    votes["both"] = vote(x,np.stack([np.mean(v,axis=0) for v in other]))
                rows.append((pair,label,votes))
    result = dict(panel=dict(counts))
    for model,on,key in (("shared","shared","shared"),("transfer","transfer","transfer"),
                         ("transfer","both","transfer_common"),("both","both","both")):
        values = {}
        for pair,label,votes in rows:
            if on in votes:
                values.setdefault(pair,[[],[]])[label].append(votes[model]*(2*label-1))
        complete = [arms for arms in values.values() if all(arms)]
        n = sum(len(side) for arms in complete for side in arms)
        report = dict(pairs=len(complete),queries=n,dropped=counts["queries"]-n)
        if complete:
            rates = np.stack([np.mean([np.mean(side,axis=0) for side in arms],axis=0)/2+.5
                              for arms in complete])
            ties = sum((np.array(side)==0).sum(axis=0) for arms in complete for side in arms)
            for i,edge in enumerate(("right","left")):
                report[edge] = dict(mean=round(float(rates[:,i].mean()),6),ties=int(ties[i]),
                                    above_half=int((rates[:,i]>.5).sum()),
                                    below_half=int((rates[:,i]<.5).sum()))
        result[key] = report
    return result


def evaluate(folder):
    g = gallery(folder)
    samples,manifest = {},[]
    for w in sorted(g):
        samples[w] = []
        for page,path in g[w]:
            raw = path.read_bytes()
            manifest.append(path.name+" "+digest(raw)+"\n")
            samples[w].append((page,profile(pictures(raw))))
    return dict(schema="h39-edges-v1",gallery=INDEX,images=digest("".join(manifest).encode()),
                counts={e:experiment(samples,e) for e in "sner"})


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("gallery",type=Path)
    opt = cli.parse_args()
    print(json.dumps(evaluate(opt.gallery),sort_keys=True,indent=2))
