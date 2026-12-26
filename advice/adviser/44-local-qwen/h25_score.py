"""Audit the planted neither study, keeping substitutions and identical repeats separate."""
from collections import Counter
import json

import h19_score
import h20_score
from h25_packet import FOLDERS, SHEETS, digest, git, require, resources

REV = "ec45db1015b1b5143410c19d737d014cdeaa0f69"
KEY = "3dc9765ee89b81508db253826dbfe8d3b81a1124b9b85b057cdec61764141fd0"
OPUS = "dec228d32f7d302e2cb46f394fd99c8cb6dd3de3cc7912036659deedb782b2b2"
SOL = "a2cb18fcce972ef740f64679819912ecd45f437f670c329426faafd9b72f0801"
READERS = ("opus", "sol")
SIDES = ("A", "B")


def source(name):
    return git("show", REV+":"+SHEETS+"/"+name)


def position(identifier):
    judge, i = identifier.split("-")
    group = dict(n="n", h="b", r="a", p="c")[judge[0]]
    return f"set_{group}/judge_{judge}/items/{i}.png"


def truth():
    pairs = resources()
    raw = source("KEY_set_n.json")
    require(digest(raw) == KEY, "Different key")
    before = {**h19_score.truth(), **h20_score.truth()[0]}
    prior_words = {**h19_score.resources(), **h20_score.resources()}
    table = {}
    for r in json.loads(raw):
        path = position(r["id"])
        positive = r["kind"] == "positive"
        old = position(r["source_id"] if positive else r["orig_id"])
        require(path in pairs and path not in table and r["kind"] in ("positive", "replaced"), "Bad address")
        require(prior_words[old] == pairs[path] == tuple(r["cand"][x] for x in SIDES), "Changed candidate pair")
        roles = ("true", "decoy") if positive else ("reading", "reference")
        require(set(r["role"]) == set(SIDES) and set(r["role"].values()) == set(roles), "Invalid roles")
        primary = next(k for k in SIDES if r["role"][k] == roles[0])
        kind, first = before[old]
        require(first == primary and (kind in ("h-true", "t-true") if positive else
                kind in ("different", "part", "reversed")), "Different source type or orientation")
        prior = h20_score.source if old.startswith("set_b/") else h19_score.source
        for part in ("items", "target", "gallery"):
            current = source(path.replace("/items/", "/"+part+"/"))
            earlier = prior(old.replace("/items/", "/"+part+"/"))
            require((current == earlier) == (positive or part == "gallery"), "Unexpected sheet difference")
        table[path] = (old, primary, "positive" if positive else r["group"])
    require(table.keys() == pairs.keys() and len({v[0] for v in table.values()}) == 56 and
            Counter(v[2] for v in table.values()) == dict(positive=24, confusable=14, distant=18),
            "Wrong roster")
    return table


def choices(reader):
    payload = bytearray()
    votes = {}
    for folder, count in FOLDERS.items():
        name = folder+("/answers.tsv" if reader == "sol" else "/answers_opus.tsv")
        data = source(name)
        payload.extend((digest(data)+"  "+name+"\n").encode() if reader == "sol" else data)
        rows = [s.split("\t") for s in data.decode().splitlines()]
        require(sorted(r[0] for r in rows) == [f"{i:02}" for i in range(1, count+1)], "Invalid roster")
        for i, choice, confidence, *_ in rows:
            require(choice in SIDES+("neither", "lost", "same") and 0 <= int(confidence) <= 100, "Invalid vote")
            votes[folder+"/items/"+i+".png"] = choice, int(confidence)
    require(digest(payload) == (SOL if reader == "sol" else OPUS), "Reader hash mismatch")
    return votes


def table(pairs, names):
    counts = Counter(pairs)
    require(all(x in names and y in names for x,y in counts), "Unknown category")
    return dict(order=names, matrix=[[counts[x,y] for y in names] for x in names])


def summary(rows, threshold):
    result = {}
    for who in READERS:
        votes = [(r[who], r["group"], r["primary"]) for r in rows if r[who+"_score"] >= threshold]
        def category(pick, group, primary):
            if pick not in SIDES:
                return pick
            labels = ("true", "decoy") if group == "positive" else ("chain", "transcription")
            return labels[int(pick != primary)]
        result[who] = dict(retained=len(votes), counts=Counter(category(*v) for v in votes))
    return dict(total=len(rows), readers=result,
                paired=table((tuple(r[w] in SIDES and r[w+"_score"] >= threshold for w in READERS)
                              for r in rows), (True, False)))


def transitions(rows, who):
    def kind(v, p):
        return ("first" if v == p else "second") if v in SIDES else "open"
    return table(((kind(r["prior_"+who], r["primary"]), kind(r[who], r["primary"])) for r in rows),
                 ("first", "second", "open"))


def solve():
    pairs = truth()
    current = {who: choices(who) for who in READERS}
    earlier = {who: {**h19_score.choices(who), **h20_score.choices(who)} for who in READERS}
    rows = []
    for path, (old, primary, group) in pairs.items():
        row = dict(primary=primary, group=group)
        for who in READERS:
            row[who], row[who+"_score"] = current[who][path]
            row["prior_"+who] = earlier[who][old]
        rows.append(row)
    result = {}
    for name in ("positive", "replaced", "confusable", "distant"):
        selected = [r for r in rows if r["group"] == name or (name == "replaced" and r["group"] != "positive")]
        result[name] = dict(all_votes=summary(selected, 0), high=summary(selected, 90),
                            repeats={w: transitions(selected,w) for w in READERS},
                            both_same_word=sum(r["sol"] == r["opus"] in SIDES for r in selected))
    for label in ("all_votes", "high"):
        for who in READERS:
            pos = result["positive"][label]["readers"][who]
            neg = result["replaced"][label]["readers"][who]["counts"]
            pos["joint_pass"] = pos["counts"]["true"] >= 18 and neg["chain"]+neg["transcription"] <= 8
    return result


if __name__ == "__main__":
    print(json.dumps(solve(), indent=2, sort_keys=True))
