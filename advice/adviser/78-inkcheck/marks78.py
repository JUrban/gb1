"""Exercise H65 scoring with only first-referee labels and invented eight-column replies."""
from collections import Counter
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/"scripts"),str(ROOT/"src")]
import scholar_loop as loop

REF = ROOT/"annotations/scholar_loop/ms1927/argue_referee_sonnet"
KEY = "marks with the three new columns filled"


def complete(row):
    """Minimum structural check for this brief. Do not infer the meaning of free prose."""
    if len(row)!=8 or any(not v.strip() for v in row[5:]):
        return False
    kind = row[1].strip().lower()
    ink,where = [v.lower().strip().strip("`* ") for v in row[6:]]
    if kind not in {"mended","corrected","struck","kept"} or (kind!="kept" and row[5].strip()=="-"):
        return False
    if ink not in {"as reported","reads otherwise","cannot tell","no rows"}:
        return False
    return where in {"same rows","lecture account","supplied","-"} or bool(
        re.match(r"page:\s*p\.?\s*\d+\s*,?\s*r\d+\b",where))


def exact(marks,rows):
    """Return labels with exactly one matching line and complete fields."""
    labels = [r[0].strip() for r in rows if r]
    counts = Counter(labels)
    return {r[0].strip() for r in rows if r and r[0].strip() in marks and
            counts[r[0].strip()]==1 and complete(r)}


def fake(label):
    return [label,"mended","a condition","yes","-","a missing hypothesis","as reported","same rows"]


def trial(marks,rows,path):
    counts = loop.mend_where(marks,rows,str(path))
    worker = counts[KEY if hasattr(loop,"assign_labels") else "marks with the eight columns"]
    joined = loop.mend_join(marks,rows)
    return dict(unique_complete=len(exact(marks,rows)),worker_columns=worker,
                worker_answered=sum(v for k,v in joined.items() if k.startswith("marks answered: ")))


def study():
    singles = Counter()
    groups = []
    for path in sorted(REF.glob("g[0-9][0-9]/steps.tsv")):
        steps, flagged = loop._steps(path)
        labels = [q[0] for q in flagged]
        assert len(set(labels))==len(labels)
        if not labels:
            continue
        groups.append((labels,path))
        all_labels = [q[0] for q in steps]
        singles.update(marks=len(labels))
        for key in labels:
            for tag,roster in (("marks_only",labels),("all_steps",all_labels)):
                counts = trial(labels,[fake(k) for k in roster if k!=key],path)
                assert counts["unique_complete"]==len(labels)-1
                singles[tag] += int(counts["worker_columns"]==len(labels))
    assert singles["marks"]==25 and len(groups)==5
    totals = {name:Counter() for name in ("full","empty_tail","missing_six")}
    for labels,path in groups:
        rows = [fake(k) for k in labels]
        totals["full"].update(trial(labels,rows,path))
        totals["empty_tail"].update(trial(labels,[r[:5]+["","",""] for r in rows],path))
        # Deliberate counterexample near the 20 of 25 adoption boundary.
        omit = {"S11","S12","S15","S16","S17","S5"} if path.parent.name=="g02" else set()
        assert omit <= set(labels)
        totals["missing_six"].update(trial(labels,[r for r in rows if r[0] not in omit],path))
    assert totals["full"]["worker_columns"]==25
    return dict(single_omissions=singles,synthetic=totals)


if __name__=="__main__":
    print(json.dumps(study(),sort_keys=True,indent=2))
