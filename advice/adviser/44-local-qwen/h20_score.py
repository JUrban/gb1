"""Audit the set B commitments and compare Sol and Opus at the original 81 addresses."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from h19_gallery import cue
from h19_score import READERS, role
from h20_packet import FOLDERS, SHEETS, digest, git, read, require, resources
from h20_strata import conditional
from h20_summary import CLASSES, report

RELEASE = "01c3a0378faebc6167d12646142ae4f2cb772dae"
KEY = "ecaee4b2319c445ea6def38034d53d61d560186d9cf5250bd46b800be14eea66"
SOL = "2687ee8fe92088cab2bf5705975ab99785da5751b3a1862d9dd4bcdbf27081b4"
OPUS = "1238e6888496f9ad90f742439da05e79be9573c619aa7d298b614d774e1a8dcd"
HEADINGS = "978010877f972c075e96378087e9570b130ff03b5c0a321015953665fa936e10"


def source(name):
    return git("show", RELEASE+":"+SHEETS+"/"+name)


def truth():
    items = resources()
    pages = json.loads(read("MANIFEST.json"))["set_b"]["target_pages"]
    raw = source("KEY_set_b.json")
    require(digest(raw) == KEY, "Key commitment mismatch")
    labels, folds, page_fold = {}, {}, {}
    for entry in json.loads(raw):
        judge, number = entry["id"].split("-")
        path = f"set_b/judge_{judge}/items/{number}.png"
        require(path in items and path not in labels and items[path] == tuple(entry["cand"][x] for x in "AB"),
                "Unaligned key")
        roles = entry["role"]
        require(set(roles) == {"A", "B"} and set(roles.values()) == {"reading", "reference"}, "Role error")
        labels[path] = (entry["kind"], "A" if roles["A"] == "reading" else "B")
        p, fold = entry["page"], entry["fold"]
        require(p in pages and fold in (0, 1, 2) and page_fold.setdefault(p, fold) == fold, "Fold mismatch")
        folds[path] = fold
    require(items.keys() == labels.keys() and sorted(page_fold) == pages and
            Counter(k for k, _ in labels.values()) == CLASSES, "Wrong sample")
    return labels, folds


def choices(reader):
    require(reader in READERS, "Invalid reader")
    signed = bytearray()
    data = {}
    for folder, n in FOLDERS.items():
        name = folder+("/answers.tsv" if reader == "sol" else "/answers_opus.tsv")
        raw = source(name)
        signed.extend((digest(raw)+"  "+name+"\n").encode() if reader == "sol" else raw)
        rows = [r.split("\t") for r in raw.decode().splitlines()]
        require(sorted(r[0] for r in rows) == [f"{i:02}" for i in range(1, n+1)], "Wrong answer roster")
        for i, pick, confidence, *_ in rows:
            require(pick in ("A", "B", "lost", "neither", "same") and 0 <= int(confidence) <= 100,
                    "Unknown choice")
            data[folder+"/items/"+i+".png"] = pick
    require(digest(signed) == (SOL if reader == "sol" else OPUS), "Reader hash mismatch")
    return data


def solve(headings):
    raw = headings.read_bytes()
    require(digest(raw) == HEADINGS, "Different heading assignments")
    table = json.loads(raw)
    labels, folds = truth()
    answers = {k: choices(k) for k in READERS}
    require(labels.keys() == table.keys() and all(v.keys() == labels.keys() for v in answers.values()),
            "Different sheet rosters")
    evidence = []
    for path, (kind, primary) in labels.items():
        pair = table[path]
        require(cue(pair["A"], pair["B"]) == pair["pick"], "Wrong heading choice")
        evidence.append(dict(kind=kind, chain=primary, fold=folds[path], cue=role(pair["pick"], primary),
                             **{k: role(v[path], primary) for k, v in answers.items()}))
    result = report(evidence)
    for name, part in result["groups"].items():
        extra = conditional([r for r in evidence if r["kind"] == name])
        original = part["agreement"]["common_decisions"]
        require(all(extra[k] == original[k] for k in ("common", "matches")), "Unpaired comparisons")
        part["conditional"] = extra
    return result


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--headings", type=Path, required=True)
    print(json.dumps(solve(p.parse_args().headings), indent=2, sort_keys=True))
