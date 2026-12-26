"""Cross the two timings of access to notation and compare the resulting word edits."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from math_pass import (PAGES, WITH, counterpart, draft_fold, seal_pair, select, sw,
                       digest, decode, check, pin_files)
from compare import verify, receipt, word_edits, paired
from word_score import row_score


def inputs(root,base,ledger):
    bound = {}
    files = {}
    for run in ("paired25-words","astra-f2-text","astra-f2-look","astra-math-copy",
                "astra-math-forecast","astra-math-return"):
        verify(root,ledger,run,"batch")
        raw = (ledger/receipt(run,"batch")).read_bytes()
        files[run] = digest(raw)
        pub = decode(raw)
        bound[run] = {**pub["inputs"],**pub["outputs"]}
    def read(run,path):
        raw = path.read_bytes()
        check(bound[run][path.relative_to(root).as_posix()]==digest(raw))
        return decode(raw)
    previous = read("paired25-words",base/"counts-fold2-a.json")
    data = root/"data"
    a = base/"astra"
    check(select(data)==PAGES)
    for team in WITH:
        d = a/"math"
        meta = read("astra-math-forecast",d/f"{team}-inputs.json")
        ink = read("astra-math-return",d/f"{team}-ink.json")
        done = read("astra-math-return",d/f"{team}-done.json")
        check(seal_pair(data,a,team,meta,ink)==done)
        pin_files(d/"words"/team,done["outputs"])
    return files,previous

def evaluate(root,base,ledger):
    files,previous = inputs(root,base,ledger)
    saved = previous["by_page"]
    data = root/"data"
    a = base/"astra"
    rows = {}
    totals = {"early":Counter(),"late":Counter()}
    pages = {}
    for p in PAGES:
        original,parents = draft_fold(data,a,p)
        raw = (data/f"cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(digest(raw)==parents[0])
        refs = {r["line"]:r["text"].split() for r in decode(raw)["lines"]
                if r.get("text") and not r.get("approx")}
        pages[str(p)] = {}
        for team in WITH:
            if p not in counterpart(team):
                continue
            arm = "early" if WITH[team]==p else "late"
            where = a/f"math/words/{team}/readers/{team}/page{p:03d}"
            forecasts,decisions = sw.forecasts(where),sw.decisions(where)
            count = Counter(forecasts=len(forecasts),decisions=len(decisions))
            for row in original:
                i = row["row"]
                words = row["toks"]
                fs = [x for x in forecasts if x["row"]==i]
                ds = [x for x in decisions if x["row"]==i]
                if i not in refs:
                    count["unscored_forecasts"] += len(fs)
                    count["unscored_decisions"] += len(ds)
                    continue
                result = row_score(refs[i],words,words,fs,ds)
                del result["short"]
                count.update(result)
                ref = " ".join(refs[i])
                key = rows.setdefault((p,i),dict(words=len(refs[i]),
                            measures={"before":word_edits(ref," ".join(words))}))
                check(arm not in key["measures"])
                key["measures"][arm] = word_edits(ref," ".join(sw.apply_decisions(words,ds)))
            old = saved[str(p)]
            check(count["words"]==old["words"] and count["rows"]==old["rows"] and
                  count["before"]==old["errors"]["astra_ink"])
            count["opus"] = old["errors"]["opus_ink"]
            totals[arm].update(count)
            pages[str(p)][arm] = dict(reader=team,counts=dict(count))
        check(set(pages[str(p)])==set(totals))
    comparisons = {name:paired(rows,"before",name) for name in totals}
    comparisons["late_to_early"] = paired(rows,"late","early")
    check(comparisons["late_to_early"]["delta"]==totals["early"]["after"]-totals["late"]["after"])
    return dict(pages=pages,counts=totals,comparisons=comparisons,receipts=files)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    a = cli.parse_args()
    print(json.dumps(evaluate(a.root.resolve(),a.base.resolve(),a.ledger.resolve()),
                     sort_keys=True,indent=2))
