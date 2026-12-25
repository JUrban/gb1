"""Generate one ranked list of substitution contests per alphabetic blind draft."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

from collation import RUNS, contexts, project, require
from next_pages import records, TARGETS
from qwen_local import decode, save_new
from reach import table

WORD = re.compile("[a-zäöüßA-ZÄÖÜ]+")


def fixed(draft, other):
    """For each draft position return its only possible partner spelling, or None."""
    n, m = len(draft), len(other)
    pre, post = table(draft, other), table(draft[::-1], other[::-1])
    cost = pre[n][m]
    result = []
    for i, original in enumerate(draft):
        seen = set()
        for j in range(m+1):
            if pre[i][j] + 1 + post[n-i-1][m-j] == cost:
                seen.add(None)
            if j < m and pre[i][j] + (original != other[j]) + post[n-i-1][m-j-1] == cost:
                seen.add(other[j])
        require(bool(seen), "No optimum path")
        result.append(next(iter(seen)) if len(seen) == 1 else None)
    return result


def contests(words, beam):
    votes = [Counter() for _ in words]
    first = [{} for _ in words]
    for rank, seq in enumerate(dict.fromkeys(tuple(x) for x in beam)):
        for i, w in enumerate(fixed(words, seq)):
            if w is not None and WORD.fullmatch(w):
                votes[i][w] += 1
                first[i].setdefault(w, rank)
    results = []
    for i, (token, counts) in enumerate(zip(words, votes)):
        rivals = set(counts) - {token}
        if not WORD.fullmatch(token) or not rivals:
            continue
        w = min(rivals, key=lambda x: (-counts[x], first[i][x], x))
        results.append(dict(i=i, rival=w, support=counts[w], kept=counts[token], rank=first[i][w]))
    return sorted(results, key=lambda r: (-r["support"], r["kept"], r["rank"], r["i"]))


def design(data, source):
    drafts = {}
    for group in RUNS:
        drafts.update(project(source, group)[1])
    eligible = {(c["p"], c["i"]) for c in contexts(drafts)}
    require(len(eligible) == 213, "Unexpected eligibility")
    sources = decode((source / "sources.json").read_bytes())
    projected = {}
    for page, rows, digest in records(data):
        require(digest == sources[str(page)], "Changed source")
        if page in TARGETS:
            for r in rows:
                # The only fields that leave this projection are beam text and row number.
                projected[page, r["line"]] = [item["text"].split() for item in r["nbest"]]
    require(drafts.keys() == projected.keys(), "Different rows")
    result = []
    for (p, i), words in sorted(drafts.items()):
        selected = (p, i) in eligible
        beam = projected[p, i]
        result.append(dict(page=p, row=i, words=words, selected=selected, beam=beam,
                           contests=contests(words, beam) if selected else []))
    return result


def freeze(path, rows):
    save_new(path / "contests.json", rows)
    digest = sha256((path / "contests.json").read_bytes()).hexdigest()
    save_new(path / "sealed.json", dict(sha256=digest))
    sizes = [len(row["contests"]) for row in rows if row["selected"]]
    print("Eligible", len(sizes), "top", sum(bool(z) for z in sizes),
          "top three", sum(min(3, z) for z in sizes), "all", sum(sizes))


def checked(path):
    raw = (path / "contests.json").read_bytes()
    require(decode((path / "sealed.json").read_bytes()) == dict(sha256=sha256(raw).hexdigest()),
            "Changed contests")
    return decode(raw)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for name in ("data", "source", "out"):
        ap.add_argument("--"+name, type=Path, required=True)
    opt = ap.parse_args()
    freeze(opt.out, design(opt.data, opt.source))
