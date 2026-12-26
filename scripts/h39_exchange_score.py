#!/usr/bin/env python
"""Score another reader's votes on the 135 development disputes of H39 against the private scoring table.

    h39_exchange_score.py KEY DIR [--commit JSON] [--tars TAR ...] [--groups TSV] [--out JSON]

KEY     the private table: item, packet, draft side (A or B), H39 answer (A, B, cannot tell, neither), H39 certainty,
        kind of difference.  It never leaves this machine.
DIR     decrypted tables, one `NAME.tsv` an arm, header `item<TAB>vote`, 135 lines in item order.  A vote is A or B
        (a side) or one of other, neither, unclear, unstable, missing, tie.
--commit   the sender's commitments ({NAME: {"sha256": ...}}): every table is checked against it before it is read.
--tars     the private packets (dNN/locations.tsv): which items stand alone on their row of the manuscript.
--groups   the sender's table item<TAB>group<TAB>production (how the two words could share signs).  (This split was
           added after the tables were opened, when the layout of that table was seen: it adds subsets and changes
           no count of the other subsets.)

Each dispute sets a word of the chain's reading against a word of the 1927 working draft; one of A, B is the draft's
word ("draft"), the other the chain's ("chain").  This script prints counts and nothing else: no item, no side, no word.
The draft is a working transcription, not a truth: "with the draft" is agreement with it and no more.
"""
import argparse, collections, csv, hashlib, io, json, os, sys, tarfile

SIDES = ("A", "B"); OTHER = ("other", "neither", "unclear", "unstable", "missing", "tie")
ENDING = "same stem, other ending"


def read_key(path):
    rows = list(csv.reader(open(path, encoding="utf-8"), delimiter="\t"))
    assert rows[0][:6] == ["item", "packet", "draft side", "H39 answer", "H39 certainty", "kind of difference"], rows[0]
    key = collections.OrderedDict((r[0], dict(packet=r[1], draft=r[2], h39=r[3], kind=r[5])) for r in rows[1:])
    assert all(k["draft"] in SIDES for k in key.values())
    return key


def read_votes(path, key):
    rows = list(csv.reader(open(path, encoding="utf-8"), delimiter="\t"))
    assert rows[0] == ["item", "vote"], f"{path}: header {rows[0]}"
    assert [r[0] for r in rows[1:]] == list(key), f"{path}: items are not the {len(key)} of the key, in order"
    assert all(r[1] in SIDES + OTHER for r in rows[1:]), f"{path}: a vote outside the agreed words"
    return {r[0]: r[1] for r in rows[1:]}


def towards(vote, k):
    """draft, chain, or no side."""
    return "no side" if vote not in SIDES else "draft" if vote == k["draft"] else "chain"


def alone_on_row(tars):
    """item -> True when no other item of the four packets lies on the same row of the same photograph."""
    loc = {}
    for t in tars:
        with tarfile.open(t) as tf:
            for n in tf.getnames():
                if n.endswith("locations.tsv"):
                    rows = list(csv.reader(io.StringIO(tf.extractfile(n).read().decode("utf-8")), delimiter="\t"))
                    h = rows[0]; i, p, r = h.index("item"), h.index("photograph"), h.index("row")
                    loc.update({x[i]: (x[p], x[r]) for x in rows[1:]})
    n = collections.Counter(loc.values())
    return {it: n[v] == 1 for it, v in loc.items()}


