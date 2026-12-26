"""Count H62 proof-step ratings keyed by answer and label. No step text in the output."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from statistics import mean

DATA = Path(__file__).resolve().parents[3] / "annotations/scholar_loop"


@dataclass(frozen=True)
class Step:
    source: str
    check: str
    principle: bool
    reread: bool


@dataclass(frozen=True)
class Judgment:
    support: str
    claim: str
    location: str


def source(c):
    origin = c[3].lower()
    if origin.startswith("on the page"):
        group = "page"
    elif origin.startswith("from the lecture"):
        group = "lecture"
    elif origin.startswith("supplied"):
        group = "supplied"
    else:
        raise ValueError("unknown step source")
    how = c[5].lower()
    if "program" in how or re.search(r"\bk\d", how):
        check = "program"
    elif "hand" in how:
        check = "hand"
    elif "not" in how:
        check = "unchecked"
    else:
        raise ValueError("unknown check type")
    return Step(group, check, c[4] not in ("", "-"), "anew" in origin)


def vote(s):
    m = re.match(r"(yes|no)\b", s.lower())
    return m[1] if m else "undecided"


def judge(c):
    where = c[4].lower()
    if where.startswith("in part"):
        loc = "part"
    elif where in ("-", ""):
        loc = "na"
    elif where.startswith("- ("):
        loc = "dash_with_note"
    else:
        loc = vote(where)
        if loc == "undecided":
            raise ValueError("unknown location")
    return Judgment(vote(c[3]), vote(c[1]), loc)


def table(path, parse, width):
    out = {}
    for line in path.read_text(encoding="utf8").splitlines():
        if not line.strip():
            continue
        c = [cell.strip() for cell in line.split("\t")]
        if len(c) != width or not re.fullmatch(r"S\d+[a-z]?", c[0]) or c[0] in out:
            raise ValueError("wrong field count, invalid or repeated step label")
        out[c[0]] = parse(c)
    if not out:
        raise ValueError("empty step file")
    return out


def ts(root):
    """Support both published H62 folders and the host's readers directory."""
    d = root / "readers" if (root / "readers").is_dir() else root
    files = {p.parent.name: p for p in d.glob("*/steps.tsv")}
    if not files:
        raise ValueError("no step files")
    return files


def align(reader, referee):
    writers = ts(reader)
    rows = {}
    for item, file in ts(referee).items():
        if item not in writers:
            raise ValueError("missing reader")
        a = table(writers[item], source, 6)
        b = table(file, judge, 5)
        if a.keys() != b.keys():
            raise ValueError("step labels do not agree")
        for key in a:
            rows[item, key] = (a[key], b[key])
    return rows


def counts(rows):
    return dict(
        n=len(rows),
        unsupported=sum(j.support == "no" for s, j in rows.values()),
        support_undecided=sum(j.support == "undecided" for s, j in rows.values()),
        false_claim=sum(j.claim == "no" for s, j in rows.values()),
        claim_undecided=sum(j.claim == "undecided" for s, j in rows.values()),
    )


def groups(rows, fn):
    out = defaultdict(dict)
    for k, (s, j) in rows.items():
        out[fn(s, j)][k] = (s, j)
    return out


def by_question(rows):
    out = defaultdict(dict)
    for k, v in rows.items():
        out[k[0]][k] = v
    return out


def pct(rows):
    return 100 * sum(j.support == "no" for s, j in rows.values()) / len(rows)


def objections(rows):
    rejected = {k: v for k, v in rows.items() if v[1].support == "no"}
    sizes = [len(q) for q in by_question(rejected).values()]
    return dict(
        n=len(rows),
        unsupported=len(rejected),
        questions_hit=len(sizes),
        max_per_question=max(sizes, default=0),
        rejected_by_claim=dict(Counter(j.claim for _, j in rejected.values())),
    )


def diagnostics(rows):
    result = {
        "all": counts(rows),
        "questions": len(by_question(rows)),
        "equal_question_pct": round(mean(map(pct, by_question(rows).values())), 3),
    }
    partitions = {
        "source": lambda s, j: s.source,
        "check": lambda s, j: s.check,
        "principle": lambda s, j: "implicit" if s.principle else "none",
        "read_anew": lambda s, j: "reread" if s.reread else "other",
        "location": lambda s, j: j.location,
        "claim": lambda s, j: j.claim,
        "source_location": lambda s, j: s.source + "/" + j.location,
        "source_check": lambda s, j: s.source + "/" + s.check,
    }
    for label, fn in partitions.items():
        result[label] = {k: counts(v) for k, v in groups(rows, fn).items()}
    placed = {
        k: v
        for k, v in rows.items()
        if v[0].source == "page" and v[1].location == "yes"
    }
    result["placed_page"] = objections(placed)
    result["placed_page_true"] = objections(
        {k: v for k, v in placed.items() if v[1].claim == "yes"}
    )
    result["true"] = objections({k: v for k, v in rows.items() if v[1].claim == "yes"})
    return result


