"""Accelerate candidate discovery only. PyTorch still scores every shortlisted placement."""
from argparse import ArgumentParser
import ctypes
from functools import partial
import os
from pathlib import Path
import time

import numpy as np
import torch

import ink_search as ref
from roster import check, digest, save_new


def library(path):
    native = ctypes.CDLL(str(path.resolve())).gb1_splice
    doubles = np.ctypeslib.ndpointer(dtype=np.float64,ndim=2,flags=("C_CONTIGUOUS","ALIGNED"))
    indices = np.ctypeslib.ndpointer(dtype=np.int32,ndim=2,flags=("C_CONTIGUOUS","ALIGNED"))
    i = ctypes.c_int
    native.argtypes = [i,i,doubles,i,i,indices,indices,i,i,indices,doubles]
    native.restype = i
    return native


def padded(sequences,width):
    result = np.zeros((len(sequences),width),dtype=np.int32)
    for i,seq in enumerate(sequences):
        result[i,:len(seq)] = seq
    return result


def all_scores(native,lp,variants,labels):
    """Return log likelihoods in placement-major order before shortlist verification."""
    check(variants and labels and lp.shape[1]==ref.vocab_size()==60 and not ref.signs_on())
    inputs = np.ascontiguousarray(lp.detach().numpy(),dtype=np.float64)
    left,right = [[list(map(ref.STOI.__getitem__,v[side])) for v in variants] for side in (1,2)]
    width = max(1,max(map(len,left+right)))
    bank = [ref.encode(w) for w in labels]
    longest = max(map(len,bank))
    values = np.empty((len(variants),len(bank)),dtype=np.float64)
    check(native(*inputs.shape,inputs,len(variants),width,padded(left,width),padded(right,width),
                 len(labels),longest,padded(bank,longest),values)==0)
    check(np.isfinite(values).all() and (values>=0).all())
    with np.errstate(divide="ignore"):
        return np.log(values)


def shortlist(native,lp,text,eligible,limit):
    labels = sorted(set(eligible)-ref.words(text))
    if (len(labels)<=limit or len(lp)==0 or len(lp)>2048 or
            not torch.all(torch.logsumexp(lp.double(),dim=-1).abs()<1e-4)):
        return labels
    check(all(ref.WORD.fullmatch(w) and len(ref.encode(w))==len(w) for w in labels))
    best = all_scores(native,lp,list(ref.slots(text)),labels).max(axis=0)
    floor = np.partition(best,-limit)[-limit]
    # The native computation uses ordinary probabilities. Far into the tail,
    # do not prune any label. Recheck near ties with the reference implementation.
    if floor < -500:
        return labels
    return [w for w,s in zip(labels,best,strict=True) if s>=floor-1e-6]


def verified_rank(native,lp,text,eligible,limit=30):
    check(type(limit) is int and limit>0)
    chosen = shortlist(native,lp,text,eligible,limit)
    return ref.rank(lp,text,chosen,limit)


if __name__=="__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("destination",type=Path)
    cli.add_argument("library",type=Path)
    cli.add_argument("--threads",type=int,default=12)
    args = cli.parse_args()
    check(not args.destination.exists())
    start = time.monotonic()
    run = partial(verified_rank,library(args.library))
    response = ref.search(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.threads,
                          ranker=run,parallel_images=True)
    response["pipeline"] = "a1-gallery-splice-v1"
    response["native"] = digest(args.library.read_bytes())
    save_new(args.destination,response)
    print("Complete",len(response["queries"]),digest(args.destination.read_bytes()),
          round(time.monotonic()-start,1),flush=True)
