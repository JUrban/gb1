"""Single-letter scope-preserving changes and exact finite model sets on p. 122."""

import sys
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "config/scholar_tools"))
import logic  # noqa: E402

CLAIMS = ("L64", "L69", "L71")
SIZES = {3: 6, 5: 8, 6: 6, 7: 2, 9: 4}
# Candidate neutral sites from the redundancy argument, specified before enumeration.
NEUTRAL = ("05a", "05b", "05e", "05f", "05g", "05h")


def scan(tree, changes=()):
    """Walk the ledger tree in manuscript order, binding exactly x,y, never z."""
    seen = []

    def argument(a):
        index = len(seen)
        seen.append(a)
        if index in changes:
            return {"x": "y", "y": "x"}[a]
        return a

    def walk(t, bound):
        op = t[0]
        if op in ("all", "ex"):
            return op, t[1], walk(t[2], bound | {t[1]})
        if op in ("pred", "eq"):
            if bound & {"x", "y", "z"} != {"x", "y"}:
                return t
            if op == "eq":
                return op, argument(t[1]), argument(t[2])
            return op, t[1], tuple(argument(a) for a in t[2])
        return (op, *(walk(child, bound) for child in t[1:]))

    out = walk(tree, set())
    return out, "".join(seen)


def evidence():
    ledger = ROOT / "annotations/scholar_loop/ms2930/ledger/c29/ledger.tsv"
    rows = {
        c[0]: logic.parse(c[5])
        for c in map(lambda line: line.split("\t"), ledger.read_text().splitlines())
        if c[0] in CLAIMS
    }
    slots, labels = {}, {}
    for k in CLAIMS:
        order = [3, 5, 6] + {"L64": [], "L69": [7], "L71": [9]}[k]
        seq = [f"{r:02}{chr(97 + j)}" for r in order for j in range(SIZES[r])]
        slots[k] = seq
        tree, word = scan(rows[k])
        assert tree == rows[k] and tree[:2] == ("ex", "Y")
        for key, c in zip(seq, word, strict=True):
            if labels.setdefault(key, c) != c:
                raise ValueError(f"Inconsistent argument at {key}")
    return rows, slots, labels


def mutate(rows, slots, sites):
    return {
        k: scan(rows[k], {slots[k].index(s) for s in sites if s in slots[k]})[0][2]
        for k in CLAIMS
    }


class Models:
    """Bit i records truth with Y the relation encoded by integer i.

    The formula is evaluated below ex Y. Numbers index ordered pairs by x*n+y.
    U,V range independently over all subsets. Short-circuit only on a constant.
    """

    def __init__(self, n):
        self.n = n
        self.top = (1 << (1 << (n * n))) - 1
        self.edge = {}
        for i, xy in enumerate(product(range(n), repeat=2)):
            # Alternating runs of 2**i zero and one bits from least significant bit.
            self.edge[xy] = (self.top // ((1 << (1 << i)) + 1)) << (1 << i)

    def evaluate(self, t, env=None):
        if env is None:
            env = {}
        op = t[0]
        if op == "eq":
            return self.top if env[t[1]] == env[t[2]] else 0
        if op == "pred":
            if t[1] == "Y":
                return self.edge[tuple(env[a] for a in t[2])]
            assert t[1] in ("U", "V") and len(t[2]) == 1
            return self.top if env[t[1]] & (1 << env[t[2][0]]) else 0
        if op in ("ex", "all"):
            name = t[1]
            count = (1 << self.n) if name in ("U", "V") else self.n
            done = 0 if op == "all" else self.top
            result = self.top ^ done
            for val in range(count):
                child = self.evaluate(t[2], {**env, name: val})
                result = result & child if op == "all" else result | child
                if result == done:
                    break
            return result
        left = self.evaluate(t[1], env)
        if op == "not":
            return self.top ^ left
        if op == "and":
            return (left & self.evaluate(t[2], env)) if left else 0
        if op == "imp":
            left = self.top ^ left
            op = "or"
        if op == "or":
            return (left | self.evaluate(t[2], env)) if left != self.top else left
        assert op == "iff"
        return self.top ^ left ^ self.evaluate(t[2], env)


def cases(labels):
    return [()] + [(s,) for s in labels] + list(combinations(NEUTRAL, 2))


def compare(base, other, existential):
    for n, (one, two) in enumerate(zip(base, other, strict=True), 1):
        for k in CLAIMS:
            a, b = one[k], two[k]
            if existential:
                a, b = bool(a), bool(b)
            if a != b:
                delta = a ^ b
                first = (delta & -delta).bit_length() - 1
                return f"{k}/n{n}/" + (
                    f"{int(a)}>{int(b)}" if existential else f"Y{first}"
                )
    return "-"


def run():
    rows, slots, labels = evidence()
    domains = [Models(n) for n in range(1, 5)]
    print(
        "site old first_changed_existence first_changed_relation counts_L64_L69_L71_by_size"
    )
    for pair in cases(labels):
        trees = mutate(rows, slots, pair)
        truth = [{k: d.evaluate(trees[k]) for k in CLAIMS} for d in domains]
        if not pair:
            base = truth
        counts = ["/".join(str(v[k].bit_count()) for k in CLAIMS) for v in truth]
        print(
            "+".join(pair) or "base",
            "".join(labels[s] for s in pair) or "-",
            compare(base, truth, True),
            compare(base, truth, False),
            *counts,
        )


if __name__ == "__main__":
    run()
