"""Conditional alphabet recovery across complete expressions, with page-local controls."""

import json
import re
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from letters48 import (
    GUIDES,
    LENGTHS,
    ROOT,
    capitals,
    fnorm,
    guide,
    list_letters,
    manifest,
    public,
)
from transfer48 import groups, prior

EXCLUDED = (
    set(LENGTHS) | set(GUIDES) | {25, 45, 64, 85, 91, 113, 30, 53, 89, 118, 58, 59, 90}
)
COMMANDS = {
    "seq",
    "vert",
    "overline",
    "underline",
    "sim",
    "dots",
    "lor",
    "frac",
    "vee",
    "wedge",
    "land",
    "to",
    "rightarrow",
    "neg",
    "equiv",
    "not",
    "in",
    "neq",
    "supset",
    "cdot",
    "ldots",
    "times",
    "leq",
    "geq",
    "forall",
    "exists",
    "bar",
    "prime",
    "big",
    "Big",
    "left",
    "right",
    "quad",
    "qquad",
    "mid",
}


@dataclass(frozen=True)
class Example:
    page: int
    base: tuple
    truth: tuple
    quant: frozenset


def analyze(page, symbols):
    bases = []
    styles = []
    quant = set()
    normal = [s[2:] if re.fullmatch("FR[A-Z]", s) else s for s in symbols]
    for i, s in enumerate(symbols):
        for name, style in capitals([s]):
            if style == "script":
                raise ValueError("not a two-style example")
            if (
                name == "E"
                and i > 0
                and i + 2 < len(normal)
                and normal[i - 1] == "("
                and re.fullmatch("[a-z]", normal[i + 1])
                and normal[i + 2] == ")"
            ):
                quant.add(len(bases))
            bases.append(name)
            styles.append(style)
    return Example(page, tuple(bases), tuple(styles), frozenset(quant))


def parse(page, tex):
    commands = re.findall(r"\\([A-Za-z]+)", tex)
    if any(c not in COMMANDS and not re.fullmatch("fr[A-Z]", c) for c in commands):
        return None
    # Keep operators in their own slots. Do not read FR prefixes out of a
    # string of plain capitals. TeX spacing commands carry no letter.
    symbols = []
    for t in re.findall(r"\\[a-zA-Z]+|\\.|[^\s]", tex):
        if re.fullmatch(r"\\fr[A-Z]", t):
            symbols.append("FR" + t[-1])
        elif t not in (r"\,", r"\;", r"\!", r"\ ", r"\:", r"\>", "~"):
            symbols.append(t)
    return analyze(page, symbols)


def extension():
    root = ROOT / "transcription/de"
    pages = sorted(
        int(f.stem[1:])
        for f in root.glob("p[0-9][0-9][0-9].md")
        if int(f.stem[1:]) not in EXCLUDED and 1 <= int(f.stem[1:]) <= 125
    )
    if len(pages) != 91 or set(pages) & EXCLUDED:
        raise ValueError("review page list")
    exprs = []
    counts = Counter(pages=len(pages), spans=0, unsupported=0)
    for p in pages:
        raw = (root / f"p{p:03d}.md").read_text()
        parts = raw.split("$")
        if len(parts) % 2 != 1 or r"\$" in raw or "$$" in raw:
            raise ValueError(f"check delimiters on {p}")
        for tex in parts[1::2]:
            counts["spans"] += 1
            example = parse(p, tex)
            if example is None:
                counts["unsupported"] += 1
            else:
                exprs.append(example)
    return exprs, counts


def h6():
    m = manifest()
    raw = public(m)
    xs = [
        analyze(p, fnorm(tex)) for (p, _), line in sorted(raw.items()) for tex in line
    ]
    if [(a.base, a.style) for a in list_letters(m, raw)] != [
        pair for x in xs for pair in zip(x.base, x.truth, strict=True)
    ]:
        raise ValueError("different targets")
    return xs, Counter(pages=len(LENGTHS), spans=len(xs), unsupported=0)


def query(x, role):
    skip = x.quant if role else set()
    return next((i for i in range(len(x.base)) if i not in skip), None)


def predict(x, role, answer):
    return ["plain" if role and i in x.quant else answer for i in range(len(x.base))]


