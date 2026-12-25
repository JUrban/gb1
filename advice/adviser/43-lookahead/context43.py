"""Train on distinct pages outside the query fold. Keep the query reference away from the voter."""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "advice/adviser/41-endings"))
from ceiling41 import LETTERS, cost, folds_data, keep, oracle, possible, score

DIRS = {"left": (-1,), "right": (1,), "both": (-1, 1)}
RESERVED = {25, 45, 64, 85, 91, 113}


def page_folds():
    meta = json.loads((ROOT / "config/folds.json").read_text())
    pg = {p: r["fold"] for r in meta["folds"] for p in r["pages"]}
    if set(meta["test_pages_excluded"]) != RESERVED or set(pg) & RESERVED:
        raise ValueError("page exclusions changed")
    return pg


def segments(row):
    group = []
    prev = None
    for j, w in sorted(row.items()):
        if prev is not None and j != prev + 1 and group:
            yield group
            group = []
        group.extend(score.words(w))
        prev = j
    if group:
        yield group


def sources(folds):
    rows = defaultdict(dict)
    with (ROOT / "transcription/occurrences.tsv").open() as fp:
        for a in csv.DictReader(fp, delimiter="\t"):
            p = int(a["page"])
            if p not in folds or p in RESERVED:
                continue
            r, j = int(a["line"]), int(a["word"])
            if not keep((p, r)) or a["alignment"] not in {"hand", "hand~"}:
                continue
            if j in rows[p, r]:
                raise ValueError("duplicate word index")
            rows[p, r][j] = a["written"]
    return [(p, seq) for (p, r), row in sorted(rows.items()) for seq in segments(row)]


def context(words, i, d, k):
    if 0 <= i + d * k < len(words):
        return tuple(words[i + d * j] for j in range(1, k + 1))
    return ()


def train(examples, folds, held, rev=False):
    bank = defaultdict(set)
    for p, seq in examples:
        if p in RESERVED or p not in folds:
            raise ValueError("not development")
        if folds[p] == held:
            continue
        if rev:
            seq = seq[::-1]
        for i, w in enumerate(seq):
            for d in (-1, 1):
                for k in (1, 2):
                    seqkey = context(seq, i, d, k)
                    if seqkey:
                        bank[d, seqkey, w].add(p)
    return bank


def evidence(bank, seq, i, k):
    w = seq[i]
    return {
        alt: {
            d: (bank.get((d, c, w), set()), bank.get((d, c, alt), set()))
            for d in (-1, 1)
            if (c := context(seq, i, d, k))
        }
        for (alt,) in possible(w, LETTERS)[1:]
    }


def decide(table, dirs):
    votes = set()
    veto = set()
    support = set()
    seen = set()
    for alt, row in table.items():
        for d in dirs:
            same, other = row.get(d, (set(), set()))
            if other:
                support.add(alt)
                if same:
                    seen.add(alt)
            if len(other) >= 2 and not same:
                votes.add(alt)
            if len(same) >= 2 and not other:
                veto.add(alt)
    if len(votes) > 1:
        status = "competing"
    elif votes & veto:
        status = "conflict"
    elif votes:
        status = "change"
    else:
        status = "keep"
    return next(iter(votes)) if status == "change" else None, status, support, seen


def proposals(bank, seq, dirs, k):
    actions = {}
    supports = {}
    counts = Counter(positions=len(seq))
    for i, w in enumerate(seq):
        table = evidence(bank, seq, i, k)
        choice, status, offered, both = decide(table, dirs)
        counts[status] += 1
        counts["eligible"] += int(bool(table))
        counts["other_seen"] += int(bool(offered))
        counts["both_seen"] += int(bool(both))
        if offered:
            supports[i] = offered
        if choice:
            pages = {
                d: sorted(table[choice][d][1])
                for d in dirs
                if d in table[choice]
                and len(table[choice][d][1]) >= 2
                and not table[choice][d][0]
            }
            actions[i] = (choice, pages)
    return actions, supports, counts


