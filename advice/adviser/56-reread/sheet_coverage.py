"""Audit supplementary sheets only after rebuilding and sealing every request."""
from argparse import ArgumentParser
import json
from pathlib import Path

from roster import check
from sheet import ARMS, COUNT, VERSION
from lookup_score import locked
from search_coverage import seal, summarize


def evaluate(root,base,ledger):
    queries,previous,pins = seal(root,base,ledger)
    run = "sheet12-plan"
    read,pins[run] = locked(root,ledger,run)
    plan,_ = read(base/"sheet-plan-a.json")
    check(plan["pipeline"]==VERSION and plan["parents"]["ink-search-grids-v2"]==pins["ink-search-grids-v2"])
    extra = []
    for query,item in zip(queries,plan["records"],strict=True):
        check(item["page"]==query["page"] and item["rows"]==query["rows"])
        check(item["labels"]["original"]==query["labels"]["original"])
        check(item["pins"]["repeat"]==query["requests"]["original"])
        extra.append(dict(query,labels=item["labels"]))
    result = summarize(root,base,extra,previous,pins,extra=COUNT)
    for arm in ARMS[1:]:
        check(result["volume"][arm+"_replaced"]==COUNT*len(extra))
        check(result["total"][arm+"_loss"]==0)
    result["volume"] = {k.replace("_replaced","_added"):v for k,v in result["volume"].items()}
    return result


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
