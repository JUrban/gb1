"""Audit the two published 1927 manifests without opening manuscript text or private data."""
from collections import Counter
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
FOLDER = "edition/ms1927"
OLD, NEW = "bcd7d76", "fee23b9"


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def records(commit):
    items = json.loads(git("show", f"{commit}:{FOLDER}/pages.json"))
    pages = {r["page"]: r for r in items}
    assert len(pages) == len(items)
    return pages


def audit():
    before, after = records(OLD), records(NEW)
    assert len(before) == 20 and len(after) == 92
    assert {p for p, r in after.items() if r["run"] == "N20"} == set(before)
    for p, old in before.items():
        assert after[p] == dict(old, run="N20", number=after[p]["number"])
    files = set(git("ls-tree", "--name-only", f"{NEW}:{FOLDER}").decode().splitlines())
    assert {k for k in files if k.startswith("p") and k.endswith(".md")} == {r["file"] for r in after.values()}
    assert len({(r["photo"], r["side"]) for r in after.values()}) == len(after)
    assert len({r["name"] for r in after.values()}) == len(after)
    assert not set(after).intersection({48, 49, 103, 104, 105, 106, 107})
    totals = {"N20": Counter(), "N79": Counter(), "all": Counter()}
    for p, row in after.items():
        assert row["file"] == f"p{p:03d}.md"
        assert row["words"] == sum(row[k] for k in "HMLU")
        for group in (row["run"], "all"):
            totals[group].update(pages=1, **{k: row[k] for k in
                                 ("words", "rows", "H", "M", "L", "U", "looked", "changed", "emptied")})
    return totals


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
