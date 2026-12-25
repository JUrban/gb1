"""Finite models for Bernays' three tables. No edition or scan input."""

import itertools
import json
from functools import cache

FIGURES = {
    1: ("MP", "SM", "SP"),
    2: ("PM", "SM", "SP"),
    3: ("MP", "MS", "SP"),
    4: ("PM", "MS", "SP"),
}
TABLES = {
    1: ["AAA", "EAE", "AII", "EIO"],
    2: ["AEE", "EAE", "AOO", "EIO"],
    3: ["AII", "EIO", "IAI", "OAO"],
}
TRIPLES = ["".join(w) for w in itertools.product("AEIO", repeat=3)]
# Bit j means the Venn cell with membership pattern j has a witness.
TERM = {t: sum(1 << j for j in range(8) if j & (1 << i)) for i, t in enumerate("SMP")}


def holds(world, letter, pair):
    subject, predicate = map(TERM.get, pair)
    both = bool(world & subject & predicate)
    out = bool(world & subject & ~predicate)
    return {"A": not out, "E": not both, "I": both, "O": out}[letter]


@cache
def counterexamples(fig, word):
    a, b, c = FIGURES[fig]
    return frozenset(
        w
        for w in range(1, 256)
        if holds(w, word[0], a) and holds(w, word[1], b) and not holds(w, word[2], c)
    )


@cache
def valid(fig, required=""):
    allowed = {w for w in range(1, 256) if all(w & TERM[t] for t in required)}
    return frozenset(
        triple for triple in TRIPLES if counterexamples(fig, triple).isdisjoint(allowed)
    )


def candidates(options, seen, others, required="", distinct=False):
    """Use only the other rows to choose possible figures, even with a wrong heading."""
    figures = [f for f in options if all(w in valid(f, required) for w in others)]
    return {
        w
        for f in figures
        for w in valid(f, required)
        if (not distinct or w not in others)
        and all(a == "?" or a == b for a, b in zip(seen, w))
    }


def score(required="", distinct=False, mode="given", length=1):
    stats = {"forced": 0, "ambiguous": 0, "wrong": 0, "contradiction": 0}
    for fig, rows in TABLES.items():
        for i, answer in enumerate(rows):
            for mask in itertools.combinations(range(3), length):
                seen = "".join("?" if j in mask else ch for j, ch in enumerate(answer))
                others = rows[:i] + rows[i + 1 :]
                options = {
                    "given": [fig],
                    "next": [fig + 1],
                    "unknown": FIGURES,
                    "isolated": FIGURES,
                }[mode]
                if mode == "isolated":
                    others = []
                choices = candidates(options, seen, others, required, distinct)
                if not choices:
                    kind = "contradiction"
                elif answer not in choices:
                    kind = "wrong"
                elif len(choices) == 1:
                    kind = "forced"
                else:
                    kind = "ambiguous"
                stats[kind] += 1
    return stats


def outcome():
    return {
        "valid": {f: sorted(valid(f)) for f in FIGURES},
        "extra": {f: sorted(valid(f, "SMP") - valid(f)) for f in FIGURES},
        "score": {
            f"{req or 'none'}_{mode}_{unique}_{length}": score(
                req, unique, mode, length
            )
            for req in ("", "SMP")
            for mode in ("isolated", "given", "unknown", "next")
            for unique in (False, True)
            if mode != "isolated" or not unique
            for length in (1, 3)
        },
    }


if __name__ == "__main__":
    print(json.dumps(outcome(), indent=2))
