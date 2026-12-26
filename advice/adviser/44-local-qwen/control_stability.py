"""Descriptive three-way stability of sealed local picks. No correctness key."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from control_recount import RUNS, sealed

PAIRS = (("old_again",0,1), ("old_other",0,2), ("again_other",1,2))
VALUES = ("draft", "rival", "unsure")


def group(record):
    g, = (i for i, pages in enumerate(RUNS) if record["page"] in pages)
    return g


def index(records, condition):
    out = {}
    for r in records:
        if r["condition"] != condition:
            continue
        key = (r["page"], r["row"], r["reverse"])
        if key in out or not r["call"] or r["answer"] not in VALUES:
            raise ValueError("Incomplete, unknown or duplicate pick")
        out[key] = r
    return out


def changes(rows):
    counts = {}
    for name,i,j in PAIRS:
        both = [(g, r[i], r[j]) for g,r in rows]
        mismatch = [(g,x,y) for g,x,y in both if x != y]
        counts[name] = dict(different=len(mismatch),
            by_run=[sum(g == k for g,_,_ in mismatch) for k in range(len(RUNS))],
            opposite=sum({x,y} == {"draft","rival"} for g,x,y in mismatch))
    patterns = Counter()
    for g, (a,b,c) in rows:
        part = ("identical" if a == b == c else "only_other" if a == b else
                "only_again" if a == c else "only_old" if b == c else "three_different")
        patterns[part] += 1
    return dict(n=len(rows), patterns=dict(patterns), pairs=counts)


def compare(prior, out):
    old = index(sealed(prior), "image")
    calls = sealed(out)
    again, other = (index(calls, arm) for arm in ("image","rotated"))
    if not old.keys() == again.keys() == other.keys() or len(old) != 340:
        raise ValueError("Unmatched addresses")
    raw, aligned_cache, edits = [], [], []
    for key in old:
        p, i, rev = key
        a, b, c = [r[key] for r in (old, again, other)]
        if (a["call"]["sha256"] != b["call"]["sha256"] or a["digest"] != b["digest"]
                or b["call"]["sha256"] == c["call"]["sha256"] or b["digest"] == c["digest"]
                or b["source"] != i or c["source"] == i):
            raise ValueError("Different transport or wrong assignment")
        replies = tuple(r["answer"] for r in (a,b,c))
        item = group(a), replies
        raw.append(item)
        if a["call"]["timings"]["cache_n"] == b["call"]["timings"]["cache_n"]:
            aligned_cache.append(item)
        if not rev:
            pair = tuple("rival" if v == table[p,i,True]["answer"] == "rival" else "draft"
                         for v, table in zip(replies,(old,again,other), strict=True))
            edits.append((group(a),pair))
    if len(edits) != 170:
        raise ValueError("Unexpected number of contests")
    return dict(individual=changes(raw), same_cache_length=changes(aligned_cache), edit=changes(edits))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--prior", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    print(json.dumps(compare(args.prior,args.out), indent=2))
