#!/usr/bin/env python
"""How many witnesses are there for a word?  Votes of several readers on the 135 development disputes of H39,
set side by side: each reader's sides, every pair's agreement, and the places where a group is of one mind.

    h39_witnesses.py KEY NAME=SOURCE [NAME=SOURCE ...] [--group NAME,NAME,...]... [--out JSON]

KEY      the private scoring table (item, packet, draft side, H39 answer, H39 certainty, kind of difference); its
         fourth column is itself a reader: the Opus referee of H39, here under the name `H39`.
SOURCE   a table `item<TAB>vote` with a header (votes A, B, other, neither, unclear, unstable, missing, tie), or
         reader folders joined by commas, each with an `answers.tsv` (item, A / B / neither / cannot tell, ...).
--group  names whose common verdict is counted: places where all of them chose a side and the same one.

Counts only: no item, no side by letter, no word.  "draft" is the word of the 1927 working draft, "chain" the word
of the chain's reading; the draft is a working transcription, not a truth.
"""
import argparse, collections, itertools, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h39_exchange_score import ENDING, SIDES, read_key, read_votes, towards  # noqa: E402


def votes_from_answers(folders, key):
    v = {}
    for f in folders:
        for l in open(os.path.join(f, "answers.tsv"), encoding="utf-8", errors="replace"):
            c = l.rstrip("\n").split("\t")
            if len(c) >= 2 and c[0].strip() in key:
                a = c[1].strip().strip("`* ").lower()
                v[c[0].strip()] = "A" if a == "a" else "B" if a == "b" else "neither" if a.startswith("neither") else "unclear"
    return {i: v.get(i, "missing") for i in key}


def load(source, key):
    if os.path.isfile(source):
        return read_votes(source, key)
    return votes_from_answers(source.split(","), key)


def tally(key, v, items):
    c = collections.Counter(towards(v[i], key[i]) for i in items)
    return {k: c.get(k, 0) for k in ("draft", "chain", "no side")}


def pair(key, v, w, items):
    both = [i for i in items if v[i] in SIDES and w[i] in SIDES]; same = [i for i in both if v[i] == w[i]]
    return {"both chose a side": len(both), "the same side": len(same), "the same side: draft": sum(towards(v[i], key[i]) == "draft" for i in same),
            "the same side: chain": sum(towards(v[i], key[i]) == "chain" for i in same)}


def of_one_mind(key, arms, names, items):
    c = collections.Counter()
    for i in items:
        t = [towards(arms[n][i], key[i]) for n in names]
        c["all for the draft's word" if set(t) == {"draft"} else "all for the chain's word" if set(t) == {"chain"} else
          "sides chosen by all, not the same" if "no side" not in t else "some without a side, the others of one mind" if len(set(t) - {"no side"}) == 1 else
          "nobody chose a side" if set(t) == {"no side"} else "some without a side, the others not of one mind"] += 1
    return dict(sorted(c.items()))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("key"); ap.add_argument("arms", nargs="+"); ap.add_argument("--group", action="append", default=[]); ap.add_argument("--out")
    a = ap.parse_args(); key = read_key(a.key)
    arms = collections.OrderedDict(H39={i: {"cannot tell": "unclear"}.get(k["h39"], k["h39"]) for i, k in key.items()})
    for s in a.arms:
        n, src = s.split("=", 1); arms[n] = load(src, key)
    subs = collections.OrderedDict(all=list(key)); subs["endings"] = [i for i in key if key[i]["kind"] == ENDING]; subs["others"] = [i for i in key if key[i]["kind"] != ENDING]
    res = collections.OrderedDict()
    for sn, items in subs.items():
        r = res[sn] = collections.OrderedDict(items=len(items)); r["sides"] = {n: tally(key, v, items) for n, v in arms.items()}
        for n, t in r["sides"].items():
            print(f"{sn} | {n}: draft {t['draft']}, chain {t['chain']}, no side {t['no side']}")
        r["pairs"] = {}
        for n, m in itertools.combinations(arms, 2):
            p = r["pairs"][f"{n} ~ {m}"] = pair(key, arms[n], arms[m], items)
            print(f"{sn} | {n} ~ {m}: the same side at {p['the same side']} of {p['both chose a side']} (draft {p['the same side: draft']}, chain {p['the same side: chain']})")
        r["groups"] = {}
        for g in a.group:
            names = g.split(","); o = r["groups"][g] = of_one_mind(key, arms, names, items)
            print(f"{sn} | group {g}: " + ", ".join(f"{k} {v}" for k, v in o.items()))
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
