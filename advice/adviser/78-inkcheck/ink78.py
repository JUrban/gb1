"""Independent H64 replay from public records. No photographs, keys or answers are written to the repo."""
from argparse import Namespace
from collections import Counter
import contextlib
import io
import json
from pathlib import Path
import random
import re
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT/"annotations/scholar_loop/ms2930/inkcheck/h64"
sys.path.insert(0,str(ROOT/"scripts"))
import inkcheck as worker


def archived(score):
    """Translate only the two new reporting details of ec68a30f back to H64's old format."""
    old = "wrong: an outline named where there is none"
    new = old+" (as same beginning)"
    for data in score.values():
        counts = data["counts"]
        added = "outlines called the same sign that are no partner, over all tasks"
        if added in counts:
            assert counts.pop(added)==0
            assert "negative: "+old not in counts
            counts["negative: "+old] = counts.pop("negative: "+new)
            for t in data["tasks"].values():
                if t.get("verdict")==new:
                    assert t["relation"]=="same beginning" and t["kind"]=="negative"
                    t["verdict"] = old
    return score


def replay():
    """Rebuild the assignment and check the published score in a temporary directory."""
    spec = json.loads((DATA/"spec.json").read_bytes())
    rng = random.Random(spec["seed"])
    rng.shuffle(spec["find"])
    found = {}
    seen = Counter()
    for i,task in enumerate(spec["find"],1):
        pool = task["rows"]
        rng.shuffle(pool)
        rows = {k:{s:r.get(s,[]) for s in ("partners","rivals")}
                for k,r in zip("ABC",pool,strict=True)}
        found[f"t{i:02d}"] = dict(id=task["id"],kind=task["kind"],rows=rows)
        seen.update((r["page"],r["row"]) for r in pool)
    rng.shuffle(spec["signs"])
    signs = {f"s{i:02d}":{k:r[k] for k in ("id","expect","absent")}
             for i,r in enumerate(spec["signs"],1)}
    key = dict(find=found,signs=signs)
    assert key==json.loads((DATA/"key.json").read_bytes())
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        shutil.copyfile(DATA/"key.json",folder/"key.json")
        for judge in ("j_opus","j_sonnet"):
            shutil.copytree(DATA/judge,folder/"judges"/judge)
        with contextlib.redirect_stdout(io.StringIO()):
            worker.cmd_score(Namespace(dest=str(folder),show=False))
        result = (folder/"score.json").read_bytes()
        record = (DATA/"score.json").read_bytes()
        assert result==record or archived(json.loads(result))==json.loads(record)
    return key,dict(candidate_slots=seen.total(),distinct_rows=len(seen))


def span(s):
    m = re.fullmatch(r"(\d+)\s*[-–—]\s*(\d+)",s.strip())
    if not m:
        return None
    a,b = map(int,m.groups())
    return (a,b) if a<b else None


def hit(a,b,strict):
    if not a or not b or a[1]<=a[0] or b[1]<=b[0]:
        return False
    overlap = max(0,min(a[1],b[1])-max(a[0],b[0]))
    denominator = (max(a[1],b[1])-min(a[0],b[0]) if strict
                   else min(a[1]-a[0],b[1]-b[0]))
    return 2*overlap>=denominator


def count_matches(expected, reports, strict):
    """Maximum cardinality. A report can cover at most one expected sign."""
    used = {}
    def assign(i,visited):
        e = expected[i]
        for j,(sign,where,_) in enumerate(reports):
            if j in visited or sign!=e["sign"] or not hit(where,e["span"],strict):
                continue
            visited.add(j)
            if j not in used or assign(used[j],visited):
                used[j] = i
                return True
        return False
    return sum(assign(i,set()) for i in range(len(expected)))


def located(t, best, strict):
    if not best or len(best)<3:
        return False
    named,relation = best[1:3]
    if t["kind"]=="negative":
        return named.lower()=="none" and relation.lower()=="none"
    where = named.split(maxsplit=1)
    if len(where)!=2 or where[0] not in t["rows"]:
        return False
    return any(hit(span(where[1]),s,strict) for s in t["rows"][where[0]]["partners"])


def shape(t,best,strict):
    return located(t,best,strict) and (not t["id"].startswith("P1") or best[2]=="same sign")


def p2(earlier,later,expected,strict):
    if not earlier or not later or any(g in ("","A") for g,_,_ in earlier):
        return False
    if any(g=="none" for g,_,_ in earlier) and len(earlier)!=1:
        return False
    if any(g in ("","none") for g,_,_ in later):
        return False
    letters = [(s,r) for g,s,r in later if g=="A"]
    return (len(letters)==1 and hit(letters[0][0],expected,strict)
            and letters[0][1].lower().strip()=="a shorthand outline")


def lines(folder, name):
    return [[x.strip() for x in line.split("\t")] for line in
            (folder/(name+".tsv")).read_text(encoding="utf-8").splitlines() if line.strip()]


def grade(key,folder,strict=False):
    sheet = lines(folder,"best")
    best = {r[0]:r for r in sheet}
    assert len(best)==len(sheet) and best.keys()==key["find"].keys()
    outcomes = {t["id"][:2]:shape(t,best[k],strict) for k,t in key["find"].items()}
    assert set(outcomes)=={"C1","C2","N1","N2","P1","P3"}
    signs = lines(folder,"signs")
    ids = {x["id"][:3]:k for k,x in key["signs"].items()}
    assert {r[0] for r in signs}==key["signs"].keys()
    reports = {}
    for sid in key["signs"]:
        reported = []
        for r in signs:
            if r[0]!=sid:
                continue
            if r[1].lower()=="none":
                reported.append(("none",None,""))
                continue
            label = r[1].strip(" $\x60{}")
            reported.append((label,span(r[2]),r[3]))
        reports[sid] = reported
    later = ids["P2b"]
    mark, = [e["span"] for e in key["signs"][later]["expect"] if e["sign"]=="A"]
    outcomes["P2"] = p2(reports[ids["P2a"]],reports[later],mark,strict)
    controls = sum(outcomes[k] for k in ("C1","C2","N1","N2"))
    found = sum(count_matches(v["expect"],reports[k],strict) for k,v in key["signs"].items())
    n = sum(len(v["expect"]) for v in key["signs"].values())
    return dict(outcomes=outcomes,controls=controls,qualified=controls>=3,signs_found=found,signs_expected=n)


def study():
    key,panel = replay()
    judges = {name:{rule:grade(key,DATA/name,strict) for rule,strict in
              [("half_shorter",False),("half_union",True)]} for name in ("j_opus","j_sonnet")}
    return dict(panel=panel,judges=judges)


if __name__=="__main__":
    print(json.dumps(study(),sort_keys=True,indent=2))
