"""Private visual controls. No model replies, old answers, or evaluation key."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import re
import sys

import cv2
import numpy as np
import torch

from items import check, digest, encode, pictures, prepare
from physical import index, locate, verified
from production import gallery
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"44-local-qwen"))
from transfer import MODEL, PINS
from autoalign import load_model, line_logprobs
from htr.charset import normalize, encode as units
from qwen_local import save_new, decode

cv2.setNumThreads(1)
torch.set_num_threads(1)


def optical(models):
    check(os.environ.get("GB_NO_1927")=="1")
    for name in ("args.json","last.pt"):
        verified(models/MODEL/name,PINS[MODEL+"/"+name])
    check(decode((models/MODEL/"args.json").read_bytes())["synth_no_1927"] is True)
    return load_model(str(models/MODEL/"last.pt"),"cpu")


def region(mask):
    words = mask.split()
    check(words.count("[HERE]")==1)
    # Position informed by visible neighbours, independent of both candidate lengths.
    mass = [4 if w in ("[HERE]","[...]") else min(10,len(w)) for w in words]
    at = words.index("[HERE]")
    return (sum(mass[:at])+2)/sum(mass)


def templates(word,g):
    key = re.sub("[^a-zäöüß]","",word.lower())
    return [p for _,p in g.get(key,[])][:3]


def smooth(im):
    return cv2.GaussianBlur(np.asarray(im,dtype=np.float32)/255,(7,7),1.5)


def match(line,t,centre):
    """Normalized correlation inside the same window, allowing scale and baseline changes."""
    h,w = line.shape
    check(h==96 and t.shape[0]==96 and 0<=centre<=1)
    r = max(90,int(round(.12*w)))
    best = -1.
    for scale in (.8,1.,1.2):
        width = max(1,round(scale*t.shape[1]))
        left = max(0,int(centre*w-r-width/2))
        right = min(w,int(centre*w+r+width/2)+1)
        if right-left<width:
            continue
        template = cv2.resize(t,(width,96),interpolation=cv2.INTER_LINEAR)
        target = np.pad(line[:,left:right],((12,12),(0,0)))
        val = float(cv2.matchTemplate(target,template,cv2.TM_CCORR_NORMED).max())
        best = max(best,val)
    return best if best>=0 else None


def gallery_score(line,cuts,centre):
    n = min(map(len,cuts))
    if n==0:
        return None
    values = [[match(line,t,centre) for t in items[:n]] for items in cuts]
    if any(v is None for side in values for v in side):
        return None
    return sum(values[0])/n-sum(values[1])/n


def text_pair(mask,pair):
    check(mask.count("[HERE]")==1)
    clean = re.sub(r"\$[^$]*\$","¤",mask.replace("[...]"," "))
    return [units(normalize(clean.replace("[HERE]",s))) for s in pair]


def ctc_score(lp,labels):
    losses = []
    for lab in labels:
        if not lab or not all(i>0 for i in lab):
            return None
        loss = torch.nn.functional.ctc_loss(lp[:,None,:],torch.tensor(lab),
            torch.tensor([len(lp)]),torch.tensor([len(lab)]),reduction="none")
        if not torch.isfinite(loss).all():
            return None
        losses.append(float(loss[0]))
    return losses[1]-losses[0]


def margins(real,shifted):
    return dict(observed=real,shifted=shifted,adjusted=None if real is None or shifted is None else real-shifted)


def compare(records,masked,placed,sources,model,g,jobs):
    strips = sorted(set(placed.values()),key=lambda s:(s.page,s.line))
    check(len(strips)>1,"insufficient distinct lines")
    shifted = dict(zip(strips,strips[1:]+strips[:1]))
    def im(s):
        x = smooth(s.pixels())
        lp, = line_logprobs(model,[str(s.path)],dev="cpu",bs=1)
        verified(s.path,s.pin)
        check(torch.isfinite(lp).all())
        return x,lp
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        data = dict(zip(strips,pool.map(im,strips)))
    files = sorted({f for v in records.values() for word in v.pair for f in templates(word,g)})
    raw = {f:f.read_bytes() for f in files}
    chips = {f:smooth(pictures(b)) for f,b in raw.items()}
    sources["gallery"] = digest(encode([(f.name,digest(b)) for f,b in raw.items()]))
    sources["frames"] = digest(encode([(s.pin,digest(data[s][1].numpy().tobytes())) for s in strips]))
    def one(uid):
        result = {}
        if uid not in placed or not masked[uid]:
            return result
        r = records[uid]
        m = masked[uid]
        use = [placed[uid],shifted[placed[uid]]]
        x = region(m)
        cuts = [[chips[p] for p in templates(word,g)] for word in r.pair]
        labels = text_pair(m,r.pair)
        result["template"] = margins(*(gallery_score(data[s][0],cuts,x) for s in use))
        result["ctc"] = margins(*(ctc_score(data[s][1],labels) for s in use))
        return result
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        return dict(zip(records,pool.map(one,records)))


def run(archive,pin,base,models,expert,out,jobs):
    records,masked,info = prepare(archive,pin)
    placed = locate(records,index(base))
    print("Roster",dict(info),"identified",len(placed),"distinct",len(set(placed.values())),flush=True)
    sources = dict(archive=pin,weights=PINS[MODEL+"/last.pt"],
                   code={p.name:digest(p.read_bytes()) for p in (Path(__file__),HERE/"items.py",
                                                           HERE/"production.py",HERE/"physical.py")})
    scores = compare(records,masked,placed,sources,optical(models),gallery(expert),jobs)
    value = dict(schema="h39-visual-v1",sources=sources,scores=scores)
    check(len(scores)==135)
    if not out.exists():
        save_new(out,value)
    raw = out.read_bytes()
    check(decode(raw)==value)
    print("Coverage",dict(Counter(k for row in scores.values() for k,v in row.items()
                                  if v["observed"] is not None)),"digest",digest(raw))


if __name__=="__main__":
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive",type=Path)
    cli.add_argument("pin")
    for name in ("base","models","expert","out"):
        cli.add_argument(name,type=Path)
    cli.add_argument("--jobs",type=int,default=6)
    args = cli.parse_args()
    check(1<=args.jobs<=12)
    run(**vars(args))
