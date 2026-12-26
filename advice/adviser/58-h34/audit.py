"""Post-H34 sensitivity checks with the original sealed Qwen strict layer. Counts only."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

from export1934 import D, PAGES, decode, encode, require, subset
from receive import MEMBERS, pinned_map, validate, verified
import compare_rows as cr
import notebook_gate as gate
import notebook_checkpoint as ck
import paired_content as C
from visible_words import retain, common

COUNTS = "6b4a8caf0abd52dca686672ab712cf6ec178b5f3f2b7278a8bc778740cbc03cf"
STAGES = (*cr.LAYERS, "qwen")
PAIRS = (("first","text_pass"), ("text_pass","image_pass"), ("image_pass","final"),
         ("first","final"), ("first","qwen"), ("qwen","final"))


def direct_layout(lines, regions, content):
    """E with only explicit row references. Flag multi-row regions separately."""
    links = defaultdict(list)
    for r in regions:
        for i in r.rows:
            links[i].append(r)
    require(set(lines) == set(links), "incomplete direct links")
    counts = Counter()
    for i, line in lines.items():
        la = line["layout"] or dict(struck=None, roles=[])
        struck = "all" if la["struck"]=="all" else "part" if la["struck"] else "none"
        tags = set()
        blank = True
        for r in links[i]:
            a = content[r.number]
            proj = C.project(a.text, True)
            tags.add(a.role)
            tags.update(proj.flags)
            blank &= a.role in C.METADATA or not proj.literal
        counts.update(rows=1, multirow=int(any(len(r.rows)>1 for r in links[i])))
        counts[struck] += 1
        counts[struck+"_cancelled"] += int("cancellation" in tags)
        for tag, match in (("apart",blank), ("insertion","addition" in tags),
                           ("heading",any(content[r.number].role=="heading" for r in links[i]))):
            if tag in la["roles"]:
                counts[tag] += 1
                counts[tag+"_match"] += int(match)
    return counts


def aligned(words, projected):
    """Mandatory pairs from the same reference positions, with duplicates distinguished."""
    result = {}
    for k,x in projected.items():
        n,pairs = common(words,x.words)
        hit = {i for i,_ in pairs}
        require(len(hit)==len(pairs)<=n<=len(words), "bad alignment")
        result[k] = (n,hit)
    return result


def compare_component(out, regions, rows):
    ref = C.merge([C.project(r.text,True) for r in regions if r.role not in C.METADATA])
    versions = {k:C.merge([C.project(row[k],False) for row in rows]) for k in STAGES}
    eligible = (not ref.flags and not any(r.role in C.METADATA|C.EDITORIAL for r in regions)
                and not any(x.flags for x in versions.values()))
    words = retain(regions)[0]
    matches = aligned(words,versions)
    out["population"].update(components=1, retained=len(words), eligible=int(eligible),
                             eligible_runs=len(ref.words) if eligible else 0)
    for k,v in versions.items():
        n,hit = matches[k]
        stats = out[k]
        stats.update(matched=n, mandatory=len(hit), local_runs=len(v.words))
        if eligible:
            stats.update(edits=C.edits(ref.words,v.words), denominator=max(len(ref.words),len(v.words)))
    for a,b in PAIRS:
        (na,ha),(nb,hb) = matches[a],matches[b]
        out[a+"_to_"+b].update(more=int(nb>na), less=int(nb<na),
                                gained=len(hb-ha), lost=len(ha-hb), kept=len(ha&hb))
    orig,local,final = (matches[k][1] for k in ("first","qwen","final"))
    for i in range(len(words)):
        key = "".join(str(int(i in ids)) for ids in (orig,local,final))
        out["mandatory_mask"][key] += 1


def page(rows,dip,qwen,M):
    ids,regions,content = cr.bind(rows,dip,M)
    lines = {row["line"]:row for row in rows["lines"]}
    groups = M.R.link(ids,regions)
    out = defaultdict(Counter)
    out["layout"] = direct_layout(lines,regions,content)
    if rows["layers"]!=list(cr.LAYERS):
        return out
    require(list(qwen)==ids, "wrong local rows")
    for g in groups:
        if g.rows:
            compare_component(out, [content[i] for i in g.regions],
                              [dict(lines[i],qwen=qwen[i]) for i in g.rows])
    for a,b in PAIRS:
        n = out[b]["matched"] - out[a]["matched"]
        out[a+"_to_"+b].update(pages_more=int(n>0),pages_less=int(n<0),pages_tied=int(n==0))
    return out


def check(out,baseline):
    p = out["population"]
    for k in cr.LAYERS:
        v = baseline["visible:"+k]
        require((v["components"],v["retained"],v["matched"],v["mandatory"],v["words"]) ==
                (p["components"],p["retained"],out[k]["matched"],out[k]["mandatory"],out[k]["local_runs"]),
                "H34 visible counts changed")
    for a,b in PAIRS:
        diff = out[a+"_to_"+b]
        require(diff["gained"]+diff["kept"]==out[b]["mandatory"] and
                diff["lost"]+diff["kept"]==out[a]["mandatory"] and
                sum(diff["pages_"+k] for k in ("more","less","tied"))==baseline["pages"]["positions"],
                "inconsistent transition")
    masks = out["mandatory_mask"]
    require(sum(masks.values())==p["retained"], "lost a position")
    for j,k in enumerate(("first","qwen","final")):
        require(sum(v for key,v in masks.items() if key[j]=="1")==out[k]["mandatory"],"wrong counts")
    v = baseline["words_common:first"]
    require(p["eligible"]<=v["eligible"],"too many components")
    if p["eligible"]==v["eligible"]:
        for k in cr.LAYERS:
            src = baseline["words_common:"+k]
            require(all(src[f]==out[k][f] for f in ("edits","denominator")), "changed distances")


def run(root,base,ledger,rows,dip,mapping,counts):
    m = pinned_map(dip,mapping)
    files = {f:(rows/f).read_bytes() for f in MEMBERS}
    validate(files,dip,m)
    baseline = decode(verified(counts,COUNTS))
    order = gate.order()
    hashes,bindings = gate.prepare(root,base,ledger,order)
    require(ck.summary(ck.complete(order),hashes)==decode((D/"complete-notebooks.json").read_bytes()),
            "unexpected checkpoint")
    M = cr.adviser(str(D))
    tables = {name:defaultdict(Counter) for name in cr.PANELS}
    for pos,k in enumerate(PAGES,1):
        paths,binding = bindings[k]
        data = {field:verified(gate.checked(root,path),getattr(binding,field))
                for field,path in paths.items()}
        M.A.page_counts(k,binding,**data)
        doc = subset(decode(data["diplomatic"]))
        require(encode(doc)==verified(dip/(k+".json"),m["files"][k]),"different Astra reading")
        alice = decode(files[f"rows/{k}.json"])
        local = {}
        for a,b,c in zip(alice["lines"],decode(data["optical"])["lines"],
                         decode(data["strict"])["lines"],strict=True):
            require(a["line"]==b["line"]==c["line"] and a["first"]==b["lm_text"],"different optical start")
            local[c["line"]] = c["text"]
        result = page(alice,doc,local,M)
        for name,skip in cr.PANELS.items():
            if pos not in skip:
                for t,r in result.items():
                    if (name=="all_63") == (t=="layout"):
                        tables[name][t].update(r)
    require(gate.complete(ledger,order)[0]==hashes, "changed receipts")
    for name in ("alice_61","outside_repeats_53"):
        check(tables[name],baseline[name])
    q = tables["alice_61"]["qwen"]
    published = decode((D/"visible-counts.json").read_bytes())["1934_alice_61"]["first"]
    require(all(q[k]==published["strict_"+k] for k in ("mandatory","matched"))
            and q["local_runs"]==published["strict_words"],"different Qwen counts")
    return dict(schema="gb1-h34-audit-v1",counts_sha256=COUNTS,counts=tables)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("root","base","ledger","rows","dip","mapping","counts"):
        cli.add_argument("--"+key,type=Path,required=True)
    opt = cli.parse_args()
    try:
        data = encode(run(**vars(opt)))
    except Exception as exc:
        sys.exit("Counts withheld. Verification failed ("+type(exc).__name__+").")
    sys.stdout.buffer.write(data)