def standardize(left, right, fn):
    a, b = (groups(x, fn) for x in (left, right))
    if set(a) != set(b):
        raise ValueError("missing comparison stratum")
    result = {}
    for lbl, weights in [
        ("left", {k: len(a[k]) for k in a}),
        ("right", {k: len(b[k]) for k in a}),
        ("pool", {k: len(a[k]) + len(b[k]) for k in a}),
    ]:
        lo, hi = (
            sum(pct(data[k]) * w for k, w in weights.items()) / sum(weights.values())
            for data in (a, b)
        )
        result[lbl] = dict(
            left_pct=round(lo, 3),
            right_pct=round(hi, 3),
            gap_pp=round(lo - hi, 3),
            contribution_pp={
                str(k): round(w * (pct(a[k]) - pct(b[k])) / sum(weights.values()), 3)
                for k, w in weights.items()
            },
        )
    return result


def compare(a, b):
    dropped = []
    for i, j in product(by_question(a), by_question(b)):
        x = {k: r for k, r in a.items() if k[0] != i}
        y = {k: r for k, r in b.items() if k[0] != j}
        dropped.append(pct(x) - pct(y))
    out = dict(
        raw_gap_pp=round(pct(a) - pct(b), 3),
        equal_question_gap_pp=round(
            mean(map(pct, by_question(a).values()))
            - mean(map(pct, by_question(b).values())),
            3,
        ),
        drop_one_each=dict(
            n=len(dropped), low=round(min(dropped), 3), high=round(max(dropped), 3)
        ),
        source_mix=standardize(a, b, lambda s, j: s.source),
    )
    for label, fn in [
        ("check", lambda s, j: s.check),
        ("principle", lambda s, j: s.principle),
    ]:
        if set(groups(a, fn)) == set(groups(b, fn)):
            out[label + "_mix"] = standardize(a, b, fn)
    return out


def paired(a, b):
    if not b.keys() <= a.keys() or any(b[k][0] != a[k][0] for k in b):
        raise ValueError("unmatched second referee")
    out = {"n": len(b), "questions": len(by_question(b))}
    for tag, condition in [
        ("true_claim", lambda j: j.claim == "yes"),
        ("unsupported", lambda j: j.support == "no"),
        ("false_claim", lambda j: j.claim == "no"),
        ("unsupported_and_false", lambda j: j.support == "no" and j.claim == "no"),
        ("location_partial_or_no", lambda j: j.location in ("part", "no")),
    ]:
        aa = {k for k in b if condition(a[k][1])}
        bb = {k for k in b if condition(b[k][1])}
        out[tag] = dict(
            both=len(aa & bb),
            sonnet_only=len(aa - bb),
            opus_only=len(bb - aa),
            neither=len(b) - len(aa | bb),
        )
    return out


def bounds_1934(left):
    """All allocations of the 14 objections across the published 1934 sources.

    Counts only, from reports/scholar_loop.md at 57f1224c, stage 8b.
    Standardize to the 1927 source proportions, ignoring question membership.
    """
    sizes = dict(page=90, lecture=12, supplied=72)
    total = 14
    mix = {
        k: len(sub) / len(left)
        for k, sub in groups(left, lambda s, j: s.source).items()
    }
    if sizes.keys() != mix.keys():
        raise ValueError("source mix changed")
    rates = []
    for triple in product(*(range(min(total, size) + 1) for size in sizes.values())):
        if sum(triple) != total:
            continue
        rate = sum(mix[k] * v / sizes[k] for k, v in zip(sizes, triple, strict=True))
        rates.append(100 * rate)
    return dict(
        source_counts=sizes,
        unsupported=total,
        allocations=len(rates),
        standardized_1934_pct=[round(min(rates), 3), round(max(rates), 3)],
        gap_1927_minus_1934_pp=[
            round(pct(left) - max(rates), 3),
            round(pct(left) - min(rates), 3),
        ],
        max_page_1934_pct=round(100 * total / sizes["page"], 3),
    )


def published():
    sonnet = {}
    results = {}
    for year in ["1927", "2930"]:
        root = DATA / ("ms" + year)
        a = align(root / "argue", root / "argue_referee_sonnet")
        b = align(root / "argue", root / "argue_referee_opus")
        sonnet[year] = a
        results[year] = {"sonnet": diagnostics(a), "paired": paired(a, b)}
    results["left_1927_right_2930"] = compare(sonnet["1927"], sonnet["2930"])
    results["bounds_1934"] = bounds_1934(sonnet["1927"])
    return results


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cohort", nargs=2, type=Path, metavar=("ANSWERS", "REVIEWS"))
    args = cli.parse_args()
    output = diagnostics(align(*args.cohort)) if args.cohort else published()
    print(json.dumps(output, sort_keys=True, indent=2))
