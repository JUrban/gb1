"""Compare truth and outer-variable witnesses across all small interpretations."""

import re
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "config/scholar_tools"))
import logic  # noqa: E402

ALTS = ("xx", "xy", "yx", "yy")
EXCLUDE = {25, 45, 64, 85, 91, 113, 122}


def sites(t, bound=(), path=()):
    k = t[0]
    if k in ("all", "ex"):
        if t[1] not in "xy" or len(t[1]) != 1 or t[1] in bound:
            raise ValueError("outside two-variable fragment")
        yield from sites(t[2], bound + (t[1],), path + (2,))
    elif k == "pred":
        if len(t[2]) != 2 or not set(t[2]) <= set(bound):
            raise ValueError("not a closed binary occurrence")
        if len(bound) == 2:
            yield path, t[1], "".join(t[2])
    elif k in ("eq", "var"):
        raise ValueError("not in fragment")
    else:
        for i, child in enumerate(t[1:], 1):
            yield from sites(child, bound, path + (i,))


def corpus():
    src = ROOT / "annotations/scholar_loop/ms2930/results/results.tsv"
    out = defaultdict(list)
    for line in src.read_text().splitlines():
        rid, _, pages, _, _, formula, status, *_ = line.split("\t")
        if status not in ("proved on the page", "proved on the page with a repair"):
            continue
        if EXCLUDE.intersection(map(int, re.findall(r"\d+", pages))) or not all(
            c in formula for c in "xy"
        ):
            continue
        try:
            t = logic.parse(formula)
            choices = list(sites(t))
        except ValueError:
            continue
        if choices and 1 <= len(logic._signature(t)[0]) <= 2:
            out[t].append(rid)
    return out


def replace(t, path, args):
    if not path:
        assert t[0] == "pred"
        return ("pred", t[1], tuple(args))
    j = path[0]
    return t[:j] + (replace(t[j], path[1:], args),) + t[j + 1 :]


class World:
    """Bit i is one assignment to all binary relations."""

    def __init__(self, n, names):
        self.n = n
        self.names = sorted(names)
        self.top = (1 << (1 << (n * n * len(names)))) - 1
        self.bits = {}
        for i, key in enumerate(product(self.names, range(n), range(n))):
            width = 1 << i
            self.bits[key] = (self.top // ((1 << width) + 1)) << width

    def measure(self, t):
        outer = []

        def visit(s, env):
            k = s[0]
            if k == "pred":
                return self.bits[s[1], env[s[2][0]], env[s[2][1]]]
            if k in ("all", "ex"):
                values = tuple(visit(s[2], {**env, s[1]: i}) for i in range(self.n))
                if not env:
                    outer.append(values)
                result = values[0]
                for v in values[1:]:
                    result = result & v if k == "all" else result | v
                return result
            a = visit(s[1], env)
            if k == "not":
                return self.top ^ a
            b = visit(s[2], env)
            if k == "or":
                return a | b
            if k == "and":
                return a & b
            if k == "imp":
                return (self.top ^ a) | b
            assert k == "iff"
            return self.top ^ a ^ b

        value = visit(t, {})
        return value, tuple(outer)


def study():
    for t, ids in corpus().items():
        worlds = [World(n, logic._signature(t)[0]) for n in (1, 2, 3)]
        baselines = [w.measure(t) for w in worlds]
        assert all(a == w.top for w, (a, _) in zip(worlds, baselines, strict=True))
        for i, (path, name, original) in enumerate(sites(t), 1):
            outcomes = {}
            for alt in ALTS:
                new = replace(t, path, alt)
                vals = []
                for w, (base, witness) in zip(worlds, baselines, strict=True):
                    actual, outer = w.measure(new)
                    vals.append((actual != base, outer != witness))
                assert vals[0] == (False, False)
                outcomes[alt] = tuple(vals)
            yield ",".join(ids), i, name, original, outcomes


def run():
    counts = Counter()
    print("table slot symbol original valid_through_3 changed_witnesses_at_2")
    for rid, i, name, original, outs in study():
        keep = [a for a in ALTS if not any(v for v, _ in outs[a])]
        alarms = [a for a in ALTS if outs[a][1][1]]
        print(rid, i, name, original, ",".join(keep), ",".join(alarms) or "-")
        counts["slots"] += 1
        counts["unique"] += len(keep) == 1
        counts["fixed_letters"] += sum(len({a[j] for a in keep}) == 1 for j in (0, 1))
        for a, values in outs.items():
            if a == original:
                continue
            key = (
                "single"
                if sum(x != y for x, y in zip(a, original, strict=True)) == 1
                else "double"
            )
            counts[key] += 1
            counts[key + "_invalid2"] += values[1][0]
            counts[key + "_invalid3only"] += values[2][0] and not values[1][0]
            counts[key + "_witness_only"] += a in alarms and a in keep
            counts[key + "_not_flagged"] += a not in alarms and a in keep
    for k, v in sorted(counts.items()):
        print(k, v)


if __name__ == "__main__":
    run()
