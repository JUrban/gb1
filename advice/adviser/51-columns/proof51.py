"""Check the two local proof structures. The templates were chosen on this example."""

import itertools
import json
import operator
import re
from collections import Counter

from columns51 import ROOT, F, apply, identity, labels, live, packet


def split(seq):
    if seq.count("→") != 1:
        raise ValueError("expected a single implication")
    cut = seq.index("→")
    return seq[:cut], seq[cut + 1 :]


def goal():
    # Read the two sides separately, since the project normaliser levels tilde and negation.
    tex = re.findall(r"\$([^$]+)\$", (ROOT / "transcription/de/p118.md").read_text())[
        -1
    ]
    p, q = tex.split(r"\sim")
    return F.symbols(p), F.symbols(q)


def chain(a, b, c):
    return bool(a[0] and a[1] == b[0] and c == (a[0], b[1]))


def close(formula):
    """Universal closure for the two propositional patterns here."""
    if formula not in (("A",), ("A", "&", "B")):
        return None
    bind = {"A": "X", "B": "Y"}
    names = list(dict.fromkeys(t for t in formula if t in bind))
    prefix = tuple(t for name in names for t in ("(", bind[name], ")"))
    body = tuple(bind.get(t, t) for t in formula)
    return prefix + (body if len(body) == 1 else ("(", *body, ")"))


def matches(rows, p, q):
    triplets = [rows[i : i + 3] for i in range(5)]
    reverse = [
        i
        for i, (a, b, c) in enumerate(triplets[:-1])
        if chain(a, b, c) and a[0] == q and close(c[1]) == p and rows[i + 3] == ((), p)
    ]
    forward = [
        i
        for i, (a, b, c) in enumerate(triplets)
        if a == (p, ("A",))
        and b == (p, ("A", "&", "B"))
        and c == (p, q)
        and close(b[1]) == q
    ]
    return {
        "some_chain": any(chain(*t) for t in triplets),
        "reverse": bool(reverse),
        "forward": bool(forward),
        "both_blocks": (0 in forward and 3 in reverse)
        or (0 in reverse and 4 in forward),
        "forward_first": 0 in forward and 3 in reverse,
    }


def left(data, declared):
    p, q = goal()
    equations = {r: split(s) for r, s in data}
    before = tuple(equations)
    if sorted(before) != declared:
        raise ValueError("requires all seven distinct left rows")

    def check(seq):
        return matches([equations[i] for i in seq], p, q)

    counts = Counter()
    survivors = []
    for order in itertools.permutations(before):
        flags = check(order)
        counts.update(flags)
        if flags["both_blocks"]:
            survivors.append(order)
    return {
        "permutations": 5040,
        "counts": counts,
        "orders": sorted(survivors),
        "observed": check(before),
        "declared": check(declared),
    }


def local_term(op):
    return F.symbols(r"(Ex)(A(x)" + op + r"\overline{A(x)})")


def right(rows):
    """Validate the transcription of the surrounding lemmas before using the abstraction."""
    premise = F.symbols("(X)(Ex)X(x)")
    end = F.symbols("(X)(x)X(x)")
    if not (
        rows[8] == rows[15]
        and split(rows[15]) == (premise, end)
        and split(rows[10]) == (premise, F.symbols("(Ex)A(x)"))
        and rows[13] == F.symbols(r"(x)(\overline{A(x)}\lor A(x))\lor (X)(x)X(x)")
    ):
        raise ValueError("changed right context")
    empty, eleven = split(rows[11])
    fourteen, conclusion = split(rows[14])
    symbols = {"and": r"\&", "or": r"\lor"}
    codes = {local_term(op): name for name, op in symbols.items()}
    if empty or conclusion != end or eleven not in codes or fourteen not in codes:
        raise ValueError("outside the two alternatives")
    trials = {}
    for a, b in itertools.product(symbols, repeat=2):
        c = Counter()
        for size in range(1, 5):
            predicates = list(itertools.product((False, True), repeat=size))
            # Quantify X over every unary predicate on this domain, including the empty one.
            lhs = all(any(x) for x in predicates)
            rhs = all(all(x) for x in predicates)
            for valuation in predicates:
                c["models"] += 1
                op = operator.and_ if b == "and" else operator.or_
                middle = any(op(x, not x) for x in valuation)
                given = all(operator.or_(not x, x) for x in valuation) or rhs
                proposed = (not middle) or rhs
                c["final_true"] += int((not lhs) or rhs)
                c["same_term"] += int(local_term(symbols[a]) == local_term(symbols[b]))
                c["same_truth_13_14"] += int(given == proposed)
                c["both_links"] += int(a == b and given == proposed)
        trials[f"{a}/{b}"] = c
    return {"observed": [codes[eleven], codes[fourteen]], "assignments": trials}


def run():
    tokens, ops = packet()
    raw, skipped = apply(tokens, ops)
    if skipped:
        raise ValueError("edits missing")
    declared, new, _ = labels(ops)
    lside = []
    rside = {}
    for t in live(raw):
        col, row = identity(t, new)
        if col == "L":
            lside.append((row, F.symbols(t["text"])))
        elif row in {8, 10, 11, 13, 14, 15}:
            if row in rside:
                raise ValueError("ambiguous right row")
            rside[row] = F.symbols(t["text"])
    return {"left": left(lside, declared), "right": right(rside)}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
