"""Find handwritten examples for a line using full-line CTC for every proposed placement.

Readers use only blind pilot packets, existing gallery labels and grayscale rows.
The evaluator lives in a separate module. No inference server or label files needed.
"""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import math
import os
from pathlib import Path
import re
import string
import time

import cv2
import torch

from roster import check, digest, decode, save_new, FIRST, RESERVED, roster
from reader_ledger import receipt, verify
from local_pass import Client, identity, ink, look
from htr.charset import normalize, encode, STOI, signs_on, vocab_size
from htr.read_pages import model_heldout
from autoalign import load_model, line_logprobs

WEIGHTS = (
    "5cc87c9e764bbfca4a87287ade6f49985b20268210c8b59e5bc6f3aa5415f3f5",
    "fab61b5fa956e0e9e50145174261461546c2761866f80ebeef0ee4f4e490cbad",
    "1879f7e513fbef92da01df1e46d3e1266e2a38b235d31684ed60a1763b56ee08",
)
EDGE = string.punctuation+"„“”‚‘’«»…–—"
WORD = re.compile(r"[a-zäöü]+")
SLOT = re.compile(r"([^a-zäöü0-9¤]*)([a-zäöü]+)([^a-zäöü0-9¤]*)")
MODE = "a1-gallery-search-v1"


def words(s):
    return {t for v in s.lower().replace("ß","ss").split() if WORD.fullmatch(t:=v.strip(EDGE))}


def vocabulary(page,p):
    import qwen_text
    blocks = qwen_text.page_rows(page,p)
    seen = set()
    for block in blocks.values():
        for line in block.splitlines()[1:]:
            m = re.fullmatch(r"\s+(raw|first|alt\s+\d+)\s*:\s*(.*)",line)
            check(m is not None)
            seen.update(words(m[2]))
    return seen


def slots(text):
    """Triples of editable token interval, fixed left and right character strings."""
    seq = normalize(text).split()
    side = lambda tokens:" ".join(tokens)
    for i,token in enumerate(seq):
        a = SLOT.fullmatch(token)
        if not a:
            continue
        left = (side(seq[:i])+" " if i else "")+a[1]
        for j in (i+1,i+2):
            if j>len(seq):
                continue
            b = SLOT.fullmatch(seq[j-1])
            if not b or (j>i+1 and (a[3] or b[1])):
                continue
            right = b[3]+(" "+side(seq[j:]) if j<len(seq) else "")
            yield (i,j),left,right
    for i in range(len(seq)+1):
        left = side(seq[:i])+" " if i else ""
        right = " "+side(seq[i:]) if i<len(seq) else ""
        yield (i,i),left,right


def candidate_matrix(labels):
    values = [encode(word) for word in labels]
    lengths = torch.tensor([len(v) for v in values],dtype=torch.long)
    index = torch.arange(len(labels))
    matrix = torch.zeros((len(labels),int(lengths.max())),dtype=torch.long)
    for i,value in enumerate(values):
        matrix[i,:len(value)] = torch.as_tensor(value)
    return matrix,lengths,index


def score(lp,table,before,after,batch=192):
    """Assemble complete targets including internal spaces and the exact punctuation."""
    matrix,lengths,idx = table
    n = len(idx)
    left,right = [STOI[c] for c in before],[STOI[c] for c in after]
    labels = torch.zeros((n,len(left)+matrix.shape[1]+len(right)),dtype=torch.long)
    if left:
        labels[:,:len(left)] = torch.as_tensor(left)
    labels[:,len(left):len(left)+matrix.shape[1]] = matrix
    for j,c in enumerate(right):
        labels[idx,len(left)+lengths+j] = c
    sizes = lengths+len(left)+len(right)
    all_scores = []
    for pos in range(0,n,batch):
        target = labels[pos:pos+batch]
        src = lp[:,None,:].expand(-1,len(target),-1)
        loss = torch.nn.functional.ctc_loss(src,target,torch.full((len(target),),len(lp)),
                                           sizes[pos:pos+batch],reduction="none",zero_infinity=False)
        all_scores.append(-loss)
    return torch.cat(all_scores)


@torch.no_grad()
def rank(lp,text,eligible,limit=30):
    """Keep distinct labels, each with its single best location. No key or fixed boundaries."""
    check(lp.device.type=="cpu" and lp.ndim==2 and lp.shape[1]==vocab_size()==60 and not signs_on())
    check(not torch.isnan(lp).any() and not torch.isposinf(lp).any())
    labels = sorted(set(eligible)-words(text))
    if not labels or len(lp)==0:
        return []
    check(all(WORD.fullmatch(w) and len(encode(w))==len(w) for w in labels))
    lp = lp.double()
    table = candidate_matrix(labels)
    variants = list(slots(text))
    matrix = torch.stack([score(lp,table,b,a) for _,b,a in variants])
    check(not torch.isnan(matrix).any())
    scores,indices = matrix.max(dim=0)
    order = sorted(range(len(labels)),key=lambda i:-scores[i].item())
    result = []
    for i in order[:limit]:
        if not math.isfinite(scores[i].item()):
            break
        result.append(dict(word=labels[i],span=list(variants[indices[i].item()][0]),
                           score=round(scores[i].item(),8)))
    return result



