"""Run the unchanged order rules on the locked Qwen layers, retaining aggregate counts."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
import json
from pathlib import Path
import sys
import numpy as np

from geometry71 import HERE
from replay71 import replay
from score71 import lexical, tokens


def local_rows(paths):
    # panel68 and source62 have different project-local modules named compare.
    first = sys.modules.pop("compare",None)
    sys.path.insert(0,str(HERE.parent/"62-neighbours"))
    try:
        from source62 import load
        return load(paths)
    finally:
        if first is not None:
            sys.modules["compare"] = first


def combine(original,refs,rows):
    out = {}
    for q in rows:
        k = q.page,q.line
        r = original[k]
        assert k not in out and r.fold==q.fold
        assert lexical(tokens(q.ref))==lexical(refs[r.address])
        assert lexical(tokens(q.initial))==lexical(r.first)
        out[k] = replace(r,text=tokens(q.strict),final=tokens(q.final))
    assert set(out)==set(original) and len(out)==540
    return out


class Runs:
    def __init__(self):
        self.by_page = defaultdict(Counter)

    def __call__(self,page,arm,method,moved,before,after):
        group = self.by_page[arm,method,page]
        group.update(before=before,after=after,runs=1)
        if moved:
            group["better" if before>after else "worse" if before<after else "tie"] += 1
        else:
            assert before==after

    def summary(self):
        out = {}
        for arm,method in sorted({k[:2] for k in self.by_page}):
            group = [v for (a,m,p),v in self.by_page.items() if (a,m)==(arm,method)]
            a = Counter()
            for counts in group:
                a.update(counts)
            diff = [v["before"]-v["after"] for v in group]
            x = self.by_page[arm,method,24]
            net = sum(diff)
            out[arm+"_"+method] = dict(a,net=net,outside24=net-x["before"]+x["after"],
                pages_better=sum(d>0 for d in diff),pages_worse=sum(d<0 for d in diff),
                leave_page=[net-max(diff),net-min(diff)])
        return out


def evaluate(archive,paths):
    with np.load(archive,allow_pickle=False) as data:
        check = replay(data)
        assert check==json.loads((HERE/"replay.json").read_bytes())
        rows = local_rows(paths)
        counts = Runs()
        result = replay(data,replace_panel=lambda p,r:combine(p,r,rows),observe=counts)
    for k,v in check["counts"].items():
        if k.startswith("first_") or k in ("runs","rows","words"):
            assert result["counts"][k]==v
    return dict(counts=result["counts"],summary=counts.summary(),pages=result["pages"])


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive",type=Path)
    cli.add_argument("paths",type=Path,nargs=3,metavar=("ROOT","BASE","LEDGER"))
    opt = cli.parse_args()
    print(json.dumps(evaluate(opt.archive,[p.resolve() for p in opt.paths]),indent=2,sort_keys=True))
