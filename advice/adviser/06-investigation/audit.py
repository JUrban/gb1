"""Audit the archived rows and replay two frozen sets of conjectures. No non-public data."""

import csv
import hashlib
import json
import re
import sys
import tarfile
from pathlib import Path

from read import name, read

HERE = Path(__file__).parent.resolve()


def distance(a, b):
    v = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        u = [i]
        for j, y in enumerate(b, 1):
            u.append(min(v[j] + 1, u[-1] + 1, v[j - 1] + int(x != y)))
        v = u
    return v[-1]


def core(w):
    return re.sub("[^a-zäöü]", "", w.lower())


def letters(t):
    return list(filter(None, map(core, t.split())))


def edits(r, key, lex=False):
    parse = letters if lex else str.split
    return distance(parse(r["ref"]), parse(r[key]))


def load(repo):
    sys.path[:0] = [str(repo.resolve() / "src"), str(repo.resolve() / "scripts")]
    from alignfmt import line_text
    from alignfmt import load as align
    from htr.charset import normalize
    from texparse import parse

    blocks = {
        p: b for b in parse(str(repo / "PB-MathLog27-30.tex")) for p in b["pages"]
    }
    cfg = json.loads((repo / "config/folds.json").read_text())
    out = {}
    mismatches = []
    coverage = {}
    for k in range(3):
        fold = cfg["folds"][k]
        pages = fold["pages"]
        assert set(pages).isdisjoint(cfg["test_pages_excluded"])
        refs = {}
        for p in pages:
            for i, a in align(p).items():
                if a["approx"] or not isinstance(a["spec"], list):
                    continue
                t = normalize(line_text(blocks[p], a["spec"]))
                if t:
                    refs[p, i] = t
        for model in ["opus", "sonnet"] if k < 2 else ["opus"]:
            d = read(repo, k, model)
            pp = f"a1_lmb/text_v1_{model}/f{k}/"
            with tarfile.open(repo / "reports/correct_a1_lmb_text_v1.tar.gz") as f:
                found = {
                    n for n in f.getnames() if n.startswith(pp) and n.endswith(".json")
                }
                files = {
                    p: json.load(f.extractfile(f"{pp}p{p:03d}.json"))
                    for p in pages
                    if f"{pp}p{p:03d}.json" in found
                }
            coverage[f"{model}_{k}"] = [
                len(pages),
                len(files),
                len({r["key"][0] for r in d["rows"]}),
            ]
            assert len(refs) == fold["scored_lines"] == len(d["rows"])
            assert set(map(tuple, [r["key"] for r in d["rows"]])) == set(refs)
            assert (
                sum(len(t.split()) for t in refs.values())
                == fold["scored_tokens"]
                == d["tokens"]
            )
            for r in d["rows"]:
                p, i = r["key"]
                assert refs[p, i] == r["ref"], (p, i)
                if p in files:
                    assert int(files[p]["page"]) == p
                v = {
                    int(q): a for q, a in files.get(p, {}).get("rows", {}).items()
                }.get(i, {})
                st = normalize(v.get("strict") or r["first"])
                be = normalize(v.get("best") or v.get("strict") or r["first"])
                if (r["strict"], r["best"]) != (st, be):
                    mismatches.append([model, k, p, i])
                if model == "opus":
                    out[name(r["key"])] = dict(r, fold=k, page=p, line=i)
                else:
                    z = out[name(r["key"])]
                    assert r["ref"] == z["ref"] and r["first"] == z["first"]
                    z.update(son=r["strict"], sonbest=r["best"])
            for col in ("first", "strict", "best"):
                assert sum(edits(r, col) for r in d["rows"]) == d["errors"][col]
    print("Fold coverage, total/answer/scored pages", coverage, file=sys.stderr)
    print("Discrepancies in responses vs scores", mismatches, file=sys.stderr)
    assert not mismatches and all(a == b for a, b, _ in coverage.values())
    for check in (HERE / "fixed.sha256").read_text().splitlines():
        h, f = check.split()
        assert hashlib.sha256((HERE / f).read_bytes()).hexdigest() == h
    prev = "best"
    for stage in ["stage1", "stage2"]:
        changes = list(
            csv.reader(
                (HERE / f"{stage}.tsv").open(), delimiter="\t", quoting=csv.QUOTE_NONE
            )
        )
        assert len(dict(changes)) == len(changes) and set(dict(changes)) <= set(out)
        for key, r in out.items():
            r[stage] = dict(changes).get(key, r[prev])
        prev = stage
    return list(out.values()), cfg


def compare(rows, a, b):
    changed = [r for r in rows if r[a] != r[b]]
    deltas = [edits(r, b) - edits(r, a) for r in changed]
    return {
        "n": len(rows),
        "N": sum(len(r["ref"].split()) for r in rows),
        "base": sum(edits(r, a) for r in rows),
        "errors": sum(edits(r, b) for r in rows),
        "changed": len(changed),
        "better": sum(x < 0 for x in deltas),
        "worse": sum(x > 0 for x in deltas),
        "net": sum(deltas),
        "letters_before": sum(edits(r, a, True) for r in rows),
        "letters_after": sum(edits(r, b, True) for r in rows),
    }


def run(repo):
    rows, _cfg = load(repo)
    for a, b in [
        ("first", "strict"),
        ("strict", "best"),
        ("best", "stage1"),
        ("stage1", "stage2"),
        ("best", "stage2"),
    ]:
        print(a, b, compare(rows, a, b))
        print(
            "folds",
            [
                compare([r for r in rows if r["fold"] == f], a, b)["net"]
                for f in range(3)
            ],
        )
        if b.startswith("stage") and (a, b) != ("best", "stage2"):
            for r in rows:
                if r[a] != r[b]:
                    print(
                        name(r["key"]),
                        edits(r, b) - edits(r, a),
                        edits(r, b, True) - edits(r, a, True),
                        r["ref"],
                    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
