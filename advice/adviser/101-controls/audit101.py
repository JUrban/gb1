"""Evaluate the paired H91 design, or score a fresh reader outside Git."""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import match101 as m
import packet101 as packet

sys.path.insert(0, str(m.HERE.parent / "100-copy"))
import audit100 as a  # noqa: E402


def profile(sites):
    return dict(
        n=len(sites),
        edge=sum(s.edge for s in sites),
        has_formula=sum(bool(s.formulas) for s in sites),
        plain=sum(s.plain for s in sites),
        usable=sum(s.usable for s in sites),
    )


def coverage(sites, pool):
    shapes = {s.shape for s in pool}
    local = {(s.page, s.shape) for s in pool}
    return dict(
        any_page=sum(s.shape in shapes for s in sites),
        same_page=sum((s.page, s.shape) in local for s in sites),
    )


def length_vote(s, empty, formula):
    """Vote for empty, excluding every training site on the query page."""

    def nearest(group):
        return min(s.distance(t) for t in group if t.page != s.page)

    x, y = nearest(empty), nearest(formula)
    return 0.5 if x == y else float(x < y)


def detectors(empty, formula):
    def score(vote):
        x = sum(vote(s) for s in empty)
        y = sum(1 - vote(s) for s in formula)
        return dict(
            empty_credit=x,
            formula_credit=y,
            balanced_accuracy=round(0.5 * (x / len(empty) + y / len(formula)), 6),
        )

    return dict(
        plain=score(lambda s: s.plain),
        lengths=score(lambda s: length_vote(s, empty, formula)),
    )


def keys():
    with (m.H91 / "places.tsv").open() as f:
        return {
            int(x["number"]): a.lm.norm(x["key"])
            for x in csv.DictReader(f, delimiter="\t")
            if x["kind"] == "formula taken out"
        }


def grade(reading, expected):
    kind, signs = reading
    if kind == "not determined":
        return "abstain"
    if kind == "nothing":
        return "correct" if expected is None else "false_empty"
    return "correct" if expected is not None and signs == expected else "wrong_formula"


def audit():
    text = (m.H91 / "pages.md").read_text()
    groups, pool, choices, pairs = m.plan(text, m.kinds())
    old, real, formula = groups["empty"], groups["asked"], groups["formula"]
    new, paired = [p.gap for p in pairs], [p.target for p in pairs]
    packet.rebuild(text, {s.number for s in old}, pairs)
    pools = dict(
        old=old,
        new=new,
        formula=formula,
        paired=paired,
        candidates=pool,
        any_pair=[p.gap for opts in choices.values() for p in opts],
        cross_page_pair=[c for c in pool if c.shape in {s.shape for s in formula}],
    )
    result = dict(
        main_rows=sum(1 for _ in m.main_rows(text)),
        candidate_rows=len({(s.page, s.row) for s in pool}),
        possible_pairs=sum(len(v) for v in choices.values()),
        pairable_formulas=len({pair.target for v in choices.values() for pair in v}),
        possible_pages=len(choices),
        pair_costs=sorted(p.cost for p in pairs),
        profiles={
            k: profile(pools[k])
            for k in ("old", "new", "formula", "paired", "candidates")
        },
        detectors=dict(
            old=detectors(old, formula),
            new=detectors(new, formula),
            paired=detectors(new, paired),
        ),
    )
    # Until here no archived answer or formula key has entered an analysis.
    a.verify(m.H91)
    answers = {
        i: a.ma.kind_of(x[0])
        for i, x in a.ma.read_answers(m.H91 / "opus/answers.tsv").items()
    }
    gold = keys()
    nothing = [s for s in real if answers[s.number][0] == "nothing"]
    # Post hoc. Which of the "nothing" answers are still unresolved?
    decisions = {r["id"]: r["decision"] for r in a.load(m.H91)["marks"]}
    open_nothing = [s for s in nothing if decisions[s.number] == "the mark stays"]
    removed = [s for s in nothing if decisions[s.number] == "taken out"]
    groups = dict(
        real=real, said_nothing=nothing, open_nothing=open_nothing, removed=removed
    )
    result["profiles"].update({k: profile(v) for k, v in groups.items()})
    result["coverage"] = {
        group: {
            k: coverage(v, controls)
            for k, controls in pools.items()
            if group != "formula" or k in {"old", "new", "candidates"}
        }
        for group, v in dict(**groups, formula=formula).items()
    }
    result["open_nothing_rows"] = Counter(
        "short"
        if s.index + s.right < 2
        else "unclassified_flank"
        if "other" in s.types
        else "eligible"
        if s.usable
        else "other"
        for s in open_nothing
    )
    result["archived_formula_scores"] = {
        k: Counter(grade(answers[s.number], gold[s.number]) for s in v)
        for k, v in dict(paired=paired, all=formula).items()
    }
    return result


def read_new(folder, revised, n):
    if (folder / "pages.md").read_bytes() != revised.encode() or (
        folder / "TASK.md"
    ).read_bytes() != (m.H91 / "TASK.md").read_bytes():
        raise ValueError("unexpected packet")
    answers = {}
    with (folder / "answers.tsv").open() as f:
        for row in f:
            parts = row.rstrip("\n").split("\t")
            if len(parts) != 4 or not all(x.strip() for x in parts):
                raise ValueError("four nonempty columns required")
            num, raw, certainty, _ = map(str.strip, parts)
            if (
                num != str(len(answers) + 1)
                or not certainty.isdecimal()
                or not 0 <= int(certainty) <= 100
            ):
                raise ValueError(
                    "expected consecutive IDs and integer certainty from 0 to 100"
                )
            reading = a.ma.kind_of(raw)
            if not (
                raw == reading[0]
                and raw in ("nothing", "not determined")
                or reading[0] == "formula"
                and m.v.MATH.fullmatch(raw)
            ):
                raise ValueError("unrecognized answer")
            answers[int(num)] = reading
    if len(answers) != n:
        raise ValueError("wrong answer count")
    return answers


def score_reader(folder):
    revised, mapping, pairs = packet.packet()
    a.verify(m.H91)
    answers = read_new(folder, revised, len(mapping))
    gold = keys()
    sites, _ = m.collect(revised)
    positive, empty, asked = {}, {}, Counter()
    for n, old in mapping.items():
        if not old:
            empty[sites[n].page] = grade(answers[n], None)
        elif old in gold:
            positive[old] = grade(answers[n], gold[old])
        else:
            asked[answers[n][0]] += 1
    joint = [(positive[p.target.number], empty[p.gap.page]) for p in pairs]
    return dict(
        real_responses=asked,
        all_formula=Counter(positive.values()),
        paired_formula=Counter(x for x, _ in joint),
        new_empty=Counter(empty.values()),
        both_correct=sum(x == y == "correct" for x, y in joint),
        pairs=len(joint),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reader",
        type=Path,
        help="private folder after hand-in, with answers.tsv in order",
    )
    folder = parser.parse_args().reader
    print(
        json.dumps(
            audit() if folder is None else score_reader(folder),
            sort_keys=True,
            indent=2,
        )
    )
