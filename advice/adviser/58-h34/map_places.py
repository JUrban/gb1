"""Bind masked locations to the immutable diplomatic text. No candidate or verdict input."""
import argparse
from collections import Counter
from dataclasses import dataclass
import os
from pathlib import Path
import re
import sys

from export1934 import REPO, PAGES, KEYS, TOP, ROLE_MAP, require, encode, decode, sha
sys.path[:0] = [str(REPO/"scripts/ms1934"),str(REPO/"scripts/ms1927"),str(REPO/"src")]
from compare_rows import spans
from formulas import fnorm
from letters import LETTER
from paired_content import METADATA

EXCHANGE = REPO/"annotations/ms1934/exchange"
LOCATIONS = "3144c4edf29ed3e31ad08fe8688e35fcd14843400223e7e960024b1d8eb252a4"
ADDENDUM = "1f6017632f7a5b701eff5d1b102af1b2e2853acb389fc7985f2ccc6e23f98054"
FROZEN = "c52e59e20532a81cba5df0f95a71d5b0c94f6536b37244b513f16f39e36fd6f1"


def locations():
    body = (EXCHANGE/"h15d_locations.json").read_bytes()
    require(sha(body)==LOCATIONS,"wrong location table")
    doc = decode(body)
    require(doc["schema"]=="gb1-h15d-locations-v1" and doc["addendum_list_sha256"]==ADDENDUM
            and doc["frozen_list_sha256"]==FROZEN,"wrong manifests")
    return doc["rows"]


@dataclass(frozen=True)
class Form:
    region: int
    ordinal: int
    rows: tuple
    letters: tuple  # one boolean per symbol
    flags: tuple

    def pointers(self):
        return [(self.region,self.ordinal,i) for i in range(len(self.letters))]


def fragments(region):
    """Keep offsets, editorial status and letter masks. Drop every actual symbol."""
    text = region["text"]
    parts = spans(text)
    require(parts is not None,"broken expression boundary")
    dollars = []
    for i,c in enumerate(text):
        if c=="$" and (i-len(text[:i].rstrip("\\")))%2==0:
            dollars.append(i)
    for k,raw in enumerate(parts):
        lo,hi = dollars[2*k:2*k+2]
        require(text[lo+1:hi]==raw,"boundary parser mismatch")
        prefix = text[:lo]
        def inside(left,right):
            return prefix.count(left)>prefix.count(right)
        flags = []
        role = ROLE_MAP[region["role"]]
        if role=="cancellation" or inside("⟦","⟧") or "⟦" in raw:
            flags.append("cancelled")
        if role=="addition" or inside("⟨","⟩"):
            flags.append("addition")
        if ("?" in raw or "…" in raw or "[...]" in raw or not raw.strip() or
                (inside("[","]") and "?" in text[hi+1:].split("]",1)[0])):
            flags.append("doubt")
        if "…" in text or "[...]" in text:
            flags.append("region_gap")
        yield Form(region["id"],k+1,tuple(region["rows"]),
                   tuple(bool(LETTER.fullmatch(s)) for s in fnorm(raw)),tuple(flags))


def axes(mask,occ):
    a = len(mask)==occ["symbols"]
    b = sum(mask)==occ["letters"]
    return "both" if a and b else "letters" if b else "symbols" if a else "neither"


def offsets(mask,occ):
    letters = [i for i,v in enumerate(mask) if v]
    axis = axes(mask,occ)
    for i,j in zip(occ["symbol_index"],occ["letter_index"],strict=True):
        if axis=="both" and letters[j]!=i:
            yield None
        elif axis=="letters":
            yield letters[j]
        elif axis in ("both","symbols") and mask[i]:
            yield i
        else:
            yield None


def cuts(forms,occs):
    """A single region may join all expressions of a row. Check every boundary."""
    ordered = sorted(occs,key=lambda x:x["formula"])
    if [o["formula"] for o in ordered]!=list(range(1,ordered[0]["formulas_in_row"]+1)):
        return []
    choices = []
    for f in forms:
        if len(f.rows)<2 or len(f.letters)!=sum(o["symbols"] for o in ordered):
            continue
        start = 0
        bounds = {}
        for o in ordered:
            end = start+o["symbols"]
            mask = f.letters[start:end]
            if axes(mask,o)!="both" or None in offsets(mask,o):
                break
            bounds[o["formula"]] = (start,end)
            start = end
        else:
            choices.append((f,bounds))
    return choices


