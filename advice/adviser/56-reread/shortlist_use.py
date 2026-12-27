"""Did accepted edits use the lists? Post hoc, offline, aggregates only."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from shortlist import ARMS, check, decode, digest, inputs, projection, run
from shortlist_score import word_edits, words, bounds, classes


def agreement(versions,a):
    check(versions[a]!=versions["parent"])
    others = [b for b in ARMS if b!=a]
    return ("all" if all(versions[b]==versions[a] for b in others) else
            "alone" if all(versions[b]!=versions[a] for b in others) else "two")


def shared(versions):
    """Keep the original unless at least two of the three results give the identical row."""
    votes = Counter(versions[a] for a in ARMS)
    return next((v for v,n in votes.items() if n>=2),versions["parent"])


def gain(ref,versions,available):
    """Count gains and losses by word across optimal paths, retaining row identity upstream."""
    groups = Counter()
    for w in set(ref)-set(available):
        n = {}
        for a,v in versions.items():
            _,lo,hi = bounds(ref,words(v),{w})
            check(lo==hi)
            n[a] = lo
        check(all(n[a]>=n["parent"] for a in ARMS))
        # Count each additional exact copy, even when its within-row location is tied.
        for j in range(n["parent"],max(n.values())):
            groups["+".join(a for a in ARMS if n[a]>j)] += 1
    return groups


def audit(root,base,ledger,folder):
    cases,pins = inputs(root,base,ledger)
    plan,output,seal = run(cases,pins,folder,"replay")
    recorded = decode(Path(__file__).with_name("shortlist-counts.json").read_bytes())
    check(seal==recorded["replay"] and pins==recorded["parents"])
    records = {a:{} for a in ARMS}
    for job,record in zip(plan["records"],output,strict=True):
        i,a = job["batch"],job["arm"]
        raw = (folder/"calls"/(job["pin"]+".json")).read_bytes()
        check(digest(raw)==record["reply"])
        content = decode(decode(raw)["content"])
        for k,(reading,status) in record["results"].items():
            records[a][i,k] = (reading,status,content[k]["word"])
    refs,optics = {},{}
    for p in {case["page"] for case in cases}:
        original,pin = projection(root/"data",p)
        optics[p] = classes(original)
        body = (root/f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(digest(body)==pin)
        for row in decode(body)["lines"]:
            if row.get("text") and not row.get("approx"):
                refs[p,row["line"]] = row["text"]
    counts = {a:Counter() for a in ARMS}
    hits,consensus = Counter(),Counter()
    for i,case in enumerate(cases):
        p = case["page"]
        for target in case["targets"]:
            k = target["row"]
            ref = refs.get((p,int(k)))
            versions = dict(parent=target["text"],**{a:records[a][i,k][0] for a in ARMS})
            v = shared(versions)
            if v!=versions["parent"]:
                consensus["edits"] += 1
                if ref:
                    consensus["scored"] += 1
                    d = word_edits(ref,v)["errors"]-word_edits(ref,versions["parent"])["errors"]
                    consensus["saved"] += max(0,-d)
                    consensus["lost"] += max(0,d)
                    consensus["with_free_recall"] += int(v==versions["empty"])
            if ref:
                hits.update(gain(words(ref),versions,optics[p][int(k)]))
            for a in ARMS:
                reading,status,w = records[a][i,k]
                if status!="edit":
                    continue
                c = counts[a]
                c["edits"] += 1
                shown = w in target["options"][a]
                c["in_displayed_list"] += int(shown)
                c["in_matched_list"] += int(w in target["options"]["matched"])
                if not ref:
                    continue
                c["scored"] += 1
                d = word_edits(ref,reading)["errors"]-word_edits(ref,versions["parent"])["errors"]
                for key in (agreement(versions,a),"listed" if shown else "unlisted"):
                    c[key] += 1
                    c[key+"_saved"] += max(0,-d)
                    c[key+"_lost"] += max(0,d)
    for a,c in counts.items():
        check(c["edits"]==recorded["all_targets"][a]["edit"])
        for label in ("saved","lost"):
            expected = recorded["comparisons"][a+"_vs_parent"][label]
            check(sum(c[k+"_"+label] for k in ("all","two","alone"))==expected)
            check(sum(c[k+"_"+label] for k in ("listed","unlisted"))==expected)
        check(sum(v for k,v in hits.items() if a in k.split("+"))==recorded["missing"][a+"_gained"])
    consensus["errors"] = recorded["overall"]["metrics"]["parent"]["errors"]-consensus["saved"]+consensus["lost"]
    return dict(counts=counts,shared=consensus,gains_by_row_and_spelling=hits,replay=seal)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("paths",type=Path,nargs=4)
    cli.add_argument("destination",type=Path)
    opt = cli.parse_args()
    result = audit(*(p.resolve() for p in opt.paths))
    with opt.destination.open("x") as f:
        print(json.dumps(result,sort_keys=True,indent=2),file=f)
