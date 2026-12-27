"""Recheck the sealed g01 replies. Mechanical counts only. No raw answers or scoring key printed."""
from argparse import ArgumentParser
from collections import Counter
import contextlib
import io
import json
from pathlib import Path
import re

import parallel80 as reader

FIRST = "f655e7c14ac4f917f60f05c5c0d07246374f1713e45818236a2de321d066790a"
SECOND = "557b261cba633f2e62db18e4b6b9c8b3c44989183dec1e2534e10040ea40f84c"


def tokens(s):
    return re.findall(r"[a-zäöüß]+|…",s.lower())


def quotes(line,answer):
    a,b = tokens(line),tokens(answer)
    return bool(a) and any(b[i:i+len(a)]==a for i in range(len(b)-len(a)+1))


def mentions(s):
    return bool(re.search(r"\bp\.?\s*90\s*r1[78]\b",s.lower()))


def audit(dest):
    with contextlib.redirect_stdout(io.StringIO()):
        _,seal = reader.run(dest,False)
    reader.check(seal==SECOND)
    data,_ = reader.trial.make()
    result = {}
    totals = Counter()
    for tag,expected in [("first",FIRST),("second",SECOND)]:
        raw = (dest/(tag+"-seal.json")).read_bytes()
        reader.check(reader.pin(raw)==expected)
        replies = reader.decode(raw)["replies"]
        pins = reader.decode((dest/(tag+"-plan.json")).read_bytes())["pins"]
        for k,key in pins.items():
            body = (dest/"calls"/(key+".json")).read_bytes()
            reader.check(reader.pin(body)==replies[k])
            r = reader.decode(body)
            reader.check(r["finish"]=="stop" and r["request"]==key)
            v = r["answer"]
            words = len(v.split())
            arm,_,phase = k.partition("-")
            if tag=="first":
                totals["first_focus_quoted"] += int(quotes(data[arm][reader.trial.FOCUS],v))
            else:
                totals[phase+"_citation"] += int(mentions(v))
                totals[phase+"_closed_phrase"] += int(quotes("keine freien variablen",v))
            totals["finished"] += 1
            totals["within_whitespace_limit"] += int(0<words<=(500 if tag=="first" else 400))
            totals["generated_tokens"] += r["usage"]["completion_tokens"]
        result[tag] = expected
    return dict(seals=result,counts=totals)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest",type=Path)
    print(json.dumps(audit(cli.parse_args().dest.resolve()),indent=2,sort_keys=True))
