"""Cross-check only public lists, prose counts and provenance. Never open private material."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import re

import freeze1934 as primary
from freeze1934 import fetch, check

RELEASE = "44a71e15bf8a6bdfbfdba8dd5415607e653cc3e4"
CODE = "d9e010402a1d09a475760c8e6be309922ba10e16"
PIN = "1f6017632f7a5b701eff5d1b102af1b2e2853acb389fc7985f2ccc6e23f98054"


def public():
    folder = "annotations/ms1934/"
    return dict(report=fetch(RELEASE, "reports/ms1934_freeze.md").decode(),
                original=fetch(RELEASE, folder+"PROVENANCE.json"),
                manifest=fetch(RELEASE, folder+"letters_v3/SHA256SUMS"),
                prov=fetch(RELEASE, folder+"letters_v3/PROVENANCE.json"),
                current=json.loads(fetch(CODE, "config/chain.json")))


def audit(report, original, manifest, prov, current):
    earlier, before, previous, weights = primary.public()
    check(before == original, "Original provenance changed")
    old = primary.audit(report, original, previous, weights)
    prefix = "## Checksums "
    check(report.split(prefix)[1] == earlier.split(prefix)[1], "Different freeze")
    old_hashes = {name: h for h, name in re.findall(r"^([0-9a-f]{64})  (lists/\S+)$", earlier, re.M)}
    check(len(old_hashes) == 61, "Unexpected previous lists")

    check(sha256(manifest).hexdigest() == PIN, "Unrecognized addendum")
    rows = [re.fullmatch(r"([0-9a-f]{64})  \./([^\s]+)", line) for line in manifest.decode().splitlines()]
    check(len(rows) == 82 and all(rows), "Bad digest row")
    entries = {m[2]: m[1] for m in rows}
    check(len(entries) == len(rows) and sha256(prov).hexdigest() == entries["PROVENANCE.json"], "Provenance")
    added = json.loads(prov)
    check(added["code_commit"] == CODE and added["chain_definition"] == "config/chain.json", "Code mismatch")
    stage = added["stage"]
    definition = current["stages"][-1]
    check(stage["id"] == "letters_third" and all(stage[k] == definition[k] for k in ("brief","model","id"))
          and definition["questions_per_judge"] == 3 and "--blind" in stage["by"], "Wrong procedure")
    check((stage["judges"], stage["tokens"], stage["questions"], stage["rows"]) == (3, 176471, 8, 38), "Totals")
    wanted = set(old_hashes) | {"PROVENANCE.json", "KEY.json"}
    for i in range(8):
        judge = f"judges/j{i//3+1}"
        wanted.add(judge+"/answers.tsv")
        for stem in ("question", "refs"):
            wanted.add(f"{judge}/q{i+1}/{stem}.md")
    check(wanted == entries.keys(), "File inventory")
    c = added["counts"]
    q = c["verdict for the second reader's letter"]+c["verdict for the collator's letter"]+c["no verdict"]
    n = c["rows for the second reader's letter"]+c["rows for the collator's letter"]+c["rows not decided"]
    check(q == stage["questions"] == c["questions"] and n == stage["rows"] and c["rows not asked"] == 1, "Votes")
    marks = c["marked formulas of four or more symbols"]
    check(marks["frozen reading"] - marks["with these verdicts"] == c["formulas settled"] == 31, "Marks")
    return dict(original_files=old["files"], addendum_files=len(entries), same_list_names=len(old_hashes),
                byte_identical_lists=sum(entries[k] == h for k, h in old_hashes.items()),
                judges=stage["judges"], questions=q, asked=n, unasked=c["rows not asked"])


if __name__ == "__main__":
    ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(audit(**public()), indent=2))
