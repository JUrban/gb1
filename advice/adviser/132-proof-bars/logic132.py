"""The two possible signs at one address, with earlier and later proof steps."""

import re
from functools import lru_cache
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read():
    coords, signs, gold = {}, {}, {}
    for line in (HERE / "centres.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        key, x, y, statement, *parents = line.split()
        page = key.split(".")[0]
        if (
            key in coords
            or len(parents) > 2
            or not re.fullmatch(r"[a-zA-Z]>[a-zA-Z]|[+-][a-zA-Z]{1,2}", statement)
        ):
            raise ValueError(line)
        coords[key] = (int(page), int(x), int(y))
        signs[key] = statement
        if parents:
            gold[key] = frozenset(f"{page}.{p}" for p in parents)
    for k, parents in gold.items():
        if not all(coords[p][2] < coords[k][2] for p in parents):
            raise ValueError(k)
    return coords, signs, gold


def alternatives(s):
    """Canonical order, independent of the hidden answer."""
    if len(s) == 2:
        return "+" + s[1], "-" + s[1]
    return s[:-1] + s[-1].upper(), s[:-1] + s[-1].lower()


def holds(s, world):
    """Each object is a set of the uppercase predicate names true of it."""

    def member(x, obj):
        return (x.upper() in obj) == x.isupper()

    if s[1] == ">":
        return all(not member(s[0], o) or member(s[2], o) for o in world)
    exists = any(all(member(x, o) for x in s[1:]) for o in world)
    return exists == (s[0] == "+")


@lru_cache(None)
def worlds(letters):
    if len(letters) > 4:
        raise ValueError("too many predicates")
    types = [
        frozenset(x for x, b in zip(letters, bits) if b)
        for bits in product([False, True], repeat=len(letters))
    ]
    # At most three predicates in any one local test. Multiplicities are immaterial.
    return tuple(
        tuple(t for i, t in enumerate(types) if bits & (1 << i))
        for bits in range(1, 1 << len(types))
    )


@lru_cache(None)
def valid(premises, conclusion):
    letters = "".join(
        sorted(set(re.findall("[A-Z]", ("".join(premises) + conclusion).upper())))
    )
    possible = False
    for world in worlds(letters):
        if all(holds(p, world) for p in premises):
            possible = True
            if not holds(conclusion, world):
                return False
    return possible


def fits(signs, graph, target, value, lookahead, extra):
    """Check only incident steps. An inconsistent premise set cannot license an edit."""

    def at(k):
        return value if k == target else signs[k]

    for child, parents in graph.items():
        if child != target and not (lookahead and target in parents):
            continue
        premise = tuple(sorted(at(p) for p in parents)) + extra.get(child, ())
        if not valid(premise, at(child)):
            return False
    return True


def predict(signs, graph, lookahead, extra=None):
    """A single viable choice wins. Keep both kinds of abstention distinct."""
    result = {}
    for k, s in signs.items():
        candidates = [
            v
            for v in alternatives(s)
            if fits(signs, graph, k, v, lookahead, extra or {})
        ]
        result[k] = (
            candidates[0]
            if len(candidates) == 1
            else "both"
            if candidates
            else "neither"
        )
    return result


def tally(signs, guesses):
    counts = {"right": 0, "wrong": 0, "both": 0, "neither": 0}
    for k, v in guesses.items():
        counts[
            v if v in ("both", "neither") else "right" if signs[k] == v else "wrong"
        ] += 1
    return counts


def links(coords, barred=None):
    """Use only centres and optional detections. No row numbers or readings."""

    def previous(k):
        p, x, y = coords[k]
        possible = [
            (y - b, abs(x - a), j)
            for j, (q, a, b) in coords.items()
            if p == q and 25 <= y - b <= 78 and abs(x - a) <= 65
        ]
        return min(possible)[-1] if possible else None

    out = {}
    for child in coords:
        if barred is not None and child not in barred:
            continue
        parent = previous(child)
        if parent is None:
            continue
        group = {parent}
        if (barred is None or parent not in barred) and (earlier := previous(parent)):
            group.add(earlier)
        out[child] = frozenset(group)
    return out
