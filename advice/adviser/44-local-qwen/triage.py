"""Rank the original five-target calls using only the prepared page text."""
from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import editdistance

from next_pages import PILOT, TARGETS, require
from qwen_local import save_new
from qwen_text import page_rows, text_groups
from visibility import norm, visible


def words(s):
    return [t for t in s.split() if any(c.isalnum() for c in t)]


def features(options):
    candidates = [words(s) for s in dict.fromkeys(map(norm, options))]
    first = candidates[0]
    cost = sum(editdistance.eval(first, other) for other in candidates[1:])
    return Fraction(cost, max(1, len(candidates)-1)), len(first)


def order(rows, measure):
    return sorted(range(len(rows)), key=lambda i: (-Fraction(rows[i][measure]), rows[i]["page"], rows[i]["index"]))


def design(folder, pages):
    rows, sources = [], {}
    for p in pages:
        raw = (folder / f"p{p:03d}.txt").read_bytes()
        sources[str(p)] = sha256(raw).hexdigest()
        text = raw.decode("utf-8")
        blocks = page_rows(text, p)
        for i, (targets, request) in enumerate(text_groups(text, "", p)):
            vals = [features(visible(blocks[k], norm(first))) for k, first in targets.items()]
            rows.append(dict(page=p, index=i, targets=[int(k) for k in targets], tag=request["tag"],
                             disagreement=str(sum(d for d, n in vals)), length=sum(n for d, n in vals)))
    return dict(pages=sources, groups=rows, keep=(len(rows)*2+2)//3,
                ranks={m: order(rows, m) for m in ("disagreement", "length")})


def plan(pilot, continuation):
    result = dict(pilot=design(pilot, PILOT), continuation=design(continuation, TARGETS))
    for arm, n, rows in (("pilot", 17, 76), ("continuation", 48, 213)):
        rec = result[arm]
        require(len(rec["groups"]) == n and sum(len(r["targets"]) for r in rec["groups"]) == rows,
                "unexpected group coverage")
    return result


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for name in ("pilot", "continuation", "out"):
        ap.add_argument("--"+name, type=Path, required=True)
    opt = ap.parse_args()
    result = plan(opt.pilot, opt.continuation)
    save_new(opt.out, result)
    print("Selected", *(v["keep"] for v in result.values()), "groups by each rule")
