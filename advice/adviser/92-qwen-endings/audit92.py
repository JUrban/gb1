"""Independent eligibility and row checks via the editdistance library. No inference."""
from collections import Counter, defaultdict
import json

import editdistance

import repair92 as r
from read92 import check


def alternate_positions(a,b,i):
    # Test every possible edge against a library distance instead of using the DP frontier.
    dist = editdistance.eval
    optimum = dist(a,b)
    out = set()
    for j in range(len(b)+1):
        left = dist(a[:i],b[:j])
        if left+1+dist(a[i+1:],b[j:])==optimum:
            out.add(None)
        if j<len(b) and left+int(a[i]!=b[j])+dist(a[i+1:],b[j+1:])==optimum:
            out.add(j)
    return out


def audit():
    cards,rows = r.panel(),r.archive()
    report = {}
    for model in ("a1","opus_image"):
        eligible = {}
        original = r.intervention(cards,[c["row"] for c in cards],rows,model,eligible)
        count = Counter()
        changes = defaultdict(list)
        for c in cards:
            p,line,k = map(int,c["id"].split("."))
            if (p,line) not in rows:
                continue
            row = rows[p,line]
            a,b = row["ref"],row[model]
            if [x for x,w in enumerate(a) if w==c["truth"]]!=[k]:
                continue
            loc = alternate_positions(a,b,k)
            check(loc==r.positions(a,b,k))
            count["checked"] += 1
            if len(loc)!=1 or None in loc:
                continue
            j, = loc
            if b[j] not in {c["root"]+w for w in ("e","er","es","en","em")}:
                continue
            check(eligible[c["id"]]==b[j])
            changes[p,line].append((j,c["row"]))
            count["eligible"] += 1
            count["fixed"] += int(b[j]!=a[k] and c["row"]==a[k])
            count["broken"] += int(b[j]==a[k] and c["row"]!=a[k])
        for key,edits in changes.items():
            a = rows[key]["ref"]
            b = rows[key][model].copy()
            count["before_errors"] += editdistance.eval(a,b)
            for j,w in edits:
                b[j] = w
            count["after_errors"] += editdistance.eval(a,b)
        check(count["checked"]==55)
        check(all(count[k]==original[k] for k in ("eligible","fixed","broken","before_errors","after_errors")))
        report[model] = count
    return report


if __name__=="__main__":
    print(json.dumps(audit(),sort_keys=True,indent=2))
