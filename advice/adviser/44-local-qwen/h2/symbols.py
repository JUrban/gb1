"""Conservative comparison of ordered mathematical stretches. Never execute TeX."""
from collections import Counter
import re

LEX = re.compile(r"\\[A-Za-z]+|\\.|.", re.S)
PRESENTATION = frozenset(r"\left \right \big \Big \bigg \Bigg \bigl \bigr \Bigl \Bigr \quad \qquad \enspace \thinspace \displaystyle \textstyle \, \! \: \;".split()) | {"\\ "}
ALIASES = {
    r"\to": r"\seq", r"\rightarrow": r"\seq", "→": r"\seq",
    r"\vee": r"\lor", "∨": r"\lor", "&": r"\&",
    r"\bar": r"\overline", r"\ne": r"\neq", "≠": r"\neq",
    "∼": r"\sim", r"\ldots": r"\dots", "…": r"\dots",
    "Φ": r"\Phi", "Ψ": r"\Psi", "φ": r"\varphi",
}


def tokens(expr):
    """Treat printed braces and scope braces differently. Keep unmatched delimiters."""
    result = []
    for value in LEX.findall(expr.strip()):
        if value.isspace() or value in PRESENTATION:
            continue
        result.append(ALIASES.get(value, value))
    return tuple(result)


def distance(a, b):
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j-1] + (x != y)))
        previous = row
    return previous[-1]


def align(ref, hyp):
    """Maximise in-order exact matches first, then minimise edit operations."""
    # State is (negative matches, edits, replacements, missing, extra).
    previous = [(0, j, 0, 0, j) for j in range(len(hyp) + 1)]
    for i, a in enumerate(ref, 1):
        row = [(0, i, 0, i, 0)]
        for j, b in enumerate(hyp, 1):
            m, e, r, d, x = previous[j-1]
            diagonal = (m-1, e, r, d, x) if a == b else (m, e+1, r+1, d, x)
            m, e, r, d, x = row[-1]
            extra = (m, e+1, r, d, x+1)
            m, e, r, d, x = previous[j]
            missing = (m, e+1, r, d+1, x)
            row.append(min(diagonal, extra, missing))
        previous = row
    m, _, r, d, x = previous[-1]
    return Counter(exact=-m, replaced=r, missing=d, extra=x)


def compare(expected, observed, count_invalid=False):
    sequences = [[tokens(x) for x in group] for group in (expected, observed)]
    if count_invalid:
        # Unique unmatchable token. Never turn a malformed response into a free omission.
        sequences[1] = [item if item else (object(),) for item in sequences[1]]
    if not all(item for group in sequences for item in group):
        raise ValueError("Empty mathematical stretch")
    ref, hyp = sequences
    result = align(ref, hyp)
    a, b = ([x for expression in group for x in expression] for group in sequences)
    result.update(rows=1, ref=len(ref), hyp=len(hyp), exact_rows=int(ref == hyp),
                  symbols=len(a), emitted=len(b), edits=distance(a, b))
    return result
