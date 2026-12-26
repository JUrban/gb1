"""Reproduce the two sealed studies before measuring partial word overlap."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import notebook_gate as gate
import context_sources as sources
from notebook_panels import panels, pool
from paired_adapter import ROLE_MAP, box, decode, page_counts
from paired_content import Diplomatic, Local, add_component, project
from paired_regions import Region, link, require
from visible_words import compare, retain


def measurements(chunks):
    """Each tuple contains a geometry group, exclusion flag, two Astra projections and two local ones."""
    require(len(chunks)>0, "Empty page")
    tables = defaultdict(Counter)
    for i,(group, excluded, readings, local) in enumerate(chunks):
        require(set(readings)=={"first","context"}, "Wrong Astra layers")
        for layer,(words,stats) in readings.items():
            counts = compare(words,*local)
            counts.update(stats)
            tables[layer].update(counts)
            if group.kind == "single":
                tables[layer+"_single"].update(counts)
            if excluded:
                tables[layer+"_excluded"].update(counts)
            if len(chunks)>1:
                tables[layer+"_rotatable"].update(counts)
                tables[layer+"_shifted"].update(compare(words,*chunks[(i+1)%len(chunks)][3]))
            else:
                tables[layer+"_alone"].update(counts)
            if layer=="first" and words==readings["context"][0]:
                tables["unchanged"].update(counts)
    for c in tables.values():
        delta = c["strict_matched"]-c["first_matched"]
        c["pages_more" if delta>0 else "pages_less" if delta<0 else "pages_tied"] += 1
        c["pages"] += 1
    return dict(tables)


def page(data, revision):
    initial, optical, strict = (decode(data[k]) for k in ("diplomatic","optical","strict"))
    require(initial["page"] == revision["page"], "Different source")
    w,h = initial["image_size"]
    geometry = [Region(r["id"],tuple(r["rows"]),box(r["bbox"],w,h)) for r in initial["lines"]]
    regions = {}
    for k,obj in (("first",initial),("context",revision)):
        require([(r["id"],r["rows"],r["bbox"]) for r in obj["lines"]]==
                [(r["id"],r["rows"],r["bbox"]) for r in initial["lines"]], "Moved record")
        regions[k] = {r["id"]:Diplomatic(r["text"],ROLE_MAP[r["role"]],r["confidence"])
                      for r in obj["lines"]}
    local = {o["line"]:Local(o["lm_text"],q["text"],q["status"])
             for o,q in zip(optical["lines"],strict["lines"],strict=True)}
    chunks = []
    for g in link(local,geometry):
        if not g.rows:
            continue
        c = Counter()
        add_component(c,g,regions["first"],local)
        readings = {k:retain(r[i] for i in g.regions) for k,r in regions.items()}
        projected = [tuple(x for i in g.rows for x in project(getattr(local[i],layer),False).words)
                     for layer in ("first","strict")]
        chunks.append((g,bool(c["excluded"]),readings,projected))
    return measurements(chunks)


def summarize(results, primary):
    totals = {}
    for panel,keys in panels(results).items():
        tables = defaultdict(Counter)
        for k in keys:
            for name,c in results[k].items():
                tables[name].update(c)
        for name,c in tables.items():
            require(c["gain"]+c["shared"]==c["strict_mandatory"] and
                    c["loss"]+c["shared"]==c["first_mandatory"], "Wrong position totals")
            require(c["more"]+c["less"]+c["tied"]==c["components"] and
                    c["pages_more"]+c["pages_less"]+c["pages_tied"]==c["pages"], "Bad partition")
            for side in ("first","strict"):
                require(c[side+"_mandatory"] <= c[side+"_matched"] <= min(c["astra"],c[side+"_words"]),
                        "Overcount")
        for layer in ("first","context"):
            m = primary[panel]
            require(tables[layer]["pages"]==m["pages"] and
                    tables[layer]["components"]==m["all"]["components"] and
                    tables[layer+"_single"]["components"]==m["single"]["components"] and
                    tables[layer+"_excluded"]["components"]==m["all"]["excluded"], "Changed selection")
            for side in ("first","strict"):
                require(tables[layer][side+"_words"]==m["all"][side+"_words"]+m["all"]["excluded_"+side+"_runs"],
                        "Local runs changed")
            for field in ("components","astra","first_words","strict_words"):
                require(tables[layer+"_rotatable"][field]==tables[layer+"_shifted"][field] and
                        tables[layer][field]==tables[layer+"_rotatable"][field]+tables[layer+"_alone"][field],
                        "Shifted control changed")
        totals[panel] = dict(tables)
    return totals


def evaluate(root,base,ledger,original,index):
    """Revalidate the original comparisons and source links before using revised words."""
    main,links = original.read_bytes(),index.read_bytes()
    require(main==Path(__file__).with_name("paired-counts.json").read_bytes(),
            "Expected the published aggregate")
    audit = sources.scan(root,base,ledger)
    require(decode(links)==audit, "Source audit differs")
    pages = gate.order()
    hashes,bindings = gate.prepare(root,base,ledger,pages)
    require(len(hashes)==1041, "Incomplete original")

    def read_page(k):
        paths,binding = bindings[k]
        data = {field:gate.checked(root,name).read_bytes() for field,name in paths.items()}
        require(all(gate.sha(raw)==getattr(binding,key) for key,raw in data.items()),
                "Changed projection")
        return data

    baseline = pool({k:page_counts(k,bindings[k][1],**read_page(k)) for k in pages})
    require(json.loads(json.dumps(baseline))==decode(main), "Primary counts changed")
    results = {}
    for k in pages:
        rev = gate.checked(root,base/"astra-reader"/"revisions"/(k+".json")).read_bytes()
        require(gate.sha(rev)==audit["pages"][k]["revision"], "Changed revision")
        results[k] = page(read_page(k),decode(rev))
    totals = summarize(results,baseline)
    require(gate.complete(ledger,pages)[0]==hashes and original.read_bytes()==main
            and index.read_bytes()==links, "Changed source")
    return totals


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    for name in ("root","base","ledger","original","index"):
        cli.add_argument("--"+name,type=Path,required=True)
    try:
        counts = evaluate(**vars(cli.parse_args()))
    except Exception as exc:
        print("Word counts withheld.",type(exc).__name__,file=sys.stderr)
        sys.exit(1)
    print(json.dumps(counts,sort_keys=True,allow_nan=False,indent=2))
