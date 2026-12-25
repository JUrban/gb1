"""Audit Alice's public 1934 file list and provenance at the publication commit, without page data."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
PIN = "d3de090affa78e09e555574f507d4c5dece3c102"
CODE = "9161ecbbea7488243133936ff81a1542a8e9a1b5"
STOP = {24, 42}
ONCE = {1, 2, 3}
CHECK = "c52e59e20532a81cba5df0f95a71d5b0c94f6536b37244b513f16f39e36fd6f1"


def fetch(commit, name):
    return subprocess.check_output(["git", "-C", str(HERE), "show", f"{commit}:{name}"])


def check(test, why):
    if not test:
        raise ValueError(why)


def audit(report, provenance, chain, weights):
    prefix, block = report.split("## Checksums ", 1)
    title, contents, end = block.split("```")
    check(CHECK in title and not end.strip() and contents.startswith("\n"), "checksum section")
    data = contents[1:]
    check(sha256(data.encode()).hexdigest() == CHECK, "list digest differs")
    rows = [re.fullmatch(r"([0-9a-f]{64})  ([^\s]+)", line) for line in data.splitlines()]
    check(len(rows) == 131 and all(rows), "bad checksum row")
    entries = {m[2]: m[1] for m in rows}
    check(len(entries) == len(rows) and list(entries) == sorted(entries), "duplicate or unsorted paths")
    check(sha256(provenance).hexdigest() == entries["PROVENANCE.json"], "public provenance differs")
    p = json.loads(provenance)
    check(p["chain_definition"] == chain and p["code_commit"] == CODE, "wrong code or settings")
    stages = [s["id"] for s in chain["stages"]]
    check(chain["stages"][1]["checkpoint_sha256"] == weights, "different optical checkpoint")
    check(p["repeated_photographs"] == {"22": [24,26], "23": [27], "46": [50], "47": [51]}, "repeats")
    pages = p["pages"]
    check(len(pages) == len({x["name"] for x in pages}) == 63, "physical roster")
    wanted = {"PROVENANCE.json", "pages.json", "text.md"}
    credited = Counter()
    for i, page in enumerate(pages, 1):
        key = f"p{i:03d}"
        path = ("layout_only/" if i in STOP else "")+key+".md"
        check(page["file"] == path and page["run"] == "R1", "position mismatch")
        wanted.add(path)
        if i in STOP:
            check(page["stopped_after"]["stage"] == "layout", "wrong stop")
            wanted.update(f"layout_only/{key}_{s}.json" for s in ("first_reading", "layout"))
        else:
            wanted.add("lists/"+page["name"]+".json")
        expected = stages[:3] if i in STOP else stages[:-1] if i in ONCE else stages
        check(page["stages"] == expected, "wrong stage list")
        credited.update(expected)
    check(set(entries) == wanted, "wrong file inventory")
    run = p["runs"]["R1"]
    check((run["pages"], run["page_images"]) == (61, 63), "wrong counts")
    totals = Counter()
    for name, info in run["stages"].items():
        if "tokens" not in info:
            continue
        row = f'| {name} | {info["readers"]} | {info["tokens"]:,} |'
        check(prefix.splitlines().count(row) == 1, "reader costs disagree")
        totals.update(readers=info["readers"], tokens=info["tokens"])
    check(totals == {"readers": 112, "tokens": 13725791}, "total cost differs")
    return dict(files=len(entries), credits=credited, **totals)


def public():
    weights = json.loads((HERE/"readers.json").read_bytes())["a1c-transfer"]["weights_sha256"]
    return (fetch(PIN, "reports/ms1934_freeze.md").decode(),
            fetch(PIN, "annotations/ms1934/PROVENANCE.json"), json.loads(fetch(CODE, "config/chain.json")), weights)


if __name__ == "__main__":
    ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(audit(*public()), indent=2))
