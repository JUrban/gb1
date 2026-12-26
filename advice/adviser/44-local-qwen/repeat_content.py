"""Common physical components for two Astra readings and one strict Qwen layer."""
from collections import Counter
from dataclasses import replace
from itertools import combinations

from paired_regions import layout, link, require
from paired_content import EDITORIAL, METADATA, ROLES, edits, merge, project

NAMES = ("initial", "repeat", "strict")


def components(rows, left, right):
    """Check each partition before taking the transitive closure of both."""
    for side in (left,right):
        link(rows,side)
    size = len(left)
    both = list(left) + [replace(g, number=g.number+size) for g in right]
    for g in link(rows,both):
        a = tuple(i for i in g.regions if i <= size)
        b = tuple(i-size for i in g.regions if i > size)
        require((a and b) if g.rows else (len(a)+len(b)==1), "Incomplete component")
        yield g.rows,a,b


def match_pattern(a,b,q):
    """Partition word/literal agreement without credit for two empty strings."""
    if not (a or b or q):
        return "all_empty"
    if a == b == q:
        return "all_same"
    if a and a == b:
        return "initial_repeat"
    if a and a == q:
        return "initial_strict"
    if b and b == q:
        return "repeat_strict"
    return "no_nonempty_pair"


def add(c, rows, left, right, strict):
    c.update(components=1, proposals=len(rows), initial_regions=len(left), repeat_regions=len(right))
    c.update(multirow=int(len(rows)>1), initial_split=int(len(left)>1), repeat_split=int(len(right)>1))
    readings = [merge([project(r.text,True) for r in side if r.role not in METADATA])
                for side in (left,right)]
    readings.append(merge([project(strict[k],False) for k in rows]))
    flags = set().union(*(p.flags for p in readings))
    flags.update(r.role for r in left+right if r.role in EDITORIAL)
    if any(r.role in METADATA for r in left+right):
        flags.add("nontext")
    for flag in flags:
        c["exclude_"+flag] += 1
    if not flags.intersection({"math","gap","markup","nontext"}):
        c["math_comparable"] += 1
        for name,value in zip(NAMES,readings,strict=True):
            c[name+"_marks"] += value.marks
        for i,j in combinations(range(3),2):
            diff = readings[j].marks-readings[i].marks
            status = "shortfall" if diff<0 else "excess" if diff>0 else "same"
            prefix = NAMES[i]+"_"+NAMES[j]+"_"
            c[prefix+"count_"+status] += 1
            c[prefix+"both_zero"] += int(not readings[i].marks and not readings[j].marks)
    if flags:
        c.update(excluded=1,excluded_proposals=len(rows))
        for name,value in zip(NAMES,readings,strict=True):
            c[name+"_excluded_words"] += len(value.words)
        return
    c.update(eligible=1,eligible_proposals=len(rows))
    for name,value in zip(NAMES,readings,strict=True):
        c[name+"_words"] += len(value.words)
    for attribute in ("literal","words"):
        c[attribute+"_"+match_pattern(*(getattr(v,attribute) for v in readings))] += 1
    for i,j in combinations(range(3),2):
        a,b = readings[i],readings[j]
        prefix = NAMES[i]+"_"+NAMES[j]+"_"
        c[prefix+"exact"] += int(bool(a.literal) and a.literal==b.literal)
        c[prefix+"word_exact"] += int(bool(a.words) and a.words==b.words)
        c[prefix+"denominator"] += max(len(a.words),len(b.words))
        c[prefix+"edits"] += edits(a.words,b.words)


def compare(rows, initial_geometry, initial, repeated_geometry, repeated, strict):
    """Count all shared components and the subset with exactly one record on each side."""
    rows = list(rows)
    require(list(strict) == rows and all(type(k) is int for k in strict), "Wrong local roster")
    result = dict(all=Counter(),single=Counter())
    for name,geom,records in (("initial",initial_geometry,initial),("repeat",repeated_geometry,repeated)):
        require(set(records) == {x.number for x in geom} and all(type(k) is int for k in records),
                "Wrong Astra roster")
        require(all(r.role in ROLES and r.confidence in {"high","medium","low"}
                    and isinstance(r.text,str) for r in records.values()), "Unmapped disposition")
        result[name+"_layout"] = layout(link(rows,geom))
        result[name+"_supplemental"] = Counter()
    for members,a,b in components(rows,initial_geometry,repeated_geometry):
        if not members:
            side = "initial" if a else "repeat"
            rec = initial[a[0]] if a else repeated[b[0]]
            result[side+"_supplemental"].update(regions=1,nontext=int(rec.role in METADATA),
                 nonblank=int(rec.role not in METADATA and bool(rec.text.strip())))
            continue
        left,right = [initial[k] for k in a],[repeated[k] for k in b]
        add(result["all"],members,left,right,strict)
        if len(members)==len(left)==len(right)==1:
            add(result["single"],members,left,right,strict)
    c = result["all"]
    require(c["proposals"] == len(rows) and c["initial_regions"]+result["initial_supplemental"]["regions"]==len(initial)
            and c["repeat_regions"]+result["repeat_supplemental"]["regions"]==len(repeated), "Lost records")
    for c in (result["all"],result["single"]):
        require(c["eligible"]+c["excluded"]==c["components"]
                and c["eligible_proposals"]+c["excluded_proposals"]==c["proposals"], "Lost exclusions")
    return result
