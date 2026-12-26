"""Check the replacement at 28.03 and the parallel operations in 28.14–20."""

import json
import sys
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "11-contraction"))
from proof import BASE, CONTRACTION, ELIM, RED, TWO, Proof, arr, subst

A, B, X = "ABX"


def op(sign, a=A, b=B):
    return sign, a, b


def pair(a, b, c):
    return arr(a, arr(b, c))


def intro(sign):
    return pair(A, B, op(sign))


def common(x, a, b):
    return pair(arr(x, a), arr(x, b), arr(x, op("&", a, b)))


def rules(sign):
    return {
        sign + "1": arr(A, op(sign)),
        sign + "2": arr(B, op(sign)),
        sign + "3": pair(arr(A, "C"), arr(B, "C"), arr(op(sign), "C")),
    }


I = {name: t for name, t in (BASE | CONTRACTION).items() if name.startswith("I.")}
K = I["I.1"]
M = op("&")
II = {"II.1": arr(M, A), "II.2": arr(M, B), "II.3": common(A, B, "C")}
IV = {
    "IV.1": arr(op("≡"), arr(A, B)),
    "IV.2": arr(op("≡"), arr(B, A)),
    "IV.3": pair(arr(A, B), arr(B, A), op("≡")),
}
V = {"V.1": BASE["V.1"]} | RED | ELIM | TWO
J = {"J&": intro("&"), "J∨": intro("∨")}
OPS = rules("∨") | rules("○")
SCHEMES = I | II | J | OPS


def show(t):
    if isinstance(t, str):
        return t
    if t[0] == "~":
        return "¬" + show(t[1])
    sign, a, b = t
    return f"({show(a)}{'→' if sign == '>' else sign}{show(b)})"


def replay(proof, goal, allowed):
    """Rebuild each line against a fixed whitelist, including the arrow of every MP."""
    lines = []
    for k, (rule, data) in enumerate(proof.steps):
        if rule == "MP":
            i, j = data
            assert 0 <= i < k and 0 <= j < k
            assert proof.f[i] == arr(proof.f[j], proof.f[k])
            reason = f"MP {i + 1} {j + 1}"
        else:
            assert rule in allowed and subst(SCHEMES[rule], data[0]) == proof.f[k]
            reason = rule
        lines.append(f"{k + 1}   {reason}   {show(proof.f[k])}")
    assert len(proof.f) == len(lines) and proof.f[-1] == goal
    return lines


def derive_k():
    p = Proof(SCHEMES)
    p.chain(p.ax("J&"), p.post(B, p.ax("II.1")))
    return p


def derive_ii():
    p = Proof(SCHEMES)
    q = arr(X, B)
    t = p.post(X, p.ax("J&"))
    t = p.chain(t, p.post(X, p.ax("I.4", X, B, M)))
    t = p.chain(t, p.ax("I.3", X, q, arr(X, M)))
    p.chain(t, p.post(q, p.ax("I.2", X, M)))
    return p


def reverse():
    p = Proof(SCHEMES)
    identity = p.mp(p.ax("I.2", A, A), p.ax("I.1", A, A))
    project = p.mp(p.ax("II.3", A, A, B), identity)
    p.flip(p.chain(p.ax("I.1", B, A), project))
    return p


def bridge(src, dest):
    p = Proof(SCHEMES)
    major = p.ax(src + "3", A, B, op(dest))
    major = p.mp(major, p.ax(dest + "1"))
    p.mp(major, p.ax(dest + "2"))
    return p


def certificates():
    out = {
        "28.04 recover I.1": replay(derive_k(), K, {"II.1", "J&", "I.4"}),
        "28.01 recover II.3": replay(
            derive_ii(), common(X, A, B), {"J&", "I.2", "I.3", "I.4"}
        ),
        "28.03 recover J&": replay(
            reverse(), J["J&"], {"I.1", "I.2", "I.3", "I.4", "II.3"}
        ),
    }
    for row, src, dest in [("28.18", "∨", "○"), ("28.19", "○", "∨")]:
        p = bridge(src, dest)
        out[row] = replay(
            p, arr(op(src), op(dest)), {src + "3", dest + "1", dest + "2"}
        )
    # Last conditional: one instance of 28.19. Its antecedent is a hypothesis.
    instance = subst(p.f[-1], {B: arr(A, B)})
    assert instance == arr(op("○", A, arr(A, B)), op("∨", A, arr(A, B)))
    out["28.20 conditional"] = show(instance)
    return out


