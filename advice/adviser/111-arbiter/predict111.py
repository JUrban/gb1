"""Choose between A and B from formulas in H92's two reader displays alone."""

import json
import re
import sys
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H92 = ROOT / "annotations/ms1927/arbiter_h92"
sys.path.insert(0, str(ROOT / "src"))
from formulas import dist, fnorm  # noqa: E402

ROW = re.compile(r"    \+?l\d+:\s*(.*)")
TOKEN = re.compile(r"\$[^$\n]*\$|⟦(\d+)⟧")
PAIR = re.compile(r"    ⟦(\d+)⟧  A: (\$[^$\n]+\$)   B: (\$[^$\n]+\$)")


@dataclass(frozen=True)
class Section:
    page: int
    context: tuple
    gaps: dict
    pairs: dict


def section(page, lines):
    """gap index = count of eligible whole formulas before that gap in display order."""
    context = []
    gaps = {}
    pairs = {}
    options = False
    for line in lines:
        if line == f"Candidates on page {page}:":
            options = True
        elif match := ROW.fullmatch(line):
            if options or match[1].count("$") % 2:
                raise ValueError("unexpected row")
            for token in TOKEN.finditer(match[1]):
                if token[1]:
                    k = int(token[1])
                    if k in gaps:
                        raise ValueError("duplicate gap")
                    gaps[k] = len(context)
                elif not any(s in token[0] for s in "◌¤⟦⟨"):
                    signs = tuple(fnorm(token[0]))
                    if signs:
                        context.append(signs)
        elif match := PAIR.fullmatch(line):
            k = int(match[1])
            if not options or k in pairs:
                raise ValueError("misplaced or duplicate candidates")
            pair = tuple(tuple(fnorm(raw)) for raw in match.groups()[1:])
            if not all(pair):
                raise ValueError("candidate with zero signs")
            pairs[k] = pair
        elif line.strip() and not line.startswith("(the "):
            raise ValueError("unexpected reader material")
    if not gaps or gaps.keys() != pairs.keys():
        raise ValueError("gap and candidate indices differ")
    return Section(page, tuple(context), gaps, pairs)


def parse(text):
    pre, *fields = re.split(r"^## Page (\d+)$", text, flags=re.M)
    if pre.strip() != "# The pages" or not fields:
        raise ValueError("unexpected headers")
    pages = [
        section(int(n), s.splitlines())
        for n, s in zip(fields[::2], fields[1::2], strict=True)
    ]
    if len({p.page for p in pages}) != len(pages):
        raise ValueError("repeated section")
    return pages


@lru_cache(maxsize=100_000)
def cost(a, b):
    return Fraction(dist(a, b), max(len(a), len(b)))


def decide(pair, context):
    """Return exact and nearest choices. Empty or tied evidence never breaks to A."""
    x, y = (
        min((cost(candidate, f) for f in context), default=Fraction(1))
        for candidate in pair
    )
    near = "A" if x < y else "B" if y < x else "-"
    return (near if min(x, y) == 0 else "-", near)


def predict(sitting, pages):
    for p in pages:
        others = [o for o in pages if abs(o.page - p.page) > 2]
        if not others:
            raise ValueError("no distant sections")
        for k, at in p.gaps.items():
            pair = p.pairs[k]
            yield dict(
                number=k,
                page=p.page,
                sitting=sitting,
                earlier=decide(pair, p.context[:at]),
                later=decide(pair, p.context[at:]),
                both=decide(pair, p.context),
                distant=[decide(pair, o.context) for o in others],
            )


def audit():
    out = []
    for i, expected in [(1, 22), (2, 15)]:
        pages = parse((H92 / f"opus_{i}/pages.md").read_text())
        if len(pages) != expected:
            raise ValueError("H92 page inventory changed")
        out.extend(predict(i, pages))
    if len(out) != 167 or sorted(z["number"] for z in out) != list(range(1, 168)):
        raise ValueError("H92 question inventory changed")
    return sorted(out, key=lambda x: x["number"])


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, separators=(",", ":")))
