"""Preserve original Qwen images in a matched, shifted and fresh repeat comparison."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path

from native_read import execute
from native_size import Client, check, digest, decode, verify, receipt
from local_pass import bind
from evidence_read import sizes
from sheet import ARMS, VERSION, prepare


class CountOnly(Client):
    def request(self,route,body=None):
        check(route in ("/v1/models","/props","/v1/chat/completions/input_tokens"))
        return super().request(route,body)


def frozen(root,base,ledger):
    run = "sheet12-plan"
    verify(root,ledger,run,"batch")
    raw = (ledger/receipt(run,"batch")).read_bytes()
    path = base/"sheet-plan-a.json"
    data = path.read_bytes()
    check(decode(raw)["outputs"][path.relative_to(root).as_posix()]==digest(data))
    plan,jobs = prepare(root,base,ledger)
    check(decode(data)==plan)
    plan["parents"][run] = digest(raw)
    return plan,jobs


def run(root,base,ledger,mode):
    plan,jobs = frozen(root,base,ledger)
    if mode=="plan":
        print("Planned",len(jobs)*len(ARMS))
        return
    if mode=="size":
        counts = sizes(CountOnly(timeout=900),plan,jobs)
        print(json.dumps(counts,sort_keys=True,indent=2))
        return
    folder = base/"sheet-read"
    server = Client(replay=mode=="replay",timeout=1800)
    path = base/"sheet-fit-a.json"
    expected = decode(path.read_bytes())
    if not server.replay:
        check(sizes(server,plan,jobs)==expected)
    plan["sizes"] = bind(folder/"sizes.json",expected,server.replay)
    pin,counts = execute(folder,plan,jobs,server,ARMS,VERSION)
    print("Completed",mode,counts,pin,flush=True)


if __name__=="__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("mode",choices=("plan","size","read","replay"))
    args = cli.parse_args()
    run(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.mode)
