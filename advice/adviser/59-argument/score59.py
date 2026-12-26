"""Separate evaluator of frozen guesses. Does not emit the draft or its alignment."""

import itertools
import json
import os
import re
import subprocess
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

from choices59 import CHOICES, GAPS, SECONDARY
from queries59 import PICKS

ROOT = Path(__file__).resolve().parents[3]
BASE = "a08be80e693560d255f647270a5e934881feb561"
PAGES = (2, 3, 8, 9)
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
from score1927 import pieces, words


def rendered(p):
    if p not in PAGES:
        raise ValueError(p)
    path = f"edition/ms1927/earlier_pages/p{p:03}.md"
    line = (
        subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)
        .decode()
        .strip()
        .splitlines()[-1]
    )
    return re.sub(r"~~.*?~~|\$[^$]*\$", " ¤ ", line)


def machine(p):
    return words(rendered(p))


def sites(p, tokens):
    out = {}
    for q, k, pattern, cands in CHOICES:
        if p != q:
            continue
        left, old, right = re.fullmatch(r"(.*)\{(.*?)\}(.*)", pattern).groups()
        phrase = words(pattern.replace("{", " ").replace("}", " "))
        (start,) = [
            i for i in range(len(tokens)) if tokens[i : i + len(phrase)] == phrase
        ]
        i = start + len(words(left))
        j = i + len(words(old))
        assert tokens[i:j] == words(old)
        assert tokens[j : start + len(phrase)] == words(right)
        out[k] = (i, j, [words(x) for x in cands])
    return out


def key():
    if os.environ.get("GB_NO_1927"):
        raise RuntimeError("Scoring is separate from image search.")
    from lmtext import toks_to_text
    from ref1927 import MARK
    from texparse import tokenize_block

    # Follow collate.answer_key's nocancel path, parsing only the four target blocks.
    with (ROOT / "PB-MathLog27-30.tex").open() as f:
        for line in f:
            if line.strip().startswith(r"\section*{Mathematische Logik 1927?}"):
                break
        chunk = []
        for line in f:
            chunk.append(line)
            if (
                len(chunk) > 2
                and (m := MARK.search("".join(chunk[-3:])))
                and int(m[1]) == 10
            ):
                break
    body = "".join(chunk)
    marks = list(MARK.finditer(body))
    if not marks or int(marks[-1][1]) != 10:
        raise ValueError("Missing boundary after 9")
    out = {}
    for m, n in itertools.pairwise(marks):
        p = int(m[1])
        if p not in PAGES:
            continue
        assert int(n[1]) == p + 1
        text = body[m.end() : n.start()]
        kept = [
            toks_to_text([t for t in tokenize_block(para) if not t.get("cancelled")])
            for para in re.split(r"\\[nN]par\b", text)
        ]
        out[p] = words("\n".join(kept))
    assert set(out) == set(PAGES)
    return out


def apply(tokens, edits):
    pos = 0
    out = []
    for i, j, replacement in sorted(edits):
        if not pos <= i <= j <= len(tokens):
            raise ValueError("overlap or out of range")
        out.extend(tokens[pos:i])
        out.extend(replacement)
        pos = j
    return out + tokens[pos:]


def evaluate(ref, tokens, options):
    @lru_cache(None)
    def cost(seq):
        return pieces(ref, seq, 2, 15)[0]

    def measure(picks, offset=0):
        changes = [
            (options[k][0] + offset, options[k][1] + offset, options[k][2][n])
            for k, n in picks.items()
        ]
        return cost(tuple(apply(tokens, changes)))

    base = measure({})
    shifts = (-1, 0, 1)
    offered = {}
    for k, (_, _, cands) in options.items():
        offered[k] = {
            "first_by_offset": [measure({k: 0}, d) - base for d in shifts],
            "each": [measure({k: i}) - base for i in range(len(cands))],
        }
    names = set(options) - SECONDARY
    groups = {
        "first": {k: 0 for k in names},
        "gap_first": {k: 0 for k in names & GAPS},
        "visible_first": {k: 0 for k in names - GAPS},
        "after": {k: v for k, v in PICKS.items() if k in options},
        "after_without_cantor": {
            k: v for k, v in PICKS.items() if k in options and k != "cantor"
        },
    }
    return {
        "ref_words": len(ref),
        "rendered_words": len(tokens),
        "base": base,
        "joint_costs": {k: [measure(g, d) for d in shifts] for k, g in groups.items()},
        "sites": offered,
    }


def report():
    hypotheses = {p: machine(p) for p in PAGES}
    located = {p: sites(p, v) for p, v in hypotheses.items()}
    ref = key()
    pages = {p: evaluate(ref[p], hypotheses[p], located[p]) for p in PAGES}
    costs = {
        k: [sum(v["joint_costs"][k][i] for v in pages.values()) for i in range(3)]
        for k in pages[2]["joint_costs"]
    }
    actions = {k: q for v in pages.values() for k, q in v["sites"].items()}
    summary = {}
    for group, keys in (
        ("gap", GAPS),
        ("visible", actions.keys() - GAPS - SECONDARY),
        ("after", PICKS.keys()),
    ):
        deltas = [actions[k]["each"][PICKS[k] if group == "after" else 0] for k in keys]
        summary[group] = dict(
            Counter("better" if d < 0 else "worse" if d > 0 else "tie" for d in deltas),
            net=sum(deltas),
            possible=sum(min([0, *actions[k]["each"]]) for k in keys),
        )
    return {
        "pages": pages,
        "total_costs": costs,
        "summary": summary,
        "base": sum(v["base"] for v in pages.values()),
        "words": sum(map(len, ref.values())),
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