def select(forms,row,occ):
    """Return kind, contributing spans and slice of the combined sequence."""
    n = occ["formulas_in_row"]
    single = all(len(f.rows)==1 for f in forms)
    if len(forms)==n:
        chosen = forms[occ["formula"]-1]
        if len(chosen.rows)==1:
            return ("direct" if single else "linked"),[chosen],slice(None)
    exact = [f for f in forms if axes(f.letters,occ)=="both" and None not in offsets(f.letters,occ)]
    if len(exact)==1:
        return "unique",[exact[0]],slice(None)
    if len(exact)>1:
        return "ambiguous",[],slice(None)
    if n==1 and single and len(forms)>1 and len({f.region for f in forms})==1:
        return "joined",forms,slice(None)
    choices = cuts(forms,row["occurrences"])
    if len(choices)==1:
        chosen,bounds = choices[0]
        return "split",[chosen],slice(*bounds[occ["formula"]])
    return "unlocated",[],slice(None)


def align(row,doc):
    regions = [r for r in doc["lines"] if row["row"] in r["rows"] and ROLE_MAP[r["role"]] not in METADATA]
    forms = [f for r in regions for f in fragments(r)]
    live = [f for f in forms if "cancelled" not in f.flags]
    points = []
    for occ in row["occurrences"]:
        require(not occ["struck"] and 1<=occ["formula"]<=occ["formulas_in_row"],"unexpected source occurrence")
        kind,parts,section = select(live,row,occ)
        mask = tuple(t for f in parts for t in f.letters)[section]
        refs = [t for f in parts for t in f.pointers()][section]
        axis = axes(mask,occ)
        indexes = offsets(mask,occ)
        for i,j,idx in zip(occ["symbol_index"],occ["letter_index"],indexes,strict=True):
            target = refs[idx] if idx is not None else None
            flags = sorted({v for f in parts for v in f.flags if target and target[:2]==(f.region,f.ordinal)})
            status = "located"
            if target is None:
                status = "unlocated" if axis=="neither" else "conflict"
            elif "doubt" in flags or "cancelled" in flags:
                status = "abstain"
            points.append(dict(formula=occ["formula"],symbol=i,letter=j,kind=kind,axis=axis,
                               flags=flags,target=list(target) if target else None,status=status))
    return dict(group=row["group"],asked=row["asked"],page=row["page"],row=row["row"],
                regions=[r["id"] for r in regions],places=points)

def build(folder):
    requests = locations()
    pages,hashes = {},{}
    for key in PAGES:
        file = folder/f"{key}.json"
        require(not file.is_symlink(),"linked page")
        raw = file.read_bytes()
        page = decode(raw)
        require(set(page)==set(TOP)|{"lines"} and page["page"]==key and page["stage"]=="diplomatic",
                "wrong page")
        require(all(set(r)==set(KEYS) and r["id"]==i and r["role"] in ROLE_MAP
                    for i,r in enumerate(page["lines"],1)),"wrong region schema")
        hashes[key] = sha(raw)
        pages[key] = page
    rows = {}
    seen = set()
    for r in requests:
        page = pages[r["page"]]
        require(page["geometry_sha256"]==r["page_geometry_sha256"] and page["image_size"]==r["image_size"]
                and r["page"]==f'B{r["position"]:03d}' and r["id"] not in rows,"location mismatch")
        rec = align(r,page)
        for point in rec["places"]:
            if point["target"]:
                key = (r["page"],*point["target"])
                require(key not in seen,"reused a target symbol")
                seen.add(key)
        rows[r["id"]] = rec
    require(len(rows)==39 and sum(len(r["places"]) for r in rows.values())==80,"incomplete map")
    return dict(schema="gb1-h15d-map-v1",locations_sha256=LOCATIONS,files=hashes,rows=rows)


def counts(doc):
    for asked in (True,False):
        rows = [r for r in doc["rows"].values() if r["asked"]==asked]
        pts = [s for r in rows for s in r["places"]]
        print("Asked",asked,"rows",len(rows),"places",len(pts),
              "all located",sum(all(p["status"]=="located" for p in r["places"]) for r in rows))
        print("Locations",dict(Counter((s["kind"],s["axis"],s["status"]) for s in pts)))


if __name__=="__main__":
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder",type=Path)
    ap.add_argument("destination",type=Path)
    args = ap.parse_args()
    doc = build(args.folder)
    data = encode(doc)
    with args.destination.open("xb") as f:
        f.write(data)
    print("Map",sha(data))
    counts(doc)
