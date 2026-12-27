"""Independent counts on the H65 and H66 releases. No worker parser. No line contents printed."""
from collections import Counter
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parents[3]/"annotations/scholar_loop/ms1927"
REF = "argue_referee_sonnet"
CONTROL = "mend_argue_referee_control_sonnet"
MENDED = "mend_argue_referee_sonnet"


def rows(path):
    records = [[x.strip() for x in line.split("\t")] for line in path.read_text().splitlines() if line.strip()]
    keyed = {r[0]:r for r in records}
    assert len(keyed)==len(records) and all(keyed)
    return keyed


def marks(steps,table):
    assert set(steps)==set(table)
    prefix = {k:re.match(r"(yes|no)\b",r[3].lower()) for k,r in table.items()}
    assert all(prefix.values())
    return {k for k,m in prefix.items() if m[1]=="no"}


def filled(r):
    if len(r)!=8 or any(not x.strip() for x in r[5:]):
        return False
    kind,condition,ink,where = [r[i].lower().strip(" \x60*") for i in (1,5,6,7)]
    if not re.match(r"(mended|corrected|struck|kept)\b",kind) or (condition=="-" and kind!="kept"):
        return False
    if not re.match(r"(no rows|cannot tell|reads otherwise|as reported)\b",ink):
        return False
    return (where=="-" or bool(re.match(r"(same rows|lecture account|supplied)\b",where)) or
            bool(re.match(r"page\b.*\bp\.?\s*\d+\s*,?\s*r\d+\b",where)))


def cells(steps,first,control,mended):
    assert all(s<=set(steps) for s in (first,control,mended))
    return Counter("".join(str(int(k in s)) for s in (first,control,mended)) for k in steps)


def study():
    total,table,source = Counter(),Counter(),Counter()
    for path in sorted((BASE/REF).glob("g[0-9][0-9]/steps.tsv")):
        name = path.parent.name
        original = rows(BASE/"argue"/name/"steps.tsv")
        first = marks(original,rows(path))
        if not first:
            continue
        control,after = (marks(original,rows(BASE/f/name/"steps.tsv")) for f in (CONTROL,MENDED))
        folder = BASE/"mend_argue"/name
        assert original.keys()==rows(folder/"steps_v2.tsv").keys()
        replies = rows(folder/"mend.tsv")
        assert first<=set(replies)<=set(original)
        full = {k for k in first if filled(replies[k])}
        assert all(len(replies[k])==7 for k in first-full)
        total.update(answers=1,steps=len(original),unique_lines=len(first),complete=len(full),
                     other_lines=len(replies.keys()-first),fewer_repeats=int(len(first&after)<len(first&control)),
                     fewer_new=int(len(after-first)<len(control-first)),more_new=int(len(after-first)>len(control-first)))
        table.update(cells(original,first,control,after))
        for k in first:
            tag, = [v for v in ("on the page","from the lecture","supplied") if original[k][3].lower().startswith(v)]
            source[tag] += 1
            source[tag+" control"] += int(k in control)
            source[tag+" mended"] += int(k in after)
    assert total["answers"]==5 and total["steps"]==102
    return dict(totals=total,first_control_mended={f"{i:03b}":table[f"{i:03b}"] for i in range(8)},
                original_source=source)


if __name__=="__main__":
    print(json.dumps(study(),sort_keys=True,indent=2))