def reachable(ref, seq, offers):
    return oracle(
        ref,
        [[[t] for t in [w, *sorted(offers.get(i, ()))]] for i, w in enumerate(seq)],
        infix=False,
    )


def judge(ref, seq, key, acts, offers, tally, detail):
    # Score after all proposals are frozen. No iterative edits.
    before = cost(ref, seq)
    result = seq.copy()
    for i, (new, pages) in acts.items():
        result[i] = new
        net = before - cost(ref, seq[:i] + [new] + seq[i + 1 :])
        tally[{1: "help", 0: "neutral", -1: "harm"}[net]] += 1
        if detail is not None:
            detail.append(
                [
                    *key,
                    i,
                    seq[i],
                    new,
                    net,
                    *[",".join(map(str, pages.get(d, []))) or "-" for d in (-1, 1)],
                ]
            )
    tally["changed_rows"] += int(bool(acts))
    tally["saved"] += before - cost(ref, result)
    tally["seen_oracle"] += before - reachable(ref, seq, offers)
    tally["voted_oracle"] += before - reachable(
        ref, seq, {i: [w] for i, (w, _) in acts.items()}
    )


def run():
    folds = page_folds()
    examples = sources(folds)
    out = {
        "example_runs": len(examples),
        "example_pages": len({p for p, _ in examples}),
        "example_words": sum(len(ws) for p, ws in examples),
    }
    rows = {}
    for f, batch in folds_data():
        for r, l, _ in batch:
            key = tuple(r["key"])
            if not keep(key):
                continue
            if key in rows or folds[key[0]] != f:
                raise ValueError("bad row")
            rows[key] = (
                f,
                score.words(r["first"]),
                score.words(l["strict"]),
                score.words(r["ref"]),
            )
    if len(rows) != 532:
        raise ValueError("archive changed")
    out["rows"] = len(rows)
    out["reference_words"] = sum(len(ref) for f, a, b, ref in rows.values())
    banks = {
        (f, rev): train(examples, folds, f, rev)
        for f in {r[0] for r in rows.values()}
        for rev in (False, True)
    }
    detail = []
    for slot, stage in [(2, "final"), (1, "first")]:
        baseline = sum(cost(r[3], r[slot]) for r in rows.values())
        cap = baseline - sum(cost(r[3], r[slot], LETTERS) for r in rows.values())
        if (baseline, cap) != {"final": (313, 61), "first": (709, 109)}[stage]:
            raise ValueError("kit 41 did not replay")
        report = out[stage] = {"baseline": baseline, "ceiling": cap}
        for k in [1, 2]:
            for rev in [False, True]:
                for name, dirs in DIRS.items():
                    tag = f"{name}_{k}" + ("_reverse" if rev else "")
                    total = Counter(
                        help=0, harm=0, neutral=0, conflict=0, competing=0, change=0
                    )
                    for key, r in sorted(rows.items()):
                        seq = r[slot]
                        acts, offers, stats = proposals(banks[r[0], rev], seq, dirs, k)
                        total.update(stats)
                        judge(
                            r[3],
                            seq,
                            key,
                            acts,
                            offers,
                            total,
                            detail if stage == "final" and tag == "both_1" else None,
                        )
                    total["errors"] = baseline - total["saved"]
                    report[tag] = dict(total)
    return out, detail


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--detail", type=Path)
    a = p.parse_args()
    counts, details = run()
    if a.detail:
        with a.detail.open("w") as out:
            writer = csv.writer(out, delimiter="\t", lineterminator="\n")
            writer.writerow(
                [
                    "page",
                    "row",
                    "position",
                    "given",
                    "proposal",
                    "saved_alone",
                    "left_pages",
                    "right_pages",
                ]
            )
            writer.writerows(details)
    print(json.dumps(counts, indent=2))