def score(xs, guess, role=False, common=False, different=False):
    out = Counter(
        checks=0,
        n=0,
        errors=0,
        all_plain=0,
        all_fraktur=0,
        guide=0,
        expressions_with_error=0,
    )
    net_flip = 0
    for x in xs:
        q = query(x, role)
        supplied = x.truth[q] if q is not None else None
        pred = predict(x, role, supplied)
        if q is not None:
            out["checks"] += 1
            other = "fraktur" if supplied == "plain" else "plain"
            wrong = predict(x, role, other)
            net_flip += sum(
                (a != y) - (b != y)
                for a, b, y in zip(wrong, pred, x.truth, strict=True)
            )
        bad = 0
        for i, (name, style) in enumerate(zip(x.base, x.truth, strict=True)):
            if i == q or (common and i in (query(x, True), query(x, False))):
                continue
            if different and name == x.base[0]:
                continue
            out["n"] += 1
            bad += pred[i] != style
            out["all_plain"] += style != "plain"
            out["all_fraktur"] += style != "fraktur"
            out["guide"] += guess.get(name, "plain") != style
        out["errors"] += bad
        out["expressions_with_error"] += bad > 0
    if not common and not different:
        out["extra_errors_at_five_percent_including_checks"] = net_flip / 20
    return dict(out)


def rotation(xs, different=False):
    expected = Fraction()
    observed = positions = 0
    for batch in groups(xs, lambda x: x.page):
        freq = Counter(x.truth[0] for x in batch)
        for x in batch:
            for i in range(1, len(x.base)):
                if different and x.base[i] == x.base[0]:
                    continue
                positions += 1
                observed += x.truth[i] != x.truth[0]
                expected += 1 - Fraction(freq[x.truth[i]], len(batch))
    return {
        "n": positions,
        "actual_errors": observed,
        "mean_errors": round(float(expected), 4),
        "saved_over_mean": round(float(expected - observed), 4),
    }


def risk(xs):
    # Full cost, with errors on the confirmation itself included.
    reference = Counter(s for x in xs for s in x.truth)
    result = {
        "capitals": sum(reference.values()),
        "all_plain_errors": reference["fraktur"],
        "all_fraktur_errors": reference["plain"],
    }
    for role in (False, True):
        observed = score(xs, {}, role=role)
        extra = observed["extra_errors_at_five_percent_including_checks"]
        slope = round(extra * 20)
        unasked_slope = slope - observed["checks"]
        result["role" if role else "first"] = {
            "errors_at_five_percent": round(observed["errors"] + extra, 4),
            "unasked_errors_at_five_percent": round(
                observed["errors"] + unasked_slope / 20, 4
            ),
            "flip_rate_equal_to_plain": round(
                (reference["fraktur"] - observed["errors"]) / slope, 6
            )
            if slope
            else None,
            "unasked_flip_rate_equal_to_plain": round(
                (observed["all_plain"] - observed["errors"]) / unasked_slope, 6
            )
            if unasked_slope
            else None,
            "pages_with_errors": sorted(
                {x.page for x in xs if score([x], {}, role=role)["errors"]}
            ),
        }
    return result


def summary(data, guess):
    examples, meta = data
    xs = [x for x in examples if len(x.base) > 1]
    mixed = [
        x
        for g in groups(xs, lambda x: x.page)
        if len({x.truth[0] for x in g}) > 1
        for x in g
    ]
    return {
        "coverage": {
            **meta,
            "with_one_capital": sum(len(x.base) == 1 for x in examples),
            "with_none": sum(not x.base for x in examples),
            "eligible": len(xs),
            "eligible_pages": len({x.page for x in xs}),
            "mixed_style_expressions": sum(len(set(x.truth)) > 1 for x in xs),
            "quantifiers": sum(len(x.quant) for x in xs),
            "mixed_first_style_pages": len({x.page for x in mixed}),
        },
        "risk": risk(xs),
        "first": score(xs, guess),
        "different_base": score(xs, guess, different=True),
        "role": score(xs, guess, role=True),
        "common_first": score(xs, guess, common=True),
        "common_role": score(xs, guess, role=True, common=True),
        "rotation": rotation(xs),
        "different_rotation": rotation(xs, True),
        "mixed_pages_rotation": rotation(mixed),
        "mixed_pages_different_rotation": rotation(mixed, True),
    }


def run():
    guess = prior(guide())
    return {
        "worked_example": summary(h6(), guess),
        "other_pages": summary(extension(), guess),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
