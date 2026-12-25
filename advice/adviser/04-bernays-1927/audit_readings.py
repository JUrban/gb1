"""Audit support, misses and candidate coverage on existing unreranked blind cv.py readings."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from source27 import bucket, extract, families, has_relative, queries, words


def align(r, h):
    """Minimum unit edit cost, then most matches. Return cost and matched reference positions.
    Ties after that prefer a diagonal step, then a deletion, then an insertion.
    """
    dp = [[(0, 0)] * (len(h) + 1) for _ in range(len(r) + 1)]
    move = [[0] * (len(h) + 1) for _ in range(len(r) + 1)]
    for i in range(len(r) + 1):
        for j in range(len(h) + 1):
            if i == 0 and j == 0:
                continue
            choices = []
            if i and j:
                a, b = dp[i - 1][j - 1]
                eq = r[i - 1] == h[j - 1]
                choices.append((a + (not eq), b - eq, 0))
            if i:
                a, b = dp[i - 1][j]
                choices.append((a + 1, b, 1))
            if j:
                a, b = dp[i][j - 1]
                choices.append((a + 1, b, 2))
            a, b, k = min(choices)
            dp[i][j] = a, b
            move[i][j] = k
    i, j = len(r), len(h)
    hits = set()
    while i or j:
        k = move[i][j]
        if k == 0 and r[i - 1] == h[j - 1]:
            hits.add(i - 1)
        if k != 2:
            i -= 1
        if k != 1:
            j -= 1
    return dp[-1][-1][0], hits


def get_readings(folder, cfg, ks):
    result = {}
    if (
        not ks
        or len(set(ks)) != len(ks)
        or not set(ks) <= {f["fold"] for f in cfg["folds"]}
    ):
        raise ValueError("invalid folds")
    for f in cfg["folds"]:
        if f["fold"] not in ks:
            continue
        n = nr = 0
        if set(f["pages"]) & set(cfg["test_pages_excluded"]):
            raise ValueError("test overlap")
        for p in f["pages"]:
            obj = json.loads((folder / f"p{p:03d}.json").read_text())
            if (
                not obj["blind"]
                or obj["page"] != f"p{p:03d}"
                or not set(f["pages"] + cfg["test_pages_excluded"])
                <= set(obj["heldout"])
            ):
                raise ValueError(f"unverified blind fold, page {p}")
            for line in obj["lines"]:
                if not line.get("text") or line.get("approx"):
                    continue
                key = (f["fold"], p, line["line"])
                if key in result:
                    raise ValueError(f"duplicate {key}")
                nb = line["nbest"][:20]
                if line["lm_text"] != (nb[0]["text"] if nb else "") or any(
                    "score0" in x for x in nb
                ):
                    raise ValueError(f"Need original n-best list {key}")
                result[key] = line
                n += 1
                nr += len(line["text"].split())
        if (n, nr) != (f["scored_lines"], f["scored_tokens"]):
            raise ValueError(f"coverage error {f['fold']}")
    return result


def analyze_line(line):
    r = words(line["text"])
    raw = words(line["greedy"])
    paths = [words(d["text"]) for d in line["nbest"][:20]] or [[]]
    aligned = [align(r, h) for h in paths]
    return (
        aligned[0][1],
        set().union(*(s for e, s in aligned)),
        {w for h in paths for w in h},
        align(r, raw)[1],
    )


def audit(repo, folder, folds, second=None):
    sys.path.insert(0, str(repo.resolve() / "src"))
    src = repo / "PB-MathLog27-30.tex"
    cfg = json.loads((repo / "config/folds.json").read_text())
    manifest, _ = extract(src)
    all27 = {w for m in manifest for w in words(m["text"])}
    pilot = {
        w for m in manifest if m["marker"] in (1, 2, 3, 4, 20) for w in words(m["text"])
    }
    idx = defaultdict(list)
    donors = {}
    chunk = {p: i for i, group in enumerate(cfg["chunks"]) for p in group}
    for k, p, i, w, n in queries(src, cfg, donors):
        if k in folds:
            idx[k, p, i].append((w, n))
    family_index = families(cfg, donors)
    first = get_readings(folder, cfg, folds)
    if not set(idx) <= set(first):
        raise ValueError("missing public reference lines")
    other = get_readings(second, cfg, folds) if second else None
    if other and other.keys() != first.keys():
        raise ValueError("mismatched second arm")
    stats = defaultdict(Counter)
    totals = Counter()
    for key, line in first.items():
        ref = line["text"].split()
        if words(line["text"]) != [w for w, n in idx[key]]:
            raise ValueError(f"reference mismatch {key}")
        totals["lines"] += 1
        totals["reference_tokens"] += len(ref)
        totals["word_errors"] += align(ref, line["lm_text"].split())[0]
        hits, union, vocab, raw = analyze_line(line)
        if other:
            if other[key]["text"] != line["text"]:
                raise ValueError(f"different references {key}")
            totals["second_errors"] += align(ref, other[key]["lm_text"].split())[0]
            h2, u2, _v2, r2 = analyze_line(other[key])
        for j, (w, n) in enumerate(idx[key]):
            tags = ["all", "training_" + ["zero", "1_2", "3_9", "10_plus"][bucket(n)]]
            if n == 0:
                _, p, i = key
                nearby = donors[chunk[p], w] - {(p, i)}
                label = (
                    ("both" if w in all27 else "only_local")
                    if nearby
                    else ("only_1927" if w in all27 else "neither")
                )
                tags.append("zero_partition_" + label)
                if label == "neither" and has_relative(w, family_index[key[0]]):
                    tags.append("neither_has_spelling_relative")
                tags.append("zero_with_1927" if w in all27 else "zero_without_1927")
                if w in pilot:
                    tags.append("zero_with_pilot")
            for tag in tags:
                c = stats[tag]
                c["reference_letters_only"] += 1
                c["top1_hit"] += j in hits
                c["miss_but_in_20"] += j not in hits and j in union
                c["miss_all_20"] += j not in union
                c["miss_all_20_greedy_hit"] += j not in union and j in raw
                c["form_absent_anywhere_in_20"] += w not in vocab
                c["form_absent_but_greedy_hit"] += w not in vocab and j in raw
                if other:
                    c["second_fixes"] += j not in hits and j in h2
                    c["second_spoils"] += j in hits and j not in h2
                    c["second_new_top20_hits"] += j not in union and j in u2
                    c["second_lost_top20_hits"] += j in union and j not in u2
                    c["raw_fixes"] += j not in raw and j in r2
                    c["raw_spoils"] += j in raw and j not in r2
    return {"folds": folds, "totals": totals, "groups": dict(stats)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("readings", type=Path)
    ap.add_argument("--folds", default="0,1")
    ap.add_argument("--second", type=Path)
    a = ap.parse_args()
    print(
        json.dumps(
            audit(a.repo, a.readings, list(map(int, a.folds.split(","))), a.second),
            indent=2,
        )
    )
