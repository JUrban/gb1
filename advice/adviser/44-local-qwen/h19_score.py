"""Reproduce the two independent outline readings from the six matched development folders."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from h19_agreement import agreement
from h19_gallery import cue
from h19_packet import FOLDERS, IDS, SHEETS, digest, git, require, resources

KEY_REV = "605f0c4922d2674e45eac429fd12813fad022e16"
KEYS = dict(set_a="0e418eee501a0b22d035193f1e44f553c8df00230534220f88b715edb899920c",
            set_c="fe8d1c77d2ac1a93b7c2f9230618a3a521fb69e7d6291392602ac86d11128fb3")
OPUS = "a32cbef97929bc8acbfc74f265839af7ef69caa3cd808f8252a04080b910d7a1"
SOL = "207a2185cd8ee30600fd8c887215952fdf31646962d9aed1f0b401280a3754a2"
HEADINGS = "27f2f253368cf603f7f542ef31159709961a64a00de1dd5645084497f3264e56"
KINDS = {"control": 16, "reversed": 50, "h-true": 33, "t-true": 33}
READERS = ("sol", "opus")


def source(name):
    return git("show", KEY_REV+":"+SHEETS+"/"+name)


def truth():
    items = resources()
    labels = {}
    for folder, fingerprint in KEYS.items():
        raw = source("KEY_"+folder+".json")
        require(digest(raw) == fingerprint, "Key differs from original commitment")
        for r in json.loads(raw):
            judge, number = r["id"].split("-")
            path = f"{folder}/judge_{judge}/items/{number}.png"
            require(path not in labels and items[path] == (r["cand"]["A"], r["cand"]["B"]),
                    "Choices not aligned")
            first = "reading" if folder == "set_a" else "true"
            other = "reference" if r["kind"] == "reversed" else "decoy"
            require(set(r["role"].values()) == {first, other}, "Unexpected label pair")
            labels[path] = r["kind"], next(k for k in ("A", "B") if r["role"][k] == first)
    require(labels.keys() == items.keys() and Counter(t[0] for t in labels.values()) == KINDS,
            "Incomplete answer key")
    return labels


def choices(reader):
    data, hashes = {}, []
    for folder in FOLDERS:
        file = folder+("/answers.tsv" if reader == "sol" else "/answers_opus.tsv")
        raw = source(file)
        hashes.append(digest(raw)+("  "+file if reader == "sol" else "")+"\n")
        rows = [line.split("\t") for line in raw.decode().splitlines()]
        require(sorted(r[0] for r in rows) == list(IDS), "Missing or duplicate answer")
        for i, pick, confidence, *_ in rows:
            require(pick in ("A", "B", "lost", "neither", "same") and 0 <= int(confidence) <= 100,
                    "Unknown choice")
            data[folder+"/items/"+i+".png"] = pick
    require(digest("".join(hashes).encode()) == (SOL if reader == "sol" else OPUS), "Reader hash mismatch")
    return data


def role(choice, primary):
    if choice not in ("A", "B"):
        return "undecided"
    return "primary" if choice == primary else "secondary"


def scores(rows, reader):
    counts = Counter(r[reader] for r in rows)
    return [counts[c] for c in ("primary", "secondary", "undecided")]


def section(rows):
    a, b, u = scores(rows, "cue")
    subgroup = {name: [r for r in rows if r["cue"] == name] for name in ("secondary", "undecided")}
    return dict(n=len(rows), heading=[a, b, u], fair_tie_expectation=a+u/2,
                sides={k: scores(rows, k) for k in READERS},
                where_heading_secondary={k: scores(subgroup["secondary"], k) for k in READERS},
                where_heading_tied={k: scores(subgroup["undecided"], k) for k in READERS})


def solve(headings):
    raw = headings.read_bytes()
    require(digest(raw) == HEADINGS, "Different heading assignments")
    table = json.loads(raw)
    labels = truth()
    answers = {k: choices(k) for k in READERS}
    require(labels.keys() == table.keys() and all(v.keys() == labels.keys() for v in answers.values()),
            "Different sheet rosters")
    evidence = []
    for path, (kind, primary) in labels.items():
        pair = table[path]
        require(cue(pair["A"], pair["B"]) == pair["pick"], "Wrong heading choice")
        evidence.append(dict(kind=kind, cue=role(pair["pick"], primary),
                             **{k: role(v[path], primary) for k, v in answers.items()}))
    results = {kind: section([r for r in evidence if r["kind"] == kind]) for kind in KINDS}
    results["planted"] = section([r for r in evidence if r["kind"].endswith("-true")])
    rename = dict(primary="chain", secondary="transcription", undecided="undecided")
    results["agreement"] = agreement([(rename[r["opus"]], rename[r["sol"]]) for r in evidence
                                      if r["kind"] == "reversed"])
    return results


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--headings", type=Path, required=True)
    print(json.dumps(solve(p.parse_args().headings), indent=2, sort_keys=True))
