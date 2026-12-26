"""Count H39 pairs that can coincide in the existing b1 sign encoder. Aggregates only."""
import argparse
from collections import Counter
from dataclasses import dataclass
import importlib.util
import json
from pathlib import Path
import re
import warnings

from export_votes import PANEL, IDS
from items import check, ending, prepare
from physical import index, locate, verified

PINS = {
    "written_form.py":"356b62542fe1c8ada0c8138031d54979047e7556a42e303862a42c6dc273c721",
    "sigel.tsv":"c3a074aad3b60e8b435f556dfa6e9620505b75e6aeeeac67895f92d3f412922e",
    "affixes.tsv":"d035691e231bb85793a34d2f167058c15d467ac8db10753170caf49dd2b863d1",
}
FREQ = "a5fc13f4efaaf70fd9226d11295fd3cd4c2264852ee1fad22c0abaf64acec8dc"
PRONOUN = re.compile(r"(?:mein|dein|sein|unser|unsr|euer|eur|ihr|welch|solch)(?:e[nmrs]?|[nmrs])?")
KINDS = ("first","one_drops","both_drop","apart","outside")
SHARED = KINDS[:3]


def encoder(data):
    src = data/"agents/sigel"
    for name,pin in PINS.items():
        verified(src/name,pin)
    freq = data/"ext/freq/de_full.txt"
    verified(freq,FREQ)
    spec = importlib.util.spec_from_file_location("b1",src/"written_form.py")
    b1 = importlib.util.module_from_spec(spec)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",ResourceWarning)
        spec.loader.exec_module(b1)
    b1.FREQ = str(freq)
    return b1


@dataclass(frozen=True)
class Forms:
    first: tuple
    dropped: tuple
    all_forms: frozenset
    final_e: bool


def forms(b1,word):
    word = word.lower()
    if not re.fullmatch("[a-zäöüß]+",word):
        return None
    w = word.replace("ß","ss")
    full = [tuple(f.split()) for f in b1.written_form(w)]
    check(full and all(full))
    drop = ()
    if w not in b1.SIGEL and not PRONOUN.fullmatch(w):
        a = b1.analyse(w)
        check(tuple(b1._full(a))==full[0])
        if a["end"]:
            drop = tuple(b1._full(a,end=False))
            check(drop and drop in full)
    return Forms(full[0],drop,frozenset(full),word.endswith("e"))


def relation(x,y,block_e=False):
    if x is None or y is None:
        return "outside"
    if x.first==y.first:
        return "first"
    dx,dy = [() if block_e and t.final_e else t.dropped for t in (x,y)]
    if dx==y.first or dy==x.first:
        return "one_drops"
    if dx and dx==dy:
        return "both_drop"
    return "apart"


def group_summary(rows):
    counts = Counter(k for _,_,k,_,_ in rows)
    per_page = Counter()
    unique = {}
    for page,key,kind,_,_ in rows:
        per_page[page] += int(kind in SHARED)
        check(unique.setdefault(key,kind)==kind)
    n = sum(per_page.values())
    bounds = [n-x for x in per_page.values()]
    return dict(total=len(rows),classes={k:counts[k] for k in KINDS},shared=n,
                block_final_e=sum(b for *_,b,_ in rows),all_b1=sum(f for *_,f in rows),
                unique=len(unique),unique_shared=sum(k in SHARED for k in unique.values()),
                pages=len(per_page),drop_page_shared=[min(bounds),max(bounds)])


def classify(work,base,data):
    model = encoder(data)
    items,_,_ = prepare(work/"packet.tar",PANEL)
    places = locate(items,index(base))
    check(set(places)==set(IDS))
    groups = {"all":[],"endings":[],"others":[]}
    classes = {}
    for uid in IDS:
        pair = tuple(sorted(w.lower() for w in items[uid].pair))
        x,y = (forms(model,w) for w in pair)
        kind = relation(x,y)
        conservative = relation(x,y,True) in SHARED
        broad = bool(x and y and x.all_forms & y.all_forms)
        check(int(conservative)<=int(kind in SHARED)<=int(broad))
        entry = (places[uid].page,pair,kind,conservative,broad)
        group = "endings" if ending(*pair) else "others"
        groups[group].append(entry)
        groups["all"].append(entry)
        classes[uid] = (group,kind)
    check(list(map(len,groups.values()))==[135,71,64])
    return {k:group_summary(v) for k,v in groups.items()},classes


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("work",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("data",type=Path)
    report,_ = classify(**vars(cli.parse_args()))
    print(json.dumps(report,indent=2,sort_keys=True))
