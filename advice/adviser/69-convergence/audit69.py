"""Review the public H50 panel on the same proofs without and with repairs. No proof code runs."""

import csv
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "annotations/scholar_loop/ms2930"
O0 = "referee_second_brief"
S0 = O0 + "_sonnet"
O1 = "mendref"
S1 = O1 + "_sonnet"
S2 = "mendref_round2_sonnet"


def rows(path):
    return [
        x.split("\t")
        for x in path.read_text().splitlines()
        if x and not x.startswith("#")
    ]


def curated(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def decision(raw):
    """Column four. Preserve non-decisions as such."""
    x = raw.strip().lower()
    if x.startswith("not decided"):
        return "open"
    for word in ("no", "yes"):
        if re.match(word + r"\b", x):
            return word
    raise ValueError(raw)


def get(seq, i):
    if not 1 <= i <= len(seq):
        raise IndexError(i)
    return seq[i - 1]


def span(spec):
    a, _, b = spec.partition("-")
    start, end = int(a), int(b or a)
    assert 1 <= start <= end
    return range(start, end + 1)


@dataclass(frozen=True)
class Review:
    verdict: str
    page: str
    votes: tuple

    @property
    def marked(self):
        return {i for i, v in enumerate(self.votes, 1) if v == "no"}

    @property
    def passes(self):
        passed = self.verdict == "stands"
        clear = not self.marked
        matches = self.page == "yes"
        return {
            "stands": passed,
            "no_marks": clear,
            "page": matches,
            "clean": passed and clear and matches,
        }


def read(folder, proof):
    d = DATA / folder / proof
    [v] = rows(d / "referee.tsv")
    steps = rows(d / "steps.tsv")
    assert len(v) == 7 and steps and all(len(s) == 4 for s in steps)
    assert v[0] in ("stands", "stands, with a gap", "does not stand")
    assert v[3] in ("yes", "in part", "no")
    return Review(v[0], v[3], tuple(decision(s[3]) for s in steps))


def panel():
    indexes = {}
    for folder in (O0, S0, O1, S1, S2):
        provenance = json.loads((DATA / folder / "PROVENANCE.json").read_text())
        model = "opus" if folder in (O0, O1) else "sonnet"
        assert provenance["model"] == f"claude-{model}-5-6"
        assert provenance["brief"].startswith("config/scholar_referee2.md")
        ix = rows(DATA / folder / "index.tsv")
        indexes[folder] = {p: r for p, *r in ix}
        assert len(ix) == len(indexes[folder]) == provenance["readers"]
    assert indexes[O0] == indexes[S0] and indexes[O1] == indexes[S1]
    assert len(indexes[O0]) == 16 and len(indexes[O1]) == 12 and len(indexes[S2]) == 3
    reviews = {d: {p: read(d, p) for p in indexes[d]} for d in indexes}
    for p in indexes[O0]:
        if p.endswith("x"):
            for name in ("answer_flawed.md", "flaw.tsv"):
                assert (DATA / O0 / p / name).read_bytes() == (
                    DATA / S0 / p / name
                ).read_bytes()
        else:
            assert (DATA / "next" / p / "answer.md").is_file()
    for mend, source, target in [("mend", O0, O1), ("mend_round2", S1, S2)]:
        ix = rows(DATA / mend / "index.tsv")
        assert sorted(x[0] for x in ix) == sorted(indexes[target])
        for p, n, kind, _ in ix:
            assert indexes[source][p] == indexes[target][p]
            assert indexes[target][p][0] == p.removesuffix("x")
            assert (kind == "with a planted error") == p.endswith("x")
            assert (DATA / mend / p / "referee_steps.tsv").read_bytes() == (
                DATA / source / p / "steps.tsv"
            ).read_bytes()
            assert len(reviews[source][p].marked) == int(n)
    return reviews


def compare_issues(reviews):
    founders = {(p, i) for p in reviews[S1] for i in reviews[O0][p].marked}
    out = defaultdict(Counter)
    stages = defaultdict(lambda: defaultdict(list))
    seen = set()
    for item in curated("objections.tsv"):
        p, i = item["proof"], int(item["opus"])
        assert (p, i) in founders and (p, i) not in seen
        seen.add((p, i))
        kind = item["kind"]
        assert kind in ("ordinary", "plant", "consequence")
        assert kind == "ordinary" or p.endswith("x")
        for d, spec, tag in [(S0, "before", "early"), (S1, "after", "late")]:
            answers = {get(reviews[d][p].votes, k) for k in span(item[spec])}
            status = item[tag]
            assert answers <= {"yes", "no"} and status in {
                "same",
                "other",
                "partial",
                "yes",
                "qualified",
                "supplied",
            }
            assert ("no" in answers) == (status in ("same", "other")), (p, i, tag)
            stages[p][tag].append(status)
            for group in ["all", kind, "modified" if p.endswith("x") else "originals"]:
                out[group][tag + "_" + status] += 1
    assert seen == founders
    assert (
        len({x["proof"] for x in curated("objections.tsv") if x["kind"] == "plant"})
        == 8
    )
    return dict(out), stages


def proof_flags(items):
    return {
        "same": "same" not in items,
        "any_step": not {"same", "other"}.intersection(items),
        "covered": not {"same", "partial"}.intersection(items),
        "wide": not {"same", "other", "partial", "qualified", "supplied"}.intersection(
            items
        ),
    }


def pair_counts(pairs):
    return Counter(f"{int(x)}{int(y)}" for x, y in pairs)


def summary(reviews, stages, proofs):
    pairs = {}
    for criterion in ("same", "any_step", "covered", "wide"):
        pairs[criterion] = pair_counts(
            [
                tuple(
                    proof_flags(stages[p][tag])[criterion] for tag in ("early", "late")
                )
                for p in proofs
            ]
        )
    for first, last, arm in [
        (S0, S1, "Sonnet"),
        (O0, O1, "Opus"),
        (O0, S0, "before_OS"),
        (O1, S1, "after_OS"),
    ]:
        for flag in ("stands", "no_marks", "page", "clean"):
            pairs[arm + "_" + flag] = pair_counts(
                [
                    (reviews[first][p].passes[flag], reviews[last][p].passes[flag])
                    for p in proofs
                ]
            )
    return pairs


def leave_one_out(reviews, stages, proofs):
    tasks = {p.removesuffix("x") for p in proofs}
    dropped = []
    for task in sorted(tasks):
        remaining = [p for p in proofs if p.removesuffix("x") != task]
        pairs = summary(reviews, stages, remaining)
        dropped.append({k: c["01"] - c["10"] for k, c in pairs.items()})
    return {
        k: [min(d[k] for d in dropped), max(d[k] for d in dropped)] for k in dropped[0]
    }


def source(proof, iteration):
    if iteration:
        folder = "mend" if iteration == 1 else "mend_round2"
        path = DATA / folder / proof / "answer_v2.md"
    else:
        path = (
            DATA / O0 / proof / "answer_flawed.md"
            if proof.endswith("x")
            else DATA / "next" / proof / "answer.md"
        )
    return path.read_text().splitlines()


def later(reviews):
    out = {}
    expected = {
        (p, t, i)
        for t, d in enumerate((S1, S2), 1)
        for p, r in reviews[d].items()
        for i, v in enumerate(r.votes, 1)
        if v != "yes"
    }
    counts = defaultdict(Counter)
    for row in curated("later.tsv"):
        p, t, i = row["proof"], int(row["round"]), int(row["sonnet"])
        expected.remove((p, t, i))
        v = get(reviews[S1 if t == 1 else S2][p].votes, i)
        sentence = get(source(p, t), int(row["prose"]))
        assert sentence.strip() and source(p, t).count(sentence) == 1
        original = source(p, 0)
        assert original.count(sentence) <= 1
        location = original.index(sentence) + 1 if sentence in original else None
        early = get(reviews[S0][p].votes, int(row["earlier"]))
        out[f"{p}.{t}.{i}"] = {
            "vote": v,
            "identical_original_line": location,
            "prior_vote": early,
        }
        counts[f"round_{t}_{v}"]["n"] += 1
        counts[f"round_{t}_{v}"]["line_identical"] += int(location is not None)
        counts[f"round_{t}_{v}"]["early_no_at_step"] += int(early == "no")
    assert not expected
    return {"counts": counts, "trace": out}


def last(reviews):
    joined = {"t10": {21: "14-18"}, "t13": {12: "10", 14: "12"}, "t18": {12: "11-15"}}
    assert set(joined) == set(reviews[S2])
    for p, links in joined.items():
        assert set(links) == reviews[S1][p].marked
        assert all(
            get(reviews[S2][p].votes, i) == "yes"
            for x in links.values()
            for i in span(x)
        )
    assert len({get(source("t18", t), 15) for t in range(3)}) == 1
    cycle = [get(reviews[d]["t18"].votes, i) for d, i in [(S0, 2), (S1, 1), (S2, 1)]]
    return {
        "marks_rechecked": sum(map(len, joined.values())),
        "t18_singleton": cycle,
        "passes": {p: r.passes for p, r in reviews[S2].items()},
    }


def analyze():
    reviews = panel()
    issues, stages = compare_issues(reviews)
    proofs = sorted(stages)
    groups = {
        "all": proofs,
        "originals": [p for p in proofs if not p.endswith("x")],
        "modified": [p for p in proofs if p.endswith("x")],
    }
    return {
        "objections": issues,
        "by_proof": {k: summary(reviews, stages, g) for k, g in groups.items()},
        "omit_task": {k: leave_one_out(reviews, stages, g) for k, g in groups.items()},
        "later": later(reviews),
        "round_two": last(reviews),
    }


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
