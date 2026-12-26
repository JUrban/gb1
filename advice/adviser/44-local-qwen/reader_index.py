"""Look up the registered reader, procedure revision, and ancestors of a result."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/"scripts"))
from qwen_local import decode
from reader_ledger import checked, token


def require(ok, message):
    if not ok:
        raise ValueError(message)


def procedure(name):
    if name == "annotations/outline_judge/BRIEF.md":
        return name
    if name == "astra-independent-v1":
        name = "parallel.md"
    require(re.fullmatch(r"[a-z0-9_./-]+", name), "Invalid procedure")
    base = Path("scripts") if name.startswith("qwen_") else HERE.relative_to(ROOT)
    path = Path(os.path.normpath(base/name))
    require(path.parts and path.parts[0] in ("scripts", "advice") and path.suffix in (".py", ".md"),
            "Procedure outside the registry")
    return path.as_posix()


def resolve(rows):
    names = []
    for row in rows:
        key = row["revision"]
        require(re.fullmatch(r"[0-9a-f]{7,40}", key), "Invalid revision")
        names.extend((key+"^{commit}", key+":"+procedure(row["pipeline"])))
    raw = subprocess.check_output(["git", "-C", str(ROOT), "cat-file", "--batch-check"],
                                  input="".join(k+"\n" for k in names), text=True)
    lines = raw.splitlines()
    require(len(lines) == len(names), "Incomplete Git response")
    revisions = {}
    for i, line in enumerate(lines):
        fields = line.split()
        kind = ("commit", "blob")[i % 2]
        require(len(fields) == 3 and fields[1] == kind and re.fullmatch(r"[a-f0-9]{40}", fields[0]),
                f"Missing {kind} {names[i]}. Use a full clone.")
        if kind == "commit":
            revisions[rows[i//2]["revision"]] = fields[0]
    return revisions


def ancestors(runs, keys):
    visited, stack, result = set(), set(), []
    def visit(k):
        require(k in runs, "Unknown run or parent")
        require(k not in stack, "Circular dependency")
        if k not in visited:
            stack.add(k)
            for parent in runs[k]["parents"].split():
                visit(parent)
            stack.remove(k)
            visited.add(k)
            result.append(k)
    for k in keys:
        visit(k)
    return result


def build(rows, profiles, revisions):
    runs, reports, replacements = {}, {}, {}
    for source in rows:
        item = dict(source)
        k = token(item["run"])
        require(k not in runs and item["reader"] in profiles, "Duplicate run or unknown reader")
        reports[k] = item.pop("report")
        item["revision"] = revisions[item["revision"]]
        if item["reasoning_tokens"]:
            item["reasoning_tokens"] = int(item["reasoning_tokens"])
        else:
            del item["reasoning_tokens"]
        profile = profiles[item["reader"]]
        require(profile.keys().isdisjoint(item) and profile.get("model"), "Invalid profile")
        runs[k] = {**profile, **item}
        if "supersedes" in profile:
            old = profile["supersedes"]
            require(old not in replacements, "Ambiguous replacement")
            replacements[old] = k
    ancestors(runs, runs)
    ancestors({k: {"parents": r.get("supersedes", "")} for k, r in runs.items()}, runs)
    return runs, reports, replacements


def count_units(ledger, key, identity):
    path = checked(ledger, Path(key)/"reader.json")
    folder = checked(ledger, Path(key)/"units")
    files = sorted(folder.glob("*.json"))
    if not path.exists():
        require(not files, "Unit without reader")
        return None
    raw = path.read_bytes()
    item = decode(raw)
    require(item["format"] == 1 and item["identity"] == identity, f"Reader mismatch for {key}")
    digest = sha256(raw).hexdigest()
    for f in files:
        r = decode(checked(ledger, f.relative_to(ledger)).read_bytes())
        require((r["format"], r["reader_sha256"], r["run"], r["unit"]) ==
                (1, digest, key, token(f.stem)), f"Invalid unit binding for {key}")
    return len(files)


def lookup(selected=None, ledger=None):
    with (HERE/"runs.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    profiles = decode((HERE/"readers.json").read_bytes())
    runs, reports, replacements = build(rows, profiles, resolve(rows))
    records = {}
    for k, r in runs.items():
        path = os.path.normpath(HERE.relative_to(ROOT/"advice")/reports[k])
        require(checked(ROOT/"advice", path).is_file(), f"Missing report for {k}")
        records[k] = dict(identity=r, procedure=procedure(r["pipeline"]), report=reports[k])
        if k in replacements:
            records[k]["superseded_by"] = replacements[k]
    report = dict(registered=len(runs), profiles=len(profiles), superseded=replacements)
    if ledger is not None:
        require(ledger.is_dir(), "Ledger unavailable")
        sizes = {k: count_units(ledger, k, r) for k, r in runs.items()}
        for k, n in sizes.items():
            records[k]["receipts"] = n
        report.update(no_private_identity=[k for k, n in sizes.items() if n is None],
                      identities_without_receipts=sum(n == 0 for n in sizes.values()),
                      indexed_receipts=sum(n or 0 for n in sizes.values()),
                      other_identities=sum(p.parent.name not in runs for p in ledger.glob("*/reader.json")))
    if selected:
        report["lineage"] = [records[k] for k in ancestors(runs, [selected])]
    else:
        report["by_profile"] = Counter(r["reader"] for r in runs.values())
    return report


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--run", help="one run ID including its ancestors")
    p.add_argument("--ledger", type=Path, help="optionally check private identities and receipt bindings")
    a = p.parse_args()
    print(json.dumps(lookup(a.run, a.ledger), indent=2))