def score(key, votes, subsets):
    """Counts for one arm.  subsets: name -> set of items."""
    out = collections.OrderedDict()
    for name, items in subsets.items():
        c = collections.Counter(); items = [i for i in key if i in items]
        for i in items:
            k = key[i]; v = votes[i]; mine = towards(v, k); h = towards(k["h39"], k)
            c["items"] += 1; c[f"vote: {'a side' if v in SIDES else v}"] += 1; c[f"towards: {mine}"] += 1
            if v in SIDES and k["h39"] in SIDES:
                c["both chose a side"] += 1; c["both chose a side: the same side"] += v == k["h39"]
            # the paired check on choices of the draft's word, against the referee of H39
            c["draft chosen here, not by the H39 referee (gain)"] += mine == "draft" and h != "draft"
            c["draft chosen by the H39 referee, not here (loss)"] += h == "draft" and mine != "draft"
            c["draft chosen by both"] += mine == "draft" and h == "draft"
            if mine != "no side" and h != "no side":
                c["both chose a side: gain"] += mine == "draft" and h == "chain"; c["both chose a side: loss"] += mine == "chain" and h == "draft"
            if h == "no side":
                c[f"where the H39 referee chose no side: {mine}"] += 1
        out[name] = dict(sorted(c.items()))
    return out


def subsets_of(key, alone=None, groups=None):
    s = collections.OrderedDict(); s["all"] = set(key)
    s["endings"] = {i for i, k in key.items() if k["kind"] == ENDING}; s["others"] = set(key) - s["endings"]
    if alone:
        s["alone on its row"] = {i for i in key if alone.get(i)}; s["shares a row"] = {i for i in key if i in alone and not alone[i]}
    for g in sorted(set((groups or {}).values())):
        s[f"group {g}"] = {i for i in key if groups.get(i) == g}
    return s


def referee_by_subset(key, subsets):
    """What the referee of H39 itself chose, by subset: chain, draft, no side."""
    return {n: dict(sorted(collections.Counter(towards(key[i]["h39"], key[i]) for i in key if i in items).items())) for n, items in subsets.items()}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("key"); ap.add_argument("dir"); ap.add_argument("--commit"); ap.add_argument("--tars", nargs="*")
    ap.add_argument("--groups"); ap.add_argument("--out"); a = ap.parse_args()
    key = read_key(a.key); print(f"scoring table: {len(key)} items; sha256 {hashlib.sha256(open(a.key, 'rb').read()).hexdigest()}")
    alone = alone_on_row(a.tars) if a.tars else None
    groups = None
    if a.groups:
        g = list(csv.reader(open(a.groups, encoding="utf-8"), delimiter="\t")); assert g[0][:2] == ["item", "group"], g[0]
        # group and, within it, whether the two words could share a sign sequence (any production but `apart`)
        groups = {r[0]: r[1] + (", apart" if len(r) > 2 and r[2] == "apart" else ", could share signs" if len(r) > 2 else "") for r in g[1:]}
        # the sender's finer column, counted for the referee only
        fine = collections.Counter((r[2] if len(r) > 2 else "-", towards(key[r[0]]["h39"], key[r[0]])) for r in g[1:] if r[0] in key)
    subs = subsets_of(key, alone, groups); res = collections.OrderedDict()
    print("subsets: " + "; ".join(f"{n} {len(v)}" for n, v in subs.items()))
    res["the referee of H39"] = referee_by_subset(key, subs)
    for n, c in res["the referee of H39"].items():
        print(f"H39 referee | {n}: " + ", ".join(f"{k} {v}" for k, v in c.items()))
    if a.groups:
        for (p, t), v in sorted(fine.items()):
            print(f"H39 referee | production {p}: {t} {v}")
        res["the referee of H39, by production"] = {f"{p}: {t}": v for (p, t), v in sorted(fine.items())}
    commit = json.load(open(a.commit)) if a.commit else None; ok = 0
    arms = sorted(f[:-4] for f in os.listdir(a.dir) if f.endswith(".tsv") and f[:-4] != "production")
    for arm in arms:
        p = os.path.join(a.dir, arm + ".tsv")
        if commit is not None:
            assert hashlib.sha256(open(p, "rb").read()).hexdigest() == commit[arm]["sha256"], f"{arm}: not the committed table"; ok += 1
        res[arm] = score(key, read_votes(p, key), subs)
        for n, c in res[arm].items():
            print(f"{arm} | {n}: " + ", ".join(f"{k} {v}" for k, v in c.items()))
    if commit is not None:
        print(f"tables that are the committed ones: {ok} of {len(arms)}")
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