def failure(term, domain, ops, designated):
    def compute(t, env):
        if isinstance(t, str):
            return env[t]
        if t[0] == "~":
            return ops["~"](compute(t[1], env))
        s, x, y = t
        return ops[s](compute(x, env), compute(y, env))

    variables = sorted(set(show(term)) & set("ABCX"))
    for values in product(domain, repeat=len(variables)):
        env = dict(zip(variables, values, strict=True))
        result = compute(term, env)
        if result not in designated:
            return env | {"out": result}
    return None


def inspect(domain, designated, arrow, meet, join=max, neg=None):
    # All rules considered here allow uniform substitution and MP.
    ops = {
        ">": arrow,
        "&": meet,
        "∨": join,
        "≡": lambda x, y: min(arrow(x, y), arrow(y, x)),
    }
    schemes = I | II | J | rules("∨") | IV
    for x, y in product(domain, repeat=2):
        assert all(f(x, y) in domain for f in ops.values())
        if x in designated and arrow(x, y) in designated:
            assert y in designated
    tables = {s: [[f(x, y) for y in domain] for x in domain] for s, f in ops.items()}
    if neg is not None:
        ops["~"] = neg
        tables["~"] = [neg(x) for x in domain]
        assert set(tables["~"]) <= set(domain)
        schemes |= V
    checks = {name: failure(t, domain, ops, designated) for name, t in schemes.items()}
    return {
        "domain": domain,
        "designated": sorted(designated),
        "tables": tables,
        "valid": sorted(name for name, e in checks.items() if e is None),
        "fails": {name: e for name, e in checks.items() if e is not None},
    }


def luk(x, y):
    return min(2, 2 - x + y)


def possible_meets():
    # On the reversed rescaled page 29 chain, both projections are
    # equivalent to a pointwise upper bound. Enumerate inside that bound.
    domain = [0, 1, 2]
    bounds = [range(min(x, y) + 1) for x, y in product(domain, repeat=2)]
    out = {"projections": 0, "II.3": [], "J&": []}
    for entries in product(*bounds):
        out["projections"] += 1
        ops = {">": luk, "&": lambda x, y, e=entries: e[3 * x + y]}
        for name in ("II.3", "J&"):
            if failure(SCHEMES[name], domain, ops, {2}) is None:
                out[name].append("".join(map(str, entries)))
    return out


def matrices():
    def material(x, y):
        return max(1 - x, y)

    def relevance(x, y):
        return max(-x, y) if x <= y else min(-x, y)

    def crisp(condition):
        return 2 if condition else 0

    return {
        "ordinary": inspect([0, 1], {1}, material, min),
        "no pairing": inspect([0, 1], {1}, material, lambda x, y: 0),
        "no weakening": inspect([-1, 0, 1], {0, 1}, relevance, min),
        # Follow-up. The relevance table fails III.3. Add an intermediate
        # atomic value and force every compound to be two-valued.
        "no weakening through V with R": inspect(
            [0, 1, 2],
            {2},
            lambda x, y: crisp(x == 0 or y == 2),
            lambda x, y: crisp(x == y == 2),
            lambda x, y: crisp(x != 0 or y != 0),
            lambda x: crisp(x != 2),
        ),
        "page 29 scale": inspect([0, 1, 2], {2}, luk, min),
        "no contraction": inspect([0, 1, 2], {2}, luk, lambda x, y: max(0, x + y - 2)),
    }


def tables():
    laws = rules("○")
    tests = {"28.03": intro("○")}
    for size in range(4):
        for keys in combinations(laws, size):
            tests["+".join(keys) or "none"] = [laws[k] for k in keys]
    tests.update(
        {
            "28.18": arr(op("∨"), op("○")),
            "28.19": arr(op("○"), op("∨")),
            "28.20": arr(op("○", A, arr(A, B)), op("∨", A, arr(A, B))),
        }
    )
    passed = {k: [] for k in tests}
    for bits in product([0, 1], repeat=4):
        ops = {
            ">": lambda x, y: max(1 - x, y),
            "∨": max,
            "○": lambda x, y, b=bits: b[2 * x + y],
        }
        for key, terms in tests.items():
            opts = terms if isinstance(terms, list) else [terms]
            if all(failure(t, [0, 1], ops, {1}) is None for t in opts):
                passed[key].append("".join(map(str, bits)))
    return passed


if __name__ == "__main__":
    data = {
        "proofs": certificates(),
        "models": matrices(),
        "survivors": tables(),
        "three-valued meets": possible_meets(),
    }
    print(json.dumps(data, indent=2, ensure_ascii=False))
