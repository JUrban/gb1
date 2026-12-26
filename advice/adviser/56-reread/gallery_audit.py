"""Audit sample availability and actual delivery on replayed Qwen image requests."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from compare import panel, check, decode, digest, verify, receipt, roster
from conjectures import primary
from recovered import classes, words, GROUPS, projection
from roster import FIRST
import local_pass as lp

look = lp.look


def stems(spellings):
    return set().union(*(look._stems(s) for s in spellings))


def count(groups,reference,bank,delivered):
    check(delivered is None or delivered<=bank)
    has_strip = delivered is not None
    delivered = delivered or set()
    all_stems,seen_stems = stems(bank),stems(delivered)
    for word in reference:
        tests = look._stems(word)
        label = groups.get(word,"absent")
        yield label,dict(total=1,strip=int(has_strip),
                         available=int(word in bank),shown=int(word in delivered),
                         available_if_strip=int(has_strip and word in bank),
                         related_available=int(bool(tests & all_stems)),
                         related_shown=int(bool(tests & seen_stems)),
                         related_if_strip=int(has_strip and bool(tests & all_stems)))


def delivered_rows(folder,p,plan,marker,check_response):
    gallery = look._gallery_index(folder,p)
    client = lp.Client(replay=True)
    by_row = {}
    stats = Counter()
    for (targets,req),pins,choice in zip(lp.ink(folder,p),plan,marker["decisions"],strict=True):
        check(lp.identity(client,req)==pins==choice["pins"])
        if choice["response"] is not None:
            check_response(pins[int(choice["retry"])],choice["response"])
        else:
            check(choice["status"] in ("length","invalid"))
        examples = look._gallery_examples(folder,targets,gallery)
        check(len(req["images"])==len(targets)+bool(examples))
        if examples:
            check(req["images"][-1]==look._gallery_sheet(examples))
            labels = ", ".join(word for word,_ in examples)
            check("Labels in order: "+labels+"." in req["prompt"])
        labels = {word for word,_ in examples}
        check(len(labels)==len(examples))
        stats.update(requests=1,strips=len(targets),grids=int(bool(examples)),slots=len(examples))
        for row in targets:
            check(row.key not in by_row)
            by_row[row.key] = labels
    return set(gallery),by_row,stats


def evaluate(root,base,ledger,mode):
    answer,pins,previous = primary(root,base,ledger,mode)
    lexical = {"pilot":"lexical12-words","complete":"lexical75-words"}[mode]
    verify(root,ledger,lexical,"batch")
    raw = (ledger/receipt(lexical,"batch")).read_bytes()
    pins[lexical] = digest(raw)
    file = base/f"recovered-{mode}-a.json"
    frozen = file.read_bytes()
    check(decode(raw)["outputs"][file.relative_to(root).as_posix()]==digest(frozen))
    expected = decode(frozen)["counts"]["first"]
    counts = {name:Counter() for name in GROUPS}
    stats = Counter()
    for p in panel(mode)[0]:
        stage = "pilot" if p in FIRST else "extension"
        run = f"q4-r56-{stage}-look"
        work = base/"qwen"/stage/"look-log"
        folder = base/f"qwen/{stage}/look/f{roster()[1][p]}"
        plan = answer(work/"plan.json",run)
        check(plan["stage"]==stage and plan["passage"]=="look")
        marker = answer(work/f"pages/p{p:03d}.json",run)
        def confirm(key,sha):
            response = work/"requests"/(key+".json")
            check(answer(response,run)["sha256"]==key and digest(response.read_bytes())==sha)
        bank,rows,totals = delivered_rows(folder,p,plan["requests"][str(p)],marker,confirm)
        stats.update(totals)
        source,pin = projection(root/"data",p)
        groups = classes(source)
        data = (root/f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(pin==digest(data))
        scored = 0
        for line in decode(data)["lines"]:
            if not line.get("text") or line.get("approx"):
                continue
            scored += 1
            j = line["line"]
            for name,result in count(groups[j],words(line["text"]),bank,rows.get(f"{j:02d}")):
                counts[name].update(result)
        check(scored==previous[str(p)]["rows"])
    check(all(counts[name]["total"]==expected[name]["reference"] for name in GROUPS))
    return dict(panel=mode,counts=counts,requests=stats,receipts=pins)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("mode",choices=("pilot","complete"))
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve(),args.mode),
                     sort_keys=True,indent=2))
