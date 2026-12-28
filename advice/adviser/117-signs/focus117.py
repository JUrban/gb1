"""Post-hoc length controls and localization of one-edit questions for the ink reader."""

import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import score117 as s

q = s.q


def loci(a, b):
    """Every one-edit location at any optimal cut, as half-open spans in original signs."""
    distance = q.p.dist(a, b) if len(a) == len(b) else q.fit(a, b)
    if distance != 1:
        return set()
    out = set()
    for cut in q.cuts(a, b):
        x, y = q.trim((a, b), cut)
        off_a = cut[0] if len(a) >= len(b) else 0
        off_b = cut[0] if len(b) > len(a) else 0
        da, db = int(len(x) >= len(y)), int(len(y) >= len(x))
        for i in range(min(len(x), len(y)) + 1):
            if i + da > len(x) or i + db > len(y):
                continue
            if x[:i] == y[:i] and x[i + da :] == y[i + db :]:
                out.add(((off_a + i, off_a + i + da), (off_b + i, off_b + i + db)))
    if not out:
        raise ValueError("one edit had no location")
    return out


def focus(a, b):
    """For unique locations also ask whether there are unchanged neighbours on both sides."""
    spans = loci(a, b)
    if not spans:
        return "several_edits"
    if len(spans) > 1:
        return "ambiguous"
    (((i, u), (j, v)),) = spans
    change = "substitution" if i < u and j < v else "gap"
    left = i > 0 and j > 0 and a[i - 1] == b[j - 1]
    right = u < len(a) and v < len(b) and a[u] == b[v]
    return change + ("_inside" if left and right else "_edge")


def length_check(rows, pairs):
    """The target is first in H92, correct in H93. Same code compares both."""
    groups = {k: [] for k in ("shorter", "equal", "longer")}
    for t in rows:
        a, b = pairs[t["old"]["number"]]
        x, y = (a, b) if t["target"] == "A" else (b, a)
        groups[
            "shorter" if len(x) < len(y) else "longer" if len(x) > len(y) else "equal"
        ].append(t)
    result = {
        k: dict(
            n=len(group), nearest=s.count(group, "nearest"), run=s.count(group, "run")
        )
        for k, group in groups.items()
    }
    for rule in ("nearest", "run"):
        means = [Fraction()] * 3
        for key in ["shorter", "longer"]:
            for t in groups[key]:
                votes = s.votes(t, rule, "distant")
                for v in votes:
                    j = s.j.s.outcome(v, t["target"])
                    means[j if key == "shorter" or j == 2 else 1 - j] += Fraction(
                        1, len(votes)
                    )
        result[rule + "_distant_shorter_longer_pass"] = [
            round(float(v), 2) for v in means
        ]
    return result


def report(old, new):
    frozen = s.frozen(new)
    signs, _ = s.join92(old, frozen["H92"])
    contexts = {
        k: pair
        for n in (1, 2)
        for page in q.pages92(n)
        for k, pair in page.pairs.items()
    }
    archived = {r["id"]: r for r in s.j.joined(old)}
    groups = {}
    for t in signs:
        k = t["old"]["number"]
        a, b = contexts[k]
        pair = (a, b) if t["target"] == "A" else (b, a)
        if pair != tuple(tuple(q.p.fnorm(archived[k][f])) for f in ("first", "second")):
            raise ValueError("display changed the signs")
        name = focus(a, b)
        groups.setdefault(name, []).append(t)
    h93 = [t for t in s.join93(frozen["H93"]) if t["kind"] == "readers"]
    pairs93 = {k: pair for p in q.pages93() for k, pair in p.pairs.items()}
    return dict(
        lengths1927=length_check(signs, contexts),
        lengths2930_real=length_check(h93, pairs93),
        loci={
            k: dict(
                questions=len(items),
                argument=Counter(t["argument"] for t in items),
                nearest=s.count(items, "nearest"),
                run=s.count(items, "run"),
            )
            for k, items in groups.items()
        },
    )


if __name__ == "__main__":
    first, second = map(Path, sys.argv[1:])
    print(
        json.dumps(
            report(first.read_bytes(), second.read_bytes()), sort_keys=True, indent=2
        )
    )
