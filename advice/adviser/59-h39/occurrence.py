"""Distinguish a word anywhere on a decoded row from one at the disputed position."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import sys

from by_signs import load_votes
from export_votes import IDS, PANEL
from items import check, digest, prepare, MARK
from overlap import early_tables
from physical import index, locate, verified
from prior import C, gate, position, decide, sources
from assemble import read

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"scripts"))
import h39_upstream as alice

P_PAGES = "ea1c0c25a7f9ef976c2ad84e066d4f579514cf8cda8933aaf1b8a78df6f65fe2"


def check_public(report):
    source = ROOT/"annotations/ms1927/exchange_h39"
    first,second = [json.loads((source/name).read_bytes())
                    for name in ("upstream_first15.json","upstream_q4.json")]
    counts = Counter()
    for label,n in second["all | the first reading"].items():
        if label=="row not located":
            check(n==report["row_support"].get("zero",0)+report["row_support"].get("below_best",0))
            continue
        m = re.fullmatch(r"first reading, the chain's word: (.*); the draft's word: (.*)",label)
        check(m is not None)
        counts[" + ".join(sorted(m.groups()))] += n
    check(counts==report["candidate_status"])
    for arm,values in report["arms"].items():
        rows = (second if arm.startswith("q4_") else first)["all | "+arm]
        check(sum(rows.get("chose "+side,0) for side in ("chain","draft"))==values["decisions"])
        for field,status in (("decoded","decoded row"),("20 best only","20 best only"),
                             ("absent","absent"),("rejected","row not located")):
            suffix = status if field=="rejected" else "that word in the first reading: "+status
            check(sum(rows.get("chose "+s+": "+suffix,0) for s in ("chain","draft"))==values[field])


def original(root,work,placed):
    _,meta = read(work/"incoming")
    names = {}
    for k,(_,name,num,line,_) in meta.items():
        target = placed[k]
        check(target.page==f"A{num:03d}" and target.line==line)
        check(names.setdefault(name,target.page)==target.page and Path(name).name==name)
    check(len(names)==len(set(names.values()))==10)
    out = {}
    hashes = []
    for name,p in sorted(names.items()):
        raw = (root/"data/ms1927/P/readings"/(name+".json")).read_bytes()
        hashes.append(bytes.fromhex(digest(raw)))
        page = json.loads(raw)
        check(Path(page["model"]).parent.name=="f2_joint_a1_p1r6z_s1")
        check(page["vocab_with_1927"] is False and page["lm_with_1927"] is False)
        ls = page["lines"]
        check([l["line"] for l in ls]==list(range(len(ls))))
        out[p] = ls
    check(digest(b"".join(hashes))==P_PAGES)
    return out


def corroboration(masked,lines,r):
    ctx = Counter(alice.words(masked.replace(MARK," ")))
    overlaps = [sum((ctx & Counter(alice.words(line["lm_text"]))).values()) for line in lines]
    if not overlaps[r]:
        return "zero"
    if overlaps[r]<max(overlaps):
        return "below_best"
    return "tie" if overlaps.count(overlaps[r])>1 else "unique"


def classify(pick,where,both):
    if where==pick:
        return "forced_both" if both else "forced_one"
    if where in ("A","B","other"):
        return "different_here"
    return "unresolved"


def run(root,base,ledger,work):
    anchor = root/base
    items,masks,_ = prepare(work/"packet.tar",PANEL)
    placed = locate(items,index(anchor))
    check(set(placed)==set(IDS))
    tables = early_tables(work)
    readers = {k:tables[k] for k in ("prior_astra_current","prior_strict_current",
                                      "prior_optical_current","ctc_observed")}
    for arm in ("german","ink"):
        k = "q4_"+arm
        report = json.loads((ROOT/"annotations/ms1927/exchange_h39/adviser"/(k+".json")).read_bytes())
        raw = (work/"returns"/arm/(k+".tsv")).read_bytes()
        check(digest(raw)==report["tsvs"][k]["sha256"])
        readers[k] = load_votes(work/"returns",arm)
    prior = sources(root,base,ledger)
    _,pins = gate.sealed(anchor/"transfer-optical",gate.order())
    rows = {}
    for page in {p.page for p in placed.values()}:
        doc = json.loads(verified(root/gate.inputs(base,page)["optical"],pins[page]))
        lines = doc["lines"]
        check([l["line"] for l in lines]==list(range(len(lines))))
        rows[page] = lines
    a1 = original(root,work,placed)
    result = {}
    for label,lines in (("P",a1),("local",rows)):
        result[label] = measure(items,masks,placed,readers,lines,prior if label=="local" else None)
    check_public(result["P"])
    return result


def measure(items,masks,placed,readers,rows,prior):
    checks = Counter()
    masked_checks = Counter()
    status = Counter()
    out = defaultdict(Counter)
    universal = Counter()
    for uid,it in items.items():
        s = placed[uid]
        lines,r = rows[s.page],s.line
        how = corroboration(it.text,lines,r)
        checks[how] += 1
        masked_checks[corroboration(masks[uid],lines,r)] += 1
        accepted = alice.located(it.text,lines,r)
        check(accepted==(how in ("tie","unique")))
        present = alice.upstream(dict(zip("AB",it.pair)),lines,r)
        candidates = [v for v in "AB" if present[v]=="decoded row"]
        if accepted:
            status[" + ".join(sorted(present.values()))] += 1
        seq = C.project(lines[r]["lm_text"],False).words
        j,both = position(masks[uid],seq)
        at = decide(j,it.pair,seq)
        expected = at if at in ("A","B","other") else "missing"
        if prior is not None:
            check(seq==prior[s.page,s.line]["optical"] and expected==readers["prior_optical_current"][uid])
        if accepted:
            universal["both_candidates" if len(candidates)==2 else
                      "one_candidate" if candidates else "neither_candidate"] += 1
            for v in candidates:
                universal[classify(v,at,both)] += 1
        for arm,votes in readers.items():
            v = votes[uid]
            if v not in ("A","B"):
                continue
            c = out[arm]
            c["decisions"] += 1
            if not accepted:
                c["rejected"] += 1
            elif v in candidates:
                c["decoded"] += 1
                c[classify(v,at,both)] += 1
            else:
                c[present[v]] += 1
    for v in out.values():
        check(v["decoded"]==sum(v[k] for k in ("forced_both","forced_one","different_here","unresolved")))
        check(v["decisions"]==sum(v[k] for k in ("decoded","20 best only","absent","rejected")))
    return dict(row_support=checks,all_disputes_masked=masked_checks,
                candidate_status=status,all_decoded=universal,arms=out)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for k in ("root","base","ledger","work"):
        cli.add_argument(k,type=Path)
    print(json.dumps(run(**vars(cli.parse_args())),sort_keys=True,indent=2))
