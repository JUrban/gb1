"""Exact opportunities for lexical borrowing on the continuation trial."""

import argparse
import json
import re
import sys
import tarfile
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "44-local-qwen"
ROOT = HERE.parents[2]
sys.path.insert(0, str(KIT))
from next_pages import RUNS, SOURCES, TARGETS, excerpt, records, source
from score import word_edits

TOKEN = re.compile(r"([^a-zA-ZäöüÄÖÜßẞ]*)([a-zA-ZäöüÄÖÜßẞ]+)([^a-zA-ZäöüÄÖÜßẞ]*)")
EXCLUDE = {25, 30, 45, 53, 58, 59, 64, 85, 89, 90, 91, 113, 118}
PAIRS = list(zip(TARGETS[:8], TARGETS[8:], strict=True))


@dataclass(frozen=True)
class Row:
    p: int
    i: int
    first: str
    ref: str


def words(text):
    return set(re.findall("[a-zäöü]{3,}", text.lower().replace("ß", "ss")))


def core(token):
    m = TOKEN.fullmatch(token)
    return m[2].lower().replace("ß", "ss") if m else ""


def distance(ref, hyp):
    return word_edits(ref, hyp)["total"]


def cost(ref, first, donors):
    """Best whitespace edit cost with free insertion or replacement by any supplied word."""
    target = ref.split()
    price = [int(core(w) not in donors) for w in target]
    prev = [0]
    for c in price:
        prev.append(prev[-1] + c)
    for x in first.split():
        now = [prev[0] + 1]
        for j, (y, c) in enumerate(zip(target, price, strict=True)):
            now.append(
                min(prev[j + 1] + 1, now[-1] + c, prev[j] + (c if x != y else 0))
            )
        prev = now
    return prev[-1]


def one_apart(a, b):
    if len(a) == len(b):
        return sum(u != v for u, v in zip(a, b, strict=True)) == 1
    if len(a) > len(b):
        a, b = b, a
    return len(b) == len(a) + 1 and any(a == b[:i] + b[i + 1 :] for i in range(len(b)))


def edits(text, block):
    replacements = {}
    for j, w in enumerate(text.split()):
        x = core(w)
        if len(x) < 5 or x in block:
            continue
        choices = [y for y in block if len(y) >= 5 and one_apart(x, y)]
        if len(choices) == 1:
            m = TOKEN.fullmatch(w)
            replacements[j] = m[1] + choices[0] + m[3]
    return replacements


def apply(text, changes):
    return " ".join(changes.get(i, w) for i, w in enumerate(text.split()))


def rule(rows, blocks):
    stats = Counter(changes=0, help=0, harm=0, ties=0, rows_changed=0, saved=0)
    for row, block in zip(rows, blocks, strict=True):
        changes = edits(row.first, block)
        before = distance(row.ref, row.first)
        for j, y in changes.items():
            d = before - distance(row.ref, apply(row.first, {j: y}))
            stats[{1: "help", 0: "ties", -1: "harm"}[d]] += 1
        stats.update(
            changes=len(changes),
            rows_changed=int(bool(changes)),
            saved=before - distance(row.ref, apply(row.first, changes)),
        )
    return dict(stats)


def check_design():
    folds = json.loads((ROOT / "config/folds.json").read_text())
    banned = set(folds["test_pages_excluded"])
    f0 = set(folds["folds"][0]["pages"])
    if banned != {25, 45, 64, 85, 91, 113} or not set(SOURCES) <= f0 - EXCLUDE:
        raise ValueError("source exclusions changed")
    if len(TARGETS) != 16 or len(set(TARGETS)) != 16 or len(SOURCES) != 22:
        raise ValueError("trial size changed")
    for a, b in PAIRS:
        if (
            source("near", a),
            source("far", a),
            source("near", b),
            source("far", b),
        ) != (a + 1, b + 1, b + 1, a + 1):
            raise ValueError("different block assignments")
    if any(p in (source("near", p), source("far", p)) for p in TARGETS):
        raise ValueError("self source")


def archive():
    check_design()
    with tarfile.open(ROOT / "reports/correct_a1_lmb_text_v1.tar.gz") as t:
        data = json.load(t.extractfile("a1_lmb/score_opus_f0.json"))["rows"]
    rows = {p: [] for p in SOURCES}
    for r in data:
        p, i = r["key"]
        if p in rows:
            rows[p].append(Row(p, i, r["first"], r["ref"]))
    expected = json.loads((KIT / "next-counts.json").read_text())
    for p, rr in rows.items():
        rr.sort(key=lambda r: r.i)
        if len({r.i for r in rr}) != len(rr) or any(r.i < 0 for r in rr):
            raise ValueError("bad archive index")
        if p in TARGETS:
            found = (
                len(rr),
                sum(len(r.ref.split()) for r in rr),
                sum(distance(r.ref, r.first) for r in rr),
            )
            saved = expected["pages"][str(p)]
            if found != tuple(saved.get(k, 0) for k in ("rows", "tokens", "first")):
                raise ValueError(f"archive differs on {p}")
    return rows


def join(strings):
    values = [" ".join(s.split()) for s in strings]
    return "\n".join([s for s in values if s][:8])[:960]


def public(rows, physical=True, field="first"):
    return {
        p: words(join(getattr(r, field) for r in rr if not physical or r.i < 8))
        for p, rr in rows.items()
    }


