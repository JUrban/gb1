"""Which single edits could reduce distance to the key? Aggregate upper bounds only."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re

import editdistance

from collation import RUNS, WORDS, contexts, project, require
from next_score import verify


def table(words, ref):
    rows = [list(range(len(ref)+1))]
    for i, word in enumerate(words):
        row = [i+1]
        for j, key in enumerate(ref):
            row.append(min(row[j]+1, rows[i][j+1]+1, rows[i][j]+(word != key)))
        rows.append(row)
    return rows


def opportunities(words, ref):
    """Union over ALL minimum-distance paths. Offsets refer to the unedited draft."""
    pre = table(words, ref)
    post = table(words[::-1], ref[::-1])
    n, m = len(words), len(ref)
    best = pre[n][m]
    result = set()
    for i in range(n+1):
        for j in range(m+1):
            remaining = best - pre[i][j] - 1
            if remaining < 0:
                continue
            if i < n and post[n-i-1][m-j] == remaining:
                result.add(("delete", i, ""))
            if j < m and post[n-i][m-j-1] == remaining:
                result.add(("insert", i, ref[j]))
            if i < n and j < m and words[i] != ref[j] and post[n-i-1][m-j-1] == remaining:
                result.add(("replace", i, ref[j]))
    return result


def direct(words, ref, vocabulary):
    """Independent enumeration including words absent from the key."""
    best = editdistance.eval(ref, words)
    hits = set()
    for i in range(len(words)+1):
        if i < len(words) and editdistance.eval(ref, words[:i]+words[i+1:]) < best:
            hits.add(("delete", i, ""))
        for w in vocabulary:
            if editdistance.eval(ref, words[:i]+[w]+words[i:]) < best:
                hits.add(("insert", i, w))
            if i < len(words) and editdistance.eval(ref, words[:i]+[w]+words[i+1:]) < best:
                hits.add(("replace", i, w))
    return hits


def counts(words, ref, beam):
    sets = {"list": set(WORDS), "beam": set(beam), "all": set(ref),
            "alphabetic": {w for w in ref if re.fullmatch("[a-zäöüßA-ZÄÖÜ]+", w)}}
    hits = opportunities(words, ref)
    require(hits == direct(words, ref, set.union(*sets.values())), "Search disagrees with enumeration")
    out = Counter(rows=1, tokens=len(ref), errors=editdistance.eval(ref, words))
    out["delete"] = int(any(kind == "delete" for kind, _, _ in hits))
    for name, vocabulary in sets.items():
        kinds = {kind for kind, _, w in hits if not w or w in vocabulary}
        out[name+"_insert"] = int("insert" in kinds)
        out[name+"_replace"] = int("replace" in kinds)
        out[name+"_either"] = int(bool(kinds - {"delete"}))
        out[name+"_any"] = int(bool(kinds))
    return out


def report(source, data):
    raw, answers, _ = verify(source, data)
    drafts = {}
    for group in RUNS:
        drafts.update(project(source, group)[1])
    eligible = {(c["p"], c["i"]) for c in contexts(drafts)}
    require(len(eligible) == 213, "Unexpected eligibility")
    all_rows = Counter()
    targets = Counter()
    for p, rows in raw.items():
        for r in rows:
            k = p, r["line"]
            if k not in drafts or not (r.get("text") or "").strip() or r.get("approx"):
                continue
            words = drafts[k]
            saved = answers["near"].get(k, {}).get("strict", r.get("lm_text") or "").split()
            require(words == saved, "Frozen starting reading changed")
            beam = {w for candidate in r["nbest"] for w in candidate["text"].split()}
            row = counts(words, r["text"].split(), beam)
            all_rows.update(row)
            if k in eligible:
                targets.update(row)
    require((all_rows["rows"], all_rows["tokens"], all_rows["errors"]) == (97, 545, 188),
            "Comparison drift")
    require((targets["rows"], targets["list_insert"]) == (81, 4), "Wrong scored targets or floor")
    return dict(eligible=targets, all_rows=all_rows)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--data", type=Path, required=True)
    opt = ap.parse_args()
    print(json.dumps(report(opt.source, opt.data), indent=2))
