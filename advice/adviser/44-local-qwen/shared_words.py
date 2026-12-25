"""Look for substitutions repeated in numbered choices and absent from strict."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import tarfile

import choice_eval as ce
from qwen_local import ALIAS, PORT, VerifyCache, read_one, encoded, save_new
from summary import compare
import visibility
import score

METHODS = ("shared", "forward", "reverse", "whole")


def costs(a, b):
    d = [list(range(len(b)+1))]
    for i, x in enumerate(a):
        row = [i+1]
        for j, y in enumerate(b):
            row.append(min(d[i][j]+(x != y), d[i][j+1]+1, row[j]+1))
        d.append(row)
    return d


def unique_pairs(a, b):
    """Where all optimal edit paths consume this word on the same diagonal."""
    front = costs(a, b)
    back = costs(a[::-1], b[::-1])
    opt = front[-1][-1]
    result = {}
    for i, x in enumerate(a):
        partners = []
        suffix = back[len(a)-i-1]
        for j in range(len(b)+1):
            if front[i][j]+1+suffix[len(b)-j] == opt:
                break  # an optimal deletion
            if j < len(b) and front[i][j]+(x != b[j])+suffix[len(b)-j-1] == opt:
                partners.append(j)
        else:
            if len(partners) == 1:
                result[i] = partners[0]
    return result


def stable(a, b):
    """Map only positions bounded by identical, adjacent, mandatory neighbours."""
    pairs = unique_pairs(a, b)
    def matches(i, j):
        if i < 0:
            return j < 0
        if i == len(a):
            return j == len(b)
        return pairs.get(i) == j and a[i] == b[j]
    return {i: j for i, j in pairs.items() if matches(i-1, j-1) and matches(i+1, j+1)}


def propose(first, strict, forward, reverse):
    a, s, f, r = (line.split() for line in (first, strict, forward, reverse))
    pairs = stable(a, s)
    votes = {}
    for arm, tokens in (("forward", f), ("reverse", r)):
        votes[arm] = {pairs[i]: tokens[j] for i, j in stable(a, tokens).items()
                      if i in pairs and s[pairs[i]] == a[i] and a[i] != tokens[j]
                      and a[i].isalpha() and tokens[j].isalpha()}
    votes["shared"] = {j: t for j, t in votes["forward"].items() if votes["reverse"].get(j) == t}
    rows = {k: " ".join(v.get(i, w) for i, w in enumerate(s)) for k, v in votes.items()}
    rows["whole"] = " ".join(f if f == r and s == a else s)
    return rows


def merged(rows, choices):
    ce.require({k for k, row in rows.items() if row["target"]} == set(choices), "target mismatch")
    result = {}
    for k, row in rows.items():
        first, strict = row["first"], row["strict"]
        if k in choices:
            item = choices[k]
            ce.require(visibility.norm(item["first"]) == first, "first reading mismatch")
            result[k] = propose(first, strict, item["forward"], item["reverse"])
        else:
            ce.require(first == strict, "unexpected unscored edit")
            result[k] = dict.fromkeys(METHODS, strict)
        result[k].update(first=first, strict=strict)
    return result


def panel(rows, refs, name):
    _, n, width, base, full, _ = ce.PANELS[name]
    errors = {method: {k: score.word_edits(ref, rows[k][method])["total"] for k, ref in refs.items()}
              for method in ("first", "strict", *METHODS)}
    totals = {m: sum(d.values()) for m, d in errors.items()}
    ce.require((len(refs), sum(len(x.split()) for x in refs.values()), totals["first"], totals["strict"])
               == (n, width, base, full), "different evaluation panel")
    delta = {}
    for method in METHODS:
        changes = {k: score.word_edits(t["strict"], t[method])["total"] for k, t in rows.items()}
        pages = Counter()
        for k, err in errors[method].items():
            pages[k[0]] += errors["strict"][k]-err
        delta[method] = dict(**compare(errors["strict"], errors[method]),
                             changed_rows=sum(v > 0 for v in changes.values()),
                             changed_scored=sum(changes[k] > 0 for k in refs),
                             edits=sum(changes.values()), scored_edits=sum(changes[k] for k in refs),
                             better_pages=sum(v > 0 for v in pages.values()),
                             worse_pages=sum(v < 0 for v in pages.values()))
    return dict(scored=n, tokens=width, errors=totals, relative_to_strict=delta)


def evaluate(packet, choice, data, pilot, later, out):
    ce.require(ce.digest(choice/"frozen.json") == (choice/"answers.sha256").read_text().split()[0],
               "missing or changed choice seal")
    with redirect_stdout(sys.stderr):
        verified = ce.evaluate(packet, choice, data, pilot)
        ce.require(verified == ce.decode((choice/"counts.json").read_bytes()), "choice score mismatch")
        server = VerifyCache(PORT, ALIAS, reasoning_budget=2048)
        for p in ce.PILOT:
            read_one(pilot/"b2048/passes/text", "text", p, server, "page")
        original, more = visibility.collect(data, pilot, later)
    tables = {}
    for name, arm in (("pilot", "pilot"), ("fold0", "near")):
        choices, _ = ce.applications(packet, choice, ce.PANELS[name][0])
        tables[name] = merged(original[arm], choices)
    # Private derived readings, without labels. A rerun has to reproduce the bytes.
    exports = {name: {f"{p}.{i}": row for (p, i), row in rows.items()} for name, rows in tables.items()}
    if not out.exists():
        save_new(out, exports)
    ce.require(out.read_bytes() == encoded(exports) + b"\n", "changed combinations")
    with tarfile.open(score.ARCHIVE) as ar:
        refs, _, _, _ = score.archived_scores(ar)
    keys = dict(pilot={k: v["ref"] for k, v in refs.items()},
                fold0={(p, r["line"]): r["text"] for p in ce.TARGETS for r in more[p]
                       if (r.get("text") or "").strip() and not r.get("approx")})
    data = {n: panel(rows, keys[n], n) for n, rows in tables.items()}
    gains = [d["relative_to_strict"]["shared"] for d in data.values()]
    return dict(panels=data, qualified=all(g["saved"] >= 2 and g["gross_cost"] <= 1 for g in gains)
                and sum(g["better_pages"] for g in gains) >= 3)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for opt in ("packet", "choice", "data", "pilot", "later", "out"):
        p.add_argument("--"+opt, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2))
