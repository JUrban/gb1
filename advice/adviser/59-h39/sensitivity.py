"""Remove a redundant measurement and compare a covariance-aware model on exactly the original queries."""
import argparse
import json
from pathlib import Path

import numpy as np

from omission import fit, predict, evaluate, check


def transform(x,idx,mat):
    return np.einsum("...ei,eij->...ej",x[...,idx],mat)


def estimate(base,extended,idx,whiten):
    x,w = base
    edges = x.shape[1]
    ident = np.broadcast_to(np.eye(len(idx)),(edges,len(idx),len(idx)))
    mat = ident
    if whiten:
        z = x[...,idx]
        z = z-(w*z).sum(axis=0)
        cov = np.einsum("nei,nej->eij",z*w,z)
        reg = .90*cov+.10*ident*cov
        reg = reg+ident*np.maximum(0,.0001-ident*reg)
        # For row vectors use the transpose of the inverse lower factor.
        mat = np.linalg.inv(np.linalg.cholesky(reg)).transpose(0,2,1)
    model = fit(*((transform(data,idx,mat),weights) for data,weights in (base,extended)))
    return idx,mat,model


def score(params,x):
    idx,mat,model = params
    return predict(model,transform(x,idx,mat))


def rerun(folder):
    old = json.loads(Path(__file__).with_name("omission.json").read_bytes())
    check(evaluate(folder)==old,"original results changed")
    runs = {}
    for key,idx,whiten in (("retain_share",[0,1,3],False),
                           ("retain_thickness",[1,2,3],False),
                           ("retain_share_covariance",[0,1,3],True)):
        def train(base,ext):
            return estimate(base,ext,idx,whiten)
        d = evaluate(folder,train,score)
        check(d["images"]==old["images"])
        runs[key] = dict(by_ending=d["by_ending"],counts=d["counts"])
    return dict(schema="h39-optional-sensitivity-v1",images=old["images"],variants=runs)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("gallery",type=Path)
    opt = cli.parse_args()
    print(json.dumps(rerun(opt.gallery),sort_keys=True,allow_nan=False,indent=2))
