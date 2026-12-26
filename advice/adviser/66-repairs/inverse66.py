"""One-sign neighbours of H41 formulas and selective requests for one ink observation."""

import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import scholar_loop as sl
from formulas import fnorm

logic = sl._logic()
FORWARD = {
    r"\to": (r"\lor",),
    r"\seq": (r"\lor",),
    r"\lor": (r"\&",),
    r"\vee": (r"\&",),
    r"\&": (r"\lor",),
}
BACKWARD = {s: tuple(x for x, to in FORWARD.items() if s in to) for s in FORWARD}
INK = {r"\seq": "→", r"\to": "→", r"\&": "&", r"\lor": "∨", r"\vee": "∨"}


def tables(tree):
    """Independent Boolean evaluation over one bit per assignment (same parser)."""

    def names(node):
        if node[0] == "var":
            return {node[1]}
        return set().union(*(names(c) for c in node[1:]))

    atoms = sorted(names(tree))
    if len(atoms) > 10:
        raise ValueError("bound the truth table first")
    rows = 1 << len(atoms)
    full = (1 << rows) - 1
    columns = {
        x: sum(1 << k for k in range(rows) if (k >> i) & 1) for i, x in enumerate(atoms)
    }

    def ev(node):
        op = node[0]
        if op == "var":
            return columns[node[1]]
        x = ev(node[1])
        if op == "not":
            return full ^ x
        y = ev(node[2])
        return {
            "imp": (full ^ x) | y,
            "iff": full ^ (x ^ y),
            "and": x & y,
            "or": x | y,
        }[op]

    return ev(tree) == full


@lru_cache(None)
def analyze(tex):
    g = logic.from_tex(tex)
    if not g:
        return None, False, False
    tree = logic.parse(g)
    valid = tables(tree)
    assert valid == logic.taut(tree)
    eligible = (
        len(logic.atoms(tree)) >= 2
        and sum(g.count(s) for s in ("->", "|", "&", "~")) >= 2
    )
    return tree, valid, eligible


def symbols(tex):
    """Exactly the comparison used in ledgerscore."""
    return tuple(fnorm(tex.strip().strip(".,;:").strip("$")))


@dataclass(frozen=True)
class Edit:
    kind: str
    site: int
    answer: str
    text: str


def edits(tex, inverse=False):
    """Site = ordinal among editable capitals and connectives, ignoring bars.

    A site inspection reads the letter together with any local bar, or the
    connective. Answer labels distinguish possible changes at that site.
    """
    tokens = tuple(sl.PLANT_TOK.findall(tex))
    positions = {
        i
        for i, t in enumerate(tokens)
        if re.fullmatch("[A-Z]", t)
        and (i < 2 or tokens[i - 2] not in (r"\frak", r"\mathfrak"))
    }
    letters = sorted({tokens[i] for i in positions})
    signs = BACKWARD if inverse else FORWARD
    site = 0

    def put(lo, hi, t):
        return "".join(tokens[:lo]) + t + "".join(tokens[hi:])

    for i, t in enumerate(tokens):
        if i in positions:
            site += 1
            for other in letters:
                if other != t:
                    yield Edit("letter", site, other, put(i, i + 1, other))
            barred = i >= 2 and tokens[i - 2 : i] == (r"\overline", "{")
            simple = barred and tokens[i + 1 : i + 2] == ("}",)
            if simple:
                yield Edit("bar", site, "remove bar", put(i - 2, i + 2, t))
            # An outer overline can remain when the forward edit drops
            # an inner bar. Forward verification rules out spurious sources.
            if inverse or not barred:
                yield Edit(
                    "bar", site, "add bar", put(i, i + 1, r"\overline{" + t + "}")
                )
        if t in signs:
            site += 1
            for other in signs[t]:
                space = " " if i + 1 < len(tokens) and tokens[i + 1].isalpha() else ""
                yield Edit("sign", site, INK[other], put(i, i + 1, other + space))


def editable(tex):
    tree, valid, eligible = analyze(tex)
    if not (tree and valid and eligible and "$" in tex):
        return []
    return [
        e
        for e in edits(tex)
        if analyze(e.text)[0] is not None
        and logic.from_tex(tex) != logic.from_tex(e.text)
    ]


def key(text):
    """Ignore delimiter spaces after TeX commands, retaining command names."""
    return tuple(t for t in sl.PLANT_TOK.findall(text) if not t.isspace())


@lru_cache(None)
def variants(tex):
    return frozenset((k, key(t)) for k, t in sl.plant_variants(tex))


@lru_cache(None)
def inverse(damage):
    """No original or hidden kind argument. Every candidate must replant."""
    found = []
    for e in edits(damage, inverse=True):
        _, valid, eligible = analyze(e.text)
        if valid and eligible and (e.kind, key(damage)) in variants(e.text):
            found.append(e)
    return tuple(found)


def answers(candidates, site):
    bins = defaultdict(set)
    for c in candidates:
        bins[c.answer if c.site == site else "unchanged"].add(analyze(c.text)[0])
    return bins


def select(candidates):
    """Blind: ask for the site with most distinct possible observations."""
    sites = sorted({e.site for e in candidates})
    return max(sites, key=lambda i: len(answers(candidates, i)))


def evaluate(damage, original, kind):
    """The policy sees only the damage. The rest is for evaluation."""
    candidates = inverse(damage)
    query = select(candidates) if candidates else None
    source = analyze(original)[0]
    exact = symbols(original)
    trees = {analyze(e.text)[0] for e in candidates}
    strict = {symbols(e.text) for e in candidates}
    correct = [e for e in candidates if e.kind == kind and key(e.text) == key(original)]
    if not correct:
        return {"miss": 1}
    assert exact in strict and source in trees
    actual = {(c.site, c.answer) for c in correct}
    assert len(actual) == 1
    where, reply = actual.pop()
    same_kind = {analyze(c.text)[0] for c in candidates if c.kind == kind}
    same_site = {analyze(c.text)[0] for c in candidates if c.site == where}

    def resolves(site):
        bucket = answers(candidates, site)[reply if site == where else "unchanged"]
        assert source in bucket
        return int(len(bucket) == 1)

    sites = {c.site for c in candidates}
    return {
        "miss": 0,
        "unique_tree": int(len(trees) == 1),
        "unique_score": int(len(strict) == 1),
        "unique_given_kind": int(len(same_kind) == 1),
        "unique_given_site": int(len(same_site) == 1),
        "guess": Fraction(1, len(trees)),
        "query": resolves(query),
        "random_site": Fraction(sum(map(resolves, sites)), len(sites)),
        "trees": len(trees),
        "sites": len(sites),
        "over_two": int(len(trees) > 2),
        "many": int(len(trees) > 5),
    }
