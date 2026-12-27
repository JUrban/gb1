"""What if completions replaced existing words? Offline evaluator on archived development rows only."""
from collections import Counter, defaultdict
import csv
import json
import subprocess
import tarfile

from read92 import ROOT, ENDINGS, check

STUDY = ROOT/"advice/adviser/91-heads"
RESERVED = {25,45,64,68,85,91,113}
EXAMPLES = {1,12,35,100,120}


def panel():
    for flag,file in [("score","totals.json"),("rows","results.tsv")]:
        check(subprocess.check_output(["node","run.mjs",flag],cwd=STUDY)==(STUDY/file).read_bytes())
    with (STUDY/"results.tsv").open() as f:
        rows = list(csv.DictReader(f,delimiter="\t"))
    check(len(rows)==len({r["id"] for r in rows})==83)
    for i,r in enumerate(rows,1):
        p,j,k = map(int,r["id"].split("."))
        check(int(r["i"])==i and p not in RESERVED|EXAMPLES and min(j,k)>=0)
    return rows


def archive():
    rows = {}
    with tarfile.open(ROOT/"reports/correct_a1_lmb_text_v1.tar.gz") as a, \
            tarfile.open(ROOT/"reports/correct_a1_lmb_look_v1.tar.gz") as b:
        for i in range(3):
            first = json.load(a.extractfile(f"a1_lmb/score_opus_f{i}.json"))["rows"]
            final = json.load(b.extractfile(f"score_look_opus_f{i}.json"))["rows"]
            for x,y in zip(first,final,strict=True):
                key = tuple(x["key"])
                check(key not in rows and all(x[t]==y[t] for t in ("ref","first","key")))
                if key[0] in RESERVED|EXAMPLES:
                    continue
                rows[key] = dict(ref=x["ref"].split(),a1=x["first"].split(),opus_image=y["strict"].split())
    return rows


def costs(a,b):
    v = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q = [i]
        for j,y in enumerate(b,1):
            q.append(min(q[-1]+1,v[j]+1,v[j-1]+int(x!=y)))
        v = q
    return v


def positions(ref,hyp,k):
    """Minimum unit edit distance. None means deletion on at least one best path."""
    check(0<=k<len(ref))
    left = costs(ref[:k],hyp)
    right = costs(ref[k+1:][::-1],hyp[::-1])[::-1]
    d = {None:min(x+1+y for x,y in zip(left,right,strict=True))}
    d.update({j:left[j]+int(ref[k]!=x)+right[j+1] for j,x in enumerate(hyp)})
    best = min(d.values())
    check(best==costs(ref,hyp)[-1])
    return {j for j,v in d.items() if v==best}


def intervention(cards,words,rows,reader,eligible=None):
    result = Counter()
    groups = defaultdict(dict)
    for c,w in zip(cards,words,strict=True):
        p,j,k = map(int,c["id"].split("."))
        r = rows.get((p,j))
        valid = {c["root"]+s for s in ENDINGS}
        check(c["truth"] in valid and (w is None or w in valid))
        if r is None:
            result["no_archive"] += 1
            continue
        a,b = r["ref"],r[reader]
        if a[k:k+1]!=[c["truth"]] or a.count(c["truth"])!=1:
            result["index_not_exact_unique"] += 1
            continue
        loc = positions(a,b,k)
        if len(loc)!=1 or None in loc:
            result["deleted_or_ambiguous"] += 1
            continue
        pos, = loc
        if b[pos] not in valid:
            result["different_family"] += 1
            continue
        if eligible is not None:
            eligible[c["id"]] = b[pos]
        result["eligible"] += 1
        new = w if w else b[pos]
        old_ok,new_ok = b[pos]==a[k], new==a[k]
        result["already_right"] += int(old_ok)
        result["right_after"] += int(new_ok)
        result["fixed"] += int(not old_ok and new_ok)
        result["broken"] += int(old_ok and not new_ok)
        result["changed_miss"] += int(not old_ok and not new_ok and new!=b[pos])
        result["invalid_keep"] += int(w is None)
        check(pos not in groups[p,j])
        groups[p,j][pos] = new
    check(sum(result[k] for k in ("no_archive","index_not_exact_unique","deleted_or_ambiguous",
                                 "different_family","eligible"))==len(cards))
    for addr,updates in sorted(groups.items()):
        r = rows[addr]
        ref,original = r["ref"],r[reader]
        edited = [updates.get(i,t) for i,t in enumerate(original)]
        a,b = costs(ref,original)[-1],costs(ref,edited)[-1]
        result["rows"] += 1
        result["words"] += len(ref)
        result["before_errors"] += a
        result["after_errors"] += b
        result["better_rows"] += int(b<a)
        result["worse_rows"] += int(b>a)
    return result


def compare(cards,choices):
    rows = archive()
    scores,eligible = {},{}
    for r in ("a1","opus_image"):
        eligible[r] = {}
        scores[r] = {k:intervention(cards,v,rows,r,eligible[r]) for k,v in choices.items()}
    shared = eligible["a1"].keys() & eligible["opus_image"].keys()
    common = [c for c in cards if c["id"] in shared]
    same = {key for key in shared if eligible["a1"][key]==eligible["opus_image"][key]}
    part = dict(both_eligible=len(shared),same_word=len(same))
    for k,v in choices.items():
        subset = [w for c,w in zip(cards,v,strict=True) if c["id"] in shared]
        part[k] = {}
        for r in ("a1","opus_image"):
            out = intervention(common,subset,rows,r)
            part[k][r] = {name:out[name] for name in ("already_right","fixed","broken","right_after")}
        part[k]["agreed_words_broken"] = sum(c["id"] in same and eligible["a1"][c["id"]]==c["truth"]
                                              and w is not None and w!=c["truth"]
                                              for c,w in zip(common,subset,strict=True))
    return dict(**scores,intersection=part)


if __name__=="__main__":
    cards = panel()
    print(json.dumps(compare(cards,{a:[c[a] for c in cards] for a in ("left","row","ahead")}),
                     sort_keys=True,indent=2))
