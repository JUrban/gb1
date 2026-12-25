"""Finite contrasts for two substitutions. No inference from the file names or answer order."""

import json
from itertools import product

from replay50 import align, formulas, load, merge, norm


def contraposition(bits):
    a, b, c, d = [
        name + ("(a)" if bit == "1" else "")
        for name, bit in zip("ABBA", bits, strict=True)
    ]
    return norm(rf"({a}\to {b})\to(\overline{{{c}}}\to\overline{{{d}}})")


def failures(bits):
    """Order of values: A, B, A(a), B(a). Relax typing by treating all four as independent."""
    out = []
    for vals in product((0, 1), repeat=4):
        i, j, k, l = [
            2 * int(bit) + col for bit, col in zip(bits, (0, 1, 1, 0), strict=True)
        ]
        # (A -> B) is true and (not B' -> not A') false.
        if vals[i] <= vals[j] and not vals[k] and vals[l]:
            out.append("".join(map(str, vals)))
    return out


def grows(x, y):
    return x != y and all(a <= b for a, b in zip(x, y, strict=True))


def contrast53():
    masks = ["".join(s) for s in product("01", repeat=4)]
    counterexamples = {m: failures(m) for m in masks}
    valid = [m for m, f in counterexamples.items() if not f]
    census = {}
    for name, keep in [
        ("no_count", lambda a, b: True),
        ("four_arguments", lambda a, b: (a + b).count("1") == 4),
    ]:
        pairs = [(a, b) for a, b in product(masks, repeat=2) if keep(a, b)]
        good = [(a, b) for a, b in pairs if a in valid and b in valid]
        census[name] = {
            "pairs": len(pairs),
            "growth_only": sum(grows(*p) for p in pairs),
            "both_tautologies": len(good),
            "both_and_growth": [a + "/" + b for a, b in good if grows(a, b)],
        }
    return {"tautologies": valid, "falsifying_values": counterexamples, **census}


def argument53(source, target, before):
    # The example has no quantifiers. Substitute a single free individual letter.
    return tuple(target if x == source else x for x in before)


def universal(var):
    return norm(rf"({var})(A({var})\lor\overline{{A({var})}})")


def instantiate(letters, var):
    """Apply A(d) := A(u) or not A(v) once, inside (var)A(var)."""
    d, u, v = letters
    s, t = [var if x == d else x for x in (u, v)]
    return norm(rf"({var})(A({s})\lor\overline{{A({t})}})")


def statement(binder, arg):
    return norm(rf"(y)A(y)\to (EX)({binder})X({arg})")


def free(binder, arg):
    # In this template the antecedent's (y) ends at the arrow.
    return sorted({arg} - {binder})


def witness118(letters):
    _, u, v = letters
    return (norm(f"A({letters[0]})"), norm(rf"A({u})\lor\overline{{A({v})}}"))


def contrast118():
    return {
        "gives_line_10": {
            s: instantiate(s, "y") == universal("y")
            for s in map("".join, product("cr", repeat=3))
        },
        "free_in_consequent": {h + i: free(h, i) for h, i in product("xy", repeat=2)},
    }


def balanced(symbols):
    depth = 0
    for t in symbols:
        depth += (t == "(") - (t == ")")
        if depth < 0:
            return False
    return depth == 0


def identify(observed, variants):
    results = [code for code, syms in variants.items() if syms == observed]
    if len(results) != 1:
        raise ValueError("reading does not have a unique code in the contrast")
    return results[0]


def observed(rows, side):
    def get(page, row):
        return tuple(t.symbols for t in merge(rows[page, row][side], "less"))

    def single(page, row):
        (seq,) = get(page, row)
        return seq

    variants = {m: contraposition(m) for m in map("".join, product("01", repeat=4))}
    pair = [identify(single(53, row), variants) for row in (1, 3)]
    a, b = get(53, 10)
    (source,), (target,) = a, b
    predicted = argument53(source, target, single(53, 8))
    frame = identify(
        single(118, 8), {u + v: statement(u, v) for u, v in product("xy", repeat=2)}
    )
    sub = identify(
        get(118, 9), {w: witness118(w) for w in map("".join, product("cr", repeat=3))}
    )
    return {
        "53.01_03": pair,
        "53.08_to_11": {
            "replace": [source, target],
            "replacements": single(53, 8).count(source),
            "exact": predicted == single(53, 11),
        },
        "118.08": frame,
        "118.09": sub,
        "118.10_after_balancing": instantiate(sub, "y") == universal("y"),
        "30.13": list(single(30, 13)),
    }


def by_length(rows):
    """Exploratory H12 diagnostic. Count both directions and the exact sites of disagreement."""
    bins = {
        name: {
            "exact": 0,
            "changed": 0,
            "missing": 0,
            "extra": 0,
            "symbol_edits": 0,
            "review": [],
        }
        for name in ("1-3", "4-10", "11+")
    }
    for (p, r), (ref, hyp) in rows.items():
        for a, b in align(merge(ref, "less"), merge(hyp, "less")):
            x, y = a.symbols if a else (), b.symbols if b else ()
            n = len(x or y)
            band = bins["1-3" if n <= 3 else "4-10" if n <= 10 else "11+"]
            if x == y:
                band["exact"] += 1
                continue
            band["extra" if not a else "missing" if not b else "changed"] += 1
            edits = formulas.dist(x, y)
            band["symbol_edits"] += edits
            band["review"].append([p, r, b.start if b else None, len(x), len(y), edits])
    return bins


def run():
    rows = load()
    result = {
        "53": contrast53(),
        "118": contrast118(),
        "key": observed(rows, 0),
        "reading": observed(rows, 1),
    }
    closes = {}
    for r in [2, 3, 10]:
        (a,), (b,) = rows[118, r]
        closes[r] = {
            "key_balanced": balanced(a.symbols),
            "reading_balanced": balanced(b.symbols),
            "only_difference": a.symbols + (")",) == b.symbols,
        }
    if rows[118, 10][1][0].symbols != universal("y"):
        raise ValueError("changed substitution target")
    result["118"]["outer_close"] = closes
    result["exploratory_length"] = by_length(rows)
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
