"""Aggregate evaluation after complete offline replay. Run separately from the reader."""
from argparse import ArgumentParser
from collections import Counter
import contextlib
import io
import json
from pathlib import Path

from read84 import ROOT, check, decode, digest, run
import loop_marks as worker

DATA = ROOT/"annotations/gaps2930/unread_marks_h84"
ARMS = ("single","near")
READERS = ("opus","sonnet")
KINDS = ("questions","formula","empty")
PLAN = "6323549dd2b7b711bf07b7d1e4f5796e2e09a2172b7e818cc115ba76eb35293c"
SIZES = "847058415431e9a57f73bb2df033d7d91eaa673d28f82f87a255acd377235b30"


def answer(reply):
    if reply.get("finish")!="stop":
        return None
    try:
        obj = decode(reply["content"])
    except (ValueError,TypeError,KeyError):
        return None
    if not isinstance(obj,dict) or set(obj)!={"answer","location","evidence","certainty"}:
        return None
    if type(obj["certainty"])!=int or not 0<=obj["certainty"]<=100:
        return None
    if not all(isinstance(obj[k],str) for k in ("location","evidence","answer")):
        return None
    return worker.norm(obj["answer"]) or None


def host():
    items = decode((DATA/"places.json").read_bytes())["places"]
    places = {x["name"]:x for x in items}
    check(len(places)==len(items)==18)
    reference = {}
    for model in READERS:
        table = {}
        for line in (DATA/model/"answers.tsv").read_text().splitlines():
            if not line.strip():
                continue
            fields = line.split("\t")
            name = fields[0].strip()
            check(name in places and name not in table and len(fields)>=2)
            table[name] = worker.norm(fields[1])
            check(table[name])
        check(table.keys()==places.keys())
        reference[model] = table
    return places,reference


def kind(x):
    if x["kind"]=="asked":
        check(x["key"] is None)
        return "questions"
    check(x["kind"]=="control" and x["key"])
    return "empty" if worker.norm(x["key"])=="nothing" else "formula"


def counts(values,places,reference):
    result = {k:Counter() for k in KINDS}
    for name,x in places.items():
        group = kind(x)
        v = values[name]
        r = result[group]
        r["rows"] += 1
        status = "invalid" if not v else v if isinstance(v,str) else "typed"
        r[status] += 1
        if group!="questions":
            r["correct"] += int(v==worker.norm(x["key"]))
        else:
            for m in READERS:
                r["as_"+m] += int(v==reference[m][name])
            same = all(v==reference[m][name] for m in READERS)
            r["as_both"] += int(same)
            r["typed_as_both"] += int(same and status=="typed")
            r["both_agree"] += int(reference["opus"][name]==reference["sonnet"][name])
    result["passes"] = all(result[k]["correct"]>=3 for k in ("formula","empty"))
    return result


def compare(values,places,repeats):
    result = {k:Counter() for k in KINDS}
    repeat = {}
    for name,x in places.items():
        group = kind(x)
        a,b = (values[arm][name] for arm in ARMS)
        if name in repeats:
            repeat = dict(group=group,both_valid=bool(a and b),same_valid=bool(a and a==b))
            if group!="questions":
                repeat.update({arm:values[arm][name]==worker.norm(x["key"]) for arm in ARMS})
            continue
        r = result[group]
        r["rows"] += 1
        r["changed"] += int(a!=b)
        r["invalid_either"] += int(not a or not b)
        if group!="questions":
            truth = worker.norm(x["key"])
            r["gained"] += int(a!=truth and b==truth)
            r["lost"] += int(a==truth and b!=truth)
    return dict(paired=result,identical_input=repeat)


def evaluate(packet,dest):
    check(digest((dest/"plan.json").read_bytes())==PLAN and digest((dest/"sizes.json").read_bytes())==SIZES)
    with contextlib.redirect_stdout(io.StringIO()):
        plan,replies,seal = run(packet,dest,"replay")
    places,reference = host()
    check(Counter(kind(x) for x in places.values())=={"questions":10,"formula":4,"empty":4})
    values = {a:{} for a in ARMS}
    pins = {k:[] for k in places}
    for row,r in zip(plan,replies,strict=True):
        name,a = row["name"],row["arm"]
        check(name in places and name not in values[a])
        values[a][name] = answer(r)
        pins[name].append(row["pin"])
    repeats = {k for k,p in pins.items() if len(set(p))==1}
    check(len(repeats)==1 and all(v.keys()==places.keys() for v in values.values()))
    scores = {a:counts(v,places,reference) for a,v in values.items()}
    for m in READERS:
        audit = counts(reference[m],places,reference)
        check(audit["empty"]["correct"]==4 and audit["formula"]["correct"]=={"opus":4,"sonnet":3}[m])
    return dict(plan=PLAN,replay=seal,scores=scores,**compare(values,places,repeats))


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("packet",type=Path)
    cli.add_argument("dest",type=Path)
    a = cli.parse_args()
    print(json.dumps(evaluate(a.packet.resolve(),a.dest.resolve()),sort_keys=True,indent=2))
