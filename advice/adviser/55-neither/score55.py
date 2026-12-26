"""Evaluate frozen pairs at common reference positions, preserving unresolved results."""

import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from statistics import median

from cases55 import (
    HERE,
    PANELS,
    Pair,
    archive,
    arm,
    freeze,
    select,
    singles,
    tokens,
    tr,
)

sys.path.insert(0, str(HERE.parent / "44-local-qwen"))
import h19_score as ha
import h20_score as hb
import h25_score as hn


def distance(x, y):
    col = list(range(len(y) + 1))
    for i, a in enumerate(x):
        t = [i + 1]
        for j, b in enumerate(y):
            t.append(min(col[j] + (a != b), col[j + 1] + 1, t[-1] + 1))
        col = t
    return col[-1]


def spread(triples):
    raw = []
    relative = []
    lengths = []
    for a, b, c in triples:
        ds = [distance(x, c) for x in (a, b)]
        raw.append(min(ds))
        lengths.append(len(c))
        relative.append(
            min(
                Fraction(d, max(len(x), len(c)))
                for d, x in zip(ds, (a, b), strict=True)
            )
        )
    return {
        "n": len(raw),
        "median_ratio": round(float(median(relative)), 6) if raw else None,
        "median_length": median(lengths) if raw else None,
        "ratio_at_most_half": sum(r <= Fraction(1, 2) for r in relative),
        "one_edit": raw.count(1),
    }


def category(x, y, c):
    if x == c:
        return "agreed_exact" if y == c else "chain_only"
    if y == c:
        return "rival_only"
    kinds = {tr.pair_class(s, c) for s in (x, y)}
    if tr.STEM in kinds:
        return "ending"
    if tr.PART in kinds:
        return "part"
    if kinds != {tr.DIFF}:
        raise ValueError("unclassified word")
    return "third"


def anchored(a, b, c, i, j, k):
    edges = (singles(a, b), singles(a, c), singles(b, c))

    def flank(delta):
        u, v, w = i + delta, j + delta, k + delta
        pos = (u, v, w)
        if pos == ((-1,) * 3 if delta < 0 else (len(a), len(b), len(c))):
            return True
        return (
            edges[0].get(u) == v
            and edges[1].get(u) == w
            and edges[2].get(v) == w
            and a[u] == b[v] == c[w]
            and tr.is_word(a[u])
        )

    return flank(-1) and flank(1)


@dataclass(frozen=True)
class Result:
    pair: Pair
    triple: tuple
    kind: str
    anchored: bool
    check: str | None


def evaluate(q, a, b, c, known):
    i, j = q.i, q.j
    x, y = a[i], b[j]

    def unresolved(reason):
        return Result(q, (), reason, False, None)

    left, right = singles(a, c).get(i), singles(b, c).get(j)
    if left is None or right is None:
        return unresolved("unpaired")
    if left != right:
        return unresolved("different_index")
    z = c[left]
    if not z.isalpha() or len(z) < 2:
        return unresolved("not_word")
    hit = known.get((q.row, a, i, z))
    return Result(q, (x, y, z), category(x, y, z), anchored(a, b, c, i, j, left), hit)


def read_votes():
    # The first worker's archive can differ in punctuation from the historical packet.
    d = {}
    excluded = set(json.loads(hb.source("set_b_word_division.json"))) | {"r1-19"}
    for file, mod in (("set_a", ha), ("set_b", hb)):
        rows = mod.source(f"KEY_{file}.json")
        fp = ha.KEYS[file] if mod == ha else hb.KEY
        if hn.digest(rows) != fp:
            raise ValueError("key changed")
        verified = {r: mod.choices(r) for r in ("opus", "sol")}
        files = {}
        for it in json.loads(rows):
            if it["id"] in excluded or it["kind"] == "control":
                continue
            path = hn.position(it["id"])
            folder, number = path.rsplit("/items/", 1)
            mapped = []
            for who, suffix in (("opus", "_opus"), ("sol", "")):
                where = folder + "/answers" + suffix + ".tsv"
                if where not in files:
                    files[where] = {
                        p[0]: (p[1], int(p[2]))
                        for line in mod.source(where).decode().splitlines()
                        if (p := line.split("\t"))
                    }
                pick, conf = files[where][number[:-4]]
                if pick != verified[who][path]:
                    raise ValueError("vote mismatch")
                mapped.append(it["role"].get(pick) if conf >= 90 else None)
            words = it["sent"].split()
            j = it["nth"] - 1
            if words[j] != "____":
                raise ValueError("bad blank")
            i = len(tokens(" ".join(words[:j])))
            words[j] = it["hyp"]
            k = (
                (it["fold"], it["page"], it["row"]),
                tokens(" ".join(words)),
                i,
                it["ref"],
            )
            if k in d:
                raise ValueError("duplicate location")
            d[k] = mapped[0] if mapped[0] == mapped[1] and mapped[0] else "not_joint"
    if Counter(d.values()) != {"reading": 28, "reference": 2, "not_joint": 88}:
        raise ValueError("original vote counts differ")
    return d


def n_panel():
    raw = hn.source("KEY_set_n.json")
    if hn.digest(raw) != hn.KEY:
        raise ValueError("N key changed")
    groups = defaultdict(list)
    for d in json.loads(raw):
        if d["kind"] == "replaced":
            t = tuple(tr.core(d["cand"][s]) for s in ("A", "B")) + (
                tr.core(d["truth"]),
            )
            groups["all"].append(t)
            groups[d["group"]].append(t)
    if {k: len(v) for k, v in groups.items()} != {
        "all": 32,
        "confusable": 14,
        "distant": 18,
    }:
        raise ValueError("N roster")
    return {
        k: dict(spread(v), types=dict(Counter(category(*t) for t in v)))
        for k, v in groups.items()
    }


def summary(res):
    total = len(res)
    linked = [t for t in res if t.triple]
    keep = [t for t in linked if t.kind == "third"]
    anchored_only = [t for t in linked if t.anchored]
    return {
        "n": total,
        "linked": len(linked),
        "types": dict(Counter(t.kind for t in res)),
        "anchored_types": dict(Counter(t.kind for t in anchored_only)),
        "third": spread(t.triple for t in keep),
        "anchored_third": spread(t.triple for t in keep if t.anchored),
        "third_pages": len({t.pair.row[1] for t in keep}),
        "third_by_fold": dict(Counter(str(t.pair.row[0]) for t in keep)),
        "joint_checks_on_third": dict(Counter(t.check or "no_key_match" for t in keep)),
        "third_without_joint_chain": spread(
            t.triple for t in keep if t.check != "reading"
        ),
    }


def score_panel(readings, refs, known, panel):
    pairs, _ = select(readings, panel)
    output = {}
    for kind, questions in pairs.items():
        results = []
        for q in questions:
            row = readings[q.row]
            results.append(
                evaluate(q, row["chain"], row[arm(panel)], refs[q.row], known)
            )
        output[kind] = results
    return output


def run():
    readings, _ = archive()
    if freeze(readings) != json.loads((HERE / "selected.json").read_text()):
        raise ValueError("rebuild differs")
    again, refs = archive(scoring=True)
    if again != readings:
        raise ValueError("changed archive")
    known = read_votes()
    result = {"planted": n_panel()}
    for panel in PANELS:
        scores = score_panel(readings, refs, known, panel)
        result[panel] = {kind: summary(rows) for kind, rows in scores.items()}
    return result


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