def private(rows, data, frozen=None):
    # The same allowlist and provenance gate as the local reader.
    check_design()
    blocks = {}
    pages = {}
    hashes = {}
    for p, lines, digest in records(data):
        hashes[str(p)] = digest
        by_index = {r["line"]: r for r in lines}
        keys = {
            i
            for i, r in by_index.items()
            if (r.get("text") or "").strip() and not r.get("approx")
        }
        if keys != {r.i for r in rows[p]}:
            raise ValueError(f"private clean population differs on {p}")
        for r in rows[p]:
            item = by_index[r.i]
            if (item.get("lm_text") or "").split() != r.first.split() or item[
                "text"
            ].split() != r.ref.split():
                raise ValueError(f"private clean strings differ on {p}.{r.i}")
        blocks[p] = words(excerpt(lines))
        pages[p] = words(" ".join(row.get("lm_text") or "" for row in lines))
    if set(blocks) != set(SOURCES):
        raise ValueError("private pages missing")
    if frozen is not None and hashes != json.loads(
        (frozen / "sources.json").read_bytes()
    ):
        raise ValueError("recogniser hashes differ from the original trial")
    return blocks, pages


def gains(rows, blocks):
    out = Counter()
    for row, block in zip(rows, blocks, strict=True):
        offered = block - words(row.first)
        baseline = distance(row.ref, row.first)
        if baseline != cost(row.ref, row.first, set()):
            raise ValueError("scorer disagreement")
        out[row.p] += baseline - cost(row.ref, row.first, offered)
    return [out[p] for p in TARGETS]


def swap(near, far):
    delta = {p: x - y for p, x, y in zip(TARGETS, near, far, strict=True)}
    pair = [delta[a] + delta[b] for a, b in PAIRS]
    trials = Counter(
        sum(d * s for d, s in zip(pair, signs, strict=True))
        for signs in product([-1, 1], repeat=8)
    )
    return {
        "observed": sum(pair),
        "pair_deltas": pair,
        "at_least": sum(n for d, n in trials.items() if d >= sum(pair)),
        "assignments": sum(trials.values()),
        "min": min(trials),
        "max": max(trials),
    }


def breakdown(values):
    d = dict(zip(TARGETS, values, strict=True))
    return {"total": sum(values), "by_run": [sum(d[p] for p in run) for run in RUNS]}


def exposure(rows, blocks):
    """Post hoc. A spelling counts at most once per recipient row."""
    novel = [bank - words(row.first) for row, bank in zip(rows, blocks, strict=True)]
    long_only = [{w for w in bank if len(w) >= 4} for bank in novel]
    return {
        "rows_offered": sum(bool(x) for x in novel),
        "row_spelling_pairs": sum(map(len, novel)),
        "saved_with_four_or_more_letters": sum(gains(rows, long_only)),
    }


def evaluate(targets, blocks, own, apply_rule=True):
    report = {}
    paired = {}
    for arm in ["near", "far"]:
        use = [blocks[source(arm, r.p)] for r in targets]
        novel = [b - own[r.p] for r, b in zip(targets, use, strict=True)]
        opposite = "near" if arm == "far" else "far"
        distinct = [
            b - blocks[source(opposite, r.p)]
            for r, b in zip(targets, novel, strict=True)
        ]
        paired[arm] = {
            name: gains(targets, bank)
            for name, bank in [
                ("row_new", use),
                ("page_new", novel),
                ("page_new_exclusive", distinct),
            ]
        }
        report[arm] = {name: breakdown(g) for name, g in paired[arm].items()}
        report[arm]["exposure"] = exposure(targets, use)
        report[arm]["targets_empty"] = [
            p for p in TARGETS if not blocks[source(arm, p)]
        ]
        if apply_rule:
            report[arm]["rule"] = rule(targets, use)
    report["swaps"] = {
        name: swap(paired["near"][name], paired["far"][name])
        for name in ["row_new", "page_new"]
    }
    return report


def run(data=None, frozen=None):
    bank = archive()
    targets = [r for p in TARGETS for r in bank[p]]
    stats = [
        len(targets),
        sum(len(r.ref.split()) for r in targets),
        sum(distance(r.ref, r.first) for r in targets),
    ]
    if stats != [97, 545, 201]:
        raise ValueError("population changed")
    own = {p: words(" ".join(r.first for r in rr)) for p, rr in bank.items()}
    ahead = [words(join(o.first for o in bank[r.p] if o.i > r.i)) for r in targets]
    same = [own[r.p] for r in targets]
    report = {
        "targets": list(TARGETS),
        "runs": RUNS,
        "rows_tokens_errors": stats,
        "other_on_page": dict(
            **breakdown(gains(targets, same)), exposure=exposure(targets, same)
        ),
        "next_on_page": dict(
            **breakdown(gains(targets, ahead)),
            rule=rule(targets, ahead),
            exposure=exposure(targets, ahead),
        ),
        "physical": evaluate(targets, public(bank), own),
        "available": evaluate(targets, public(bank, False), own),
        "reference": evaluate(targets, public(bank, field="ref"), own, False),
    }
    if data is not None:
        blocks, initial = private(bank, data, frozen)
        report["actual"] = evaluate(targets, blocks, initial)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data",
        type=Path,
        help="Optional original data directory containing cv/a1_lmb",
    )
    parser.add_argument(
        "--next",
        type=Path,
        help="Verify raw hashes against kit 44 sources.json in this directory",
    )
    args = parser.parse_args()
    if args.next is not None and args.data is None:
        parser.error("--next requires --data")
    print(json.dumps(run(args.data, args.next), indent=2))
