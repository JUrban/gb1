"""Reproduce the counts from 70916d3..b6b440c using only public data."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np

from audit import compare, edits, letters, load


def pairs(a, b):
    # Minimum token edit distance. Tie break for the most aligned identities, then diagonal.
    m, n = len(a), len(b)
    v = [(j, 0) for j in range(n + 1)]
    ops = {}
    for i, x in enumerate(a, 1):
        u = [(i, 0)]
        for j, y in enumerate(b, 1):
            c, neg, op = min(
                (v[j - 1][0] + int(x != y), v[j - 1][1] - int(x == y), 0),
                (v[j][0] + 1, v[j][1], 1),
                (u[-1][0] + 1, u[-1][1], 2),
            )
            u.append((c, neg))
            ops[i, j] = op
        v = u
    ans = []
    i, j = m, n
    while i or j:
        step = ops[i, j] if i and j else (1 if i else 2)
        ans.append((i - 1 if step != 2 else None, j - 1 if step != 1 else None))
        i -= step != 2
        j -= step != 1
    return ans[::-1]


def matched(a, b):
    return {
        i for i, j in pairs(a, b) if i is not None and j is not None and a[i] == b[j]
    }


def canonical(t):
    s = re.sub(r"([a-zäöü0-9])¤", r"\1 ¤", t)
    return re.sub(r"(¤\s*)+", "¤ ", s).strip()


def stats(rows, cfg):
    which = ["first", "strict", "best", "stage1", "stage2"]
    out = {}
    out["rows"] = len(rows)
    out["tokens"] = sum(len(r["ref"].split()) for r in rows)
    out["letters"] = sum(len(letters(r["ref"])) for r in rows)
    for r in rows:
        r["fmtbest"] = canonical(r["best"])
        r["fmtstrict"] = canonical(r["strict"])
        r["fmtref"] = canonical(r["ref"])
        r["fmt1"] = canonical(r["stage1"])
        r["fmt2"] = canonical(r["stage2"])
    out["errors"] = {
        key: [sum(edits(r, key, lex) for r in rows) for lex in [False, True]]
        for key in which + ["fmtbest", "fmtstrict", "fmtref", "fmt1", "fmt2"]
    }
    out["transitions"] = {}
    for a, b in [
        ("first", "strict"),
        ("strict", "best"),
        ("best", "stage1"),
        ("stage1", "stage2"),
        ("best", "stage2"),
        ("best", "fmtbest"),
        ("strict", "fmtstrict"),
        ("fmt1", "fmt2"),
    ]:
        changes = compare(rows, a, b)
        changes.update(
            by_fold=[
                compare([r for r in rows if r["fold"] == f], a, b)["net"]
                for f in range(3)
            ]
        )
        out["transitions"][a + " to " + b] = changes
    out["strata"] = {}
    for label, check in [
        ("unchanged_strict", lambda r: r["first"] == r["strict"]),
        ("all_3_equal", lambda r: r["first"] == r["strict"] == r["best"]),
        (
            "all_5_equal_f01",
            lambda r: (
                "son" in r
                and r["first"] == r["strict"] == r["best"] == r["son"] == r["sonbest"]
            ),
        ),
        ("math_visible_best", lambda r: "¤" in r["best"]),
        ("digit_or_math", lambda r: re.search("[0-9¤]", r["best"])),
        ("reading_list", lambda r: r["page"] == 4 and r["line"] < 14),
        ("excluding_reading_list", lambda r: r["page"] != 4 or r["line"] >= 14),
        ("best_differs_from_strict", lambda r: r["best"] != r["strict"]),
        ("opus_sonnet_best_differ", lambda r: "son" in r and r["best"] != r["sonbest"]),
        ("opus_sonnet_best_equal", lambda r: "son" in r and r["best"] == r["sonbest"]),
    ]:
        out["strata"][label] = compare([r for r in rows if check(r)], "strict", "best")
    out["menus"] = {}
    for menu, subset in [
        (["first", "strict", "best"], rows),
        (
            ["first", "strict", "best", "son", "sonbest"],
            [r for r in rows if "son" in r],
        ),
        (["first", "strict", "best", "stage1", "stage2"], rows),
    ]:
        count = Counter()
        for r in subset:
            ref = letters(r["ref"])
            covered = [matched(ref, letters(r[k])) for k in menu]
            spellings = {w for k in menu for w in letters(r[k])}
            count.update(
                rows=1,
                tokens=len(ref),
                errors_best=edits(r, "best"),
                oracle_row=min(edits(r, k) for k in menu),
                ref_miss_best=len(ref) - len(covered[2]),
                ref_miss_all=len(ref) - len(set.union(*covered)),
                ref_absent_all=sum(t not in spellings for t in ref),
            )
            for stage in ["stage1", "stage2"]:
                hit = matched(ref, letters(r[stage]))
                count[stage + "_novel_hits"] += sum(
                    ref[i] not in spellings for i in hit
                )
        out["menus"][" ".join(menu)] = dict(count)
    # Agreement measured on output tokens. Distinct from the reference-position recall above.
    for menu, subset in [
        (["first", "strict"], rows),
        (["first", "strict", "son", "sonbest"], [r for r in rows if "son" in r]),
    ]:
        z = Counter()
        for r in subset:
            b = letters(r["best"])
            c = matched(b, letters(r["ref"]))
            agreement = set.intersection(*(matched(b, letters(r[key])) for key in menu))
            z.update(
                tokens=len(b),
                wrong=len(b) - len(c),
                agree=len(agreement),
                agree_wrong=len(agreement - c),
                outside_ref=sum(w not in letters(r["ref"]) for w in b),
                agree_outside_ref=sum(b[i] not in letters(r["ref"]) for i in agreement),
            )
        out["menus"]["best agreed with " + " ".join(menu)] = dict(z)
    # Paired sampling of neighbouring page groups rather than single pages.
    out["chunks"] = {}
    for a, b in [
        ("first", "strict"),
        ("strict", "best"),
        ("best", "stage1"),
        ("stage1", "stage2"),
    ]:
        rng = np.random.default_rng(1284)
        sampled = np.zeros((20000, 2), dtype=int)
        changes = []
        for k in range(3):
            values = []
            for g in cfg["chunks"]:
                subset = [r for r in rows if r["page"] in g and r["fold"] == k]
                if not subset:
                    continue
                t = compare(subset, a, b)
                values.append([t["net"], t["N"]])
            v = np.array(values)
            changes += values
            sampled += v[rng.integers(len(v), size=(len(sampled), len(v)))].sum(1)
        assert sum(c[1] for c in changes) == out["tokens"]
        out["chunks"][a + " to " + b] = {
            "values": changes,
            "interval_pp": np.percentile(
                sampled[:, 0] * 100 / sampled[:, 1], [2.5, 97.5]
            )
            .round(3)
            .tolist(),
        }
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("output", type=Path)
    a = ap.parse_args()
    rows, cfg = load(a.repo)
    results = stats(rows, cfg)
    a.output.write_text(json.dumps(results, indent=2) + "\n")
    print(results["errors"])
    for k, v in results["menus"].items():
        print(k, v)
    for k, v in results["chunks"].items():
        print(k, v)
    for k, v in results["strata"].items():
        print(k, v)
