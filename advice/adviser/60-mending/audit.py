"""Count H50 answers and rechecks at the original step labels without running any reader code."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re


KINDS = ("mended","corrected","struck","kept")


def rows(path):
    if not path.is_file():
        return []
    return [[x.strip() for x in line.split("\t")]
            for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def read_index(root):
    records = json.loads((root/"readers/index.json").read_bytes())
    indexed = {r["reader"]:r for r in records}
    if len(indexed)!=len(records):
        raise ValueError("Duplicate proof identifier")
    return indexed


def answer(match):
    if len(match)!=1:
        return "multiple" if match else "unanswered"
    r = match[0]
    if (len(r)!=5 or r[1].lower() not in KINDS or r[3].lower() not in ("yes","no")
            or not all(r)):
        return "review"
    return r[1].lower()


def verdict(match):
    if len(match)!=1:
        return "multiple" if match else "unlisted"
    r = match[0]
    if len(r) not in (4,5):
        return "review"
    s = r[3].lower()
    if s=="yes":
        return "yes"
    if re.match(r"^no(?:\b|$)",s):
        return "no"
    return "review"


def tally(marks,mend,steps):
    """None means no submission. An empty table is a submission with no usable rows."""
    old = Counter(q.strip() for q in marks)
    if not all(old):
        raise ValueError("Blank original label")
    replies,rechecks = defaultdict(list),defaultdict(list)
    for r in mend or []:
        replies[r[0]].append(r)
    for r in steps or []:
        rechecks[r[0]].append(r)
    counts = Counter(proofs=1,marks=len(marks),extra_rows=sum(len(v) for k,v in replies.items() if k not in old))
    counts["second_no_elsewhere"] = sum(verdict([r])=="no" and r[0] not in old for r in steps or [])
    for label,q in old.items():
        a = answer(replies[label]) if mend is not None else "not_submitted"
        b = verdict(rechecks[label]) if steps is not None else "not_submitted"
        if q>1:
            a = b = "duplicate_original"
        counts["answer_"+a] += q
        counts["recheck_"+b] += q
        counts["joint_"+a+"_"+b] += q
    return counts


def audit(mend,after=None):
    later = read_index(after) if after else {}
    result = defaultdict(Counter)
    for key,entry in read_index(mend).items():
        g = "plants" if entry.get("planted") else "ordinary"
        d = mend/"readers"/key
        first = rows(d/"mend.tsv") if (d/"done.txt").is_file() and (d/"answer_v2.md").is_file() else None
        second = None
        if key in later:
            if later[key].get("marks_before")!=entry["marks"]:
                raise ValueError("Original marks differ")
            f = after/"readers"/key
            if (f/"done.txt").is_file():
                second = rows(f/"steps.tsv")
        result[g].update(tally(entry["marks"],first,second))
    return dict(result)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mend",type=Path)
    cli.add_argument("--after",type=Path)
    print(json.dumps(audit(**vars(cli.parse_args())),sort_keys=True,indent=2))
