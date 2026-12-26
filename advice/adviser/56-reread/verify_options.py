"""Exercise the ordinary look command on pilot packets, without any generation."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(SOURCE/"scripts"))
import qwen_local as local
import qwen_look as look
from native_size import panel, identity, Client
from evidence_read import transpose
from roster import check, digest, roster, FIRST

# Canonical digest of the 73 pairs of request hashes from 78a4758.
ORIGINAL = "2f23b102a29abef7cd0b5aa3342837be05cdcd2b317687e97dced36b86a2092e"


def requests(base,options):
    for p in FIRST:
        folder = base/f"qwen/pilot/look/f{roster()[1][p]}"
        if options is None:
            yield from local.planned_requests("look",folder,[p],"page")
        else:
            yield from local.planned_requests("look",folder,[p],"page",options)


def verify(root,base,ledger,defaults_only=False):
    for module in (local,look):
        check(Path(module.__file__).resolve().parent==SOURCE/"scripts")
    client = Client(replay=True)
    old = list(requests(base,None))
    pins = [identity(client,b) for _,b in old]
    check(len(old)==73 and digest(local.encoded(pins))==ORIGINAL)
    print("Default requests",len(old))
    if defaults_only:
        return
    controls = []
    for (targets,req),(_,rows,bodies,_) in zip(old,panel(root,base,ledger),strict=True):
        check([t.key for t in targets]==[t.key for t in rows])
        check(req["images"]==bodies["repeat"]["images"])
        controls.append((req,bodies["native"]["images"]))
    n = 0
    for original,checks,whole in product((False,True),repeat=3):
        opts = dict(original_strips=original,checks_first=checks,whole_page=whole)
        for (prior,raw),(_,q) in zip(controls,requests(base,opts),strict=True):
            want = transpose(prior) if checks else prior
            if original:
                want = dict(want,images=raw)
            if whole:
                check(q["prompt"].endswith(prior["prompt"]) and q["prompt"]!=prior["prompt"])
                want = dict(want,prompt=q["prompt"])
            check(identity(client,q)==identity(client,want))
            n += 1
    print("Option combinations checked",n)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("--defaults-only",action="store_true")
    args = cli.parse_args()
    verify(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.defaults_only)