def packets(root,base,ledger):
    """Match the original request bodies without supplying any later readings."""
    digests,inputs = {},{}
    for phase in ("text","look"):
        run = "q4-r56-pilot-"+phase
        verify(root,ledger,run,"batch")
        raw = (ledger/receipt(run,"batch")).read_bytes()
        digests[phase] = digest(raw)
        record = decode(raw)
        check(record["run"]==run)
        inputs.update(record["inputs"])
    source = base/"qwen"
    plan = decode((source/"pilot/look-log/plan.json").read_bytes())
    client = Client(replay=True)
    jobs = []
    for p in FIRST:
        check(p not in RESERVED)
        def parent(path):
            raw = path.read_bytes()
            check(inputs[path.relative_to(root).as_posix()]==digest(raw))
            return raw
        page = parent(source/f"text/pages/p{p:03d}.txt").decode()
        seen = vocabulary(page,p)
        k = roster()[1][p]
        folder = source/f"pilot/look/f{k}"
        parent(folder/"gallery/index.json")
        bank = look._gallery_index(folder,p)
        candidates = sorted(set(bank)-seen)
        check(candidates)
        for (targets,req),pins in zip(ink(folder,p),plan["requests"][str(p)],strict=True):
            check(identity(client,req)==pins)
            labels = [word for word,_ in look._gallery_examples(folder,targets,bank)]
            check(len(set(labels))==len(labels)<=look.GALLERY_LIMIT)
            entries = []
            for row in targets:
                path = root/f"data/lines/p{p:03d}/l{row.key}.png"
                check(path.is_file() and not path.is_symlink() and not path.parent.is_symlink())
                entries.append((row.key,row.now,path))
            jobs.append((k,p,pins[0],labels,entries,candidates))
    ids = [(p,j) for _,p,_,_,rows,_ in jobs for j,_,_ in rows]
    check(len(jobs)==73 and len(set(ids))==len(ids)==212)
    return jobs,digests


def search(root,base,ledger,threads,ranker=rank,parallel_images=False):
    check(1<=threads<=16)
    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    jobs,parents = packets(root,base,ledger)
    results = {}
    t0 = time.monotonic()
    for k in sorted(roster()[0]):
        path = root/f"models/cv/a1_f{k}/last.pt"
        check(digest(path.read_bytes())==WEIGHTS[k])
        held = set(model_heldout(str(path)))
        check(set(roster()[0][k])|RESERVED<=held)
        model = load_model(str(path),"cpu")
        check(not signs_on() and vocab_size()==60)
        subset = [(p,j,s,f,options) for fold,p,_,_,rows,options in jobs
                  if fold==k for j,s,f in rows]
        images = [digest(f.read_bytes()) for _,_,_,f,_ in subset]
        if parallel_images:
            def forward(item):
                line, = line_logprobs(model,[str(item[3])],dev="cpu",bs=1)
                return line
            with ThreadPoolExecutor(max_workers=threads) as pool:
                frames = list(pool.map(forward,subset))
        else:
            frames = line_logprobs(model,[str(f) for _,_,_,f,_ in subset],dev="cpu",bs=1)
        check(len(frames)==len(subset))
        print("Frames",k,len(frames),round(time.monotonic()-t0,1),flush=True)

        def one(i):
            p,j,text,file,options = subset[i]
            check(digest(file.read_bytes())==images[i])
            lp = frames[i]
            return dict(row=j,image=images[i],text=digest(text.encode()),
                        frames=digest(lp.numpy().tobytes()),ranked=ranker(lp,text,options))

        with ThreadPoolExecutor(max_workers=threads) as pool:
            for i,rec in enumerate(pool.map(one,range(len(subset)))):
                p,j,*_ = subset[i]
                results[p,j] = rec
                if (i+1)%10==0:
                    print("Ranked",k,i+1,round(time.monotonic()-t0,1),flush=True)
        print("Fold",k,len(subset),round(time.monotonic()-t0,1),flush=True)
    queries = []
    for k,p,key,labels,rows,options in jobs:
        queries.append(dict(page=p,fold=k,request=key,labels=labels,
                            candidates=digest("\n".join(options).encode()),
                            rows=[results[p,j] for j,_,_ in rows]))
    return dict(pipeline=MODE,parents=parents,weights=list(WEIGHTS),torch=str(torch.__version__),
                cv2=cv2.__version__,threads=threads,queries=queries)


if __name__=="__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("destination",type=Path)
    cli.add_argument("--threads",type=int,default=12)
    args = cli.parse_args()
    check(not args.destination.exists())
    response = search(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.threads)
    save_new(args.destination,response)
    print("Complete",len(response["queries"]),digest(args.destination.read_bytes()))
