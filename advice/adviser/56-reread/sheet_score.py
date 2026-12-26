"""Evaluate the extra six outlines against unchanged and shifted controls."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from compare import check, paired, summary
from native_score import collect
from evidence_score import sealed
from sheet_read import frozen, ARMS, VERSION
from checks import tally


def gate(root,base,ledger):
    plan,_ = frozen(root,base,ledger)
    return sealed(root,base,ledger,base/"sheet-read",plan,ARMS,VERSION,"q4-sheet12-")


def contrast(rows):
    return dict(overall=summary(rows,("strict","previous",*ARMS)),
                matched_vs_repeat=paired(rows,"repeat","matched"),
                matched_vs_shifted=paired(rows,"shifted","matched"),
                shifted_vs_repeat=paired(rows,"repeat","shifted"),
                repeat_vs_previous=paired(rows,"previous","repeat"))


def evaluate(root,base,ledger):
    choices,counts,pins,sizes = gate(root,base,ledger)
    spans = {a:{k:Counter() for k in ("confirmed","confirmed90","unsure")} for a in ARMS}
    def observe(p,k,ref,values):
        for arm in ARMS:
            tally(Counter(),spans[arm],ref,values["strict"],values[arm],choices[arm][p].get(k))
    rows,_,total,receipts = collect(root,base,ledger,choices,sizes,observe)
    pins.update(receipts)
    result = contrast(rows)
    check((len(rows),result["overall"]["words"],total["lexical"],total["absent"])==(146,743,615,66))
    return dict(**result,spans=spans,lexical=total,requests=counts,receipts=pins,
                with_missing=contrast({k:v for k,v in rows.items() if v["absent"]}),
                no_missing=contrast({k:v for k,v in rows.items() if not v["absent"]}))


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
