"""Adapt the committed grouping and replay manifests to the interface of 6bec597."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys


def groups(raw):
    if hashlib.sha256(raw).hexdigest()!="c0260b429c8daa207b50dbfcf51a1ff234442d6d5c668773f352d7ef2d7b0665":
        raise ValueError("Check original production.tsv")
    out = ["item\tgroup\tproduction"]
    tally = Counter()
    for r in raw.decode("ascii").splitlines()[1:]:
        uid,coarse,fine = r.split("\t")
        label = "others" if coarse=="others" else ("distinct" if fine=="apart" else "shared")
        out.append("\t".join((uid,label,fine)))
        tally[label] += 1
    if tally!=dict(shared=48,distinct=23,others=64):
        raise ValueError("Wrong grouping")
    return "\n".join(out)+"\n"


def manifest(paths):
    out = {}
    for path in paths:
        doc = json.loads(path.read_bytes())
        tables = doc.get("tsvs",doc)
        for k,r in tables.items():
            if k in out or not re.fullmatch("[a-z0-9_]+",k) or not re.fullmatch("[0-9a-f]{64}",r["sha256"]):
                raise ValueError("Check manifest")
            out[k] = {"sha256":r["sha256"]}
    return out


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_subparsers(dest="action",required=True)
    mode.add_parser("manifest").add_argument("paths",type=Path,nargs="+")
    mode.add_parser("groups").add_argument("source",type=Path)
    opt = cli.parse_args()
    if opt.action=="groups":
        if sys.stdout.isatty():
            raise SystemExit("Redirect to a private file outside the repository")
        sys.stdout.write(groups(opt.source.read_bytes()))
    else:
        print(json.dumps(manifest(opt.paths),indent=2,sort_keys=True))
