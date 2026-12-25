"""Score frozen rival positions, without choosing particular rows from the key."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

import editdistance

from rival import RUNS, checked, design, require
from next_score import verify


def gate(top, three, count):
    if top >= 8:
        return 1
    return 3 if three >= 12 and count <= 400 else 0


def key(data, source, out):
    rows = checked(out)
    require(rows == design(data, source), "Different blind design")
    raw, answers, _ = verify(source, data)
    refs = {}
    originals = {}
    for p, lines in raw.items():
        for r in lines:
            k = p, r["line"]
            originals[k] = answers["near"].get(k, {}).get("strict", r.get("lm_text") or "").split()
            if (r.get("text") or "").strip() and not r.get("approx"):
                refs[k] = r["text"].split()
    trials = {}
    for row in rows:
        k = row["page"], row["row"]
        require(row["words"] == originals[k] and k not in trials, "Changed initial row")
        if k in refs:
            trials[k] = row
    require(len(trials) == 97 and sum(row["selected"] for row in trials.values()) == 81 and
            sum(len(refs[k]) for k in trials) == 545, "Different scoring set")
    return rows, trials, refs


def change(words, proposal):
    result = words.copy()
    i = proposal["i"]
    require(result[i] != proposal["rival"], "Not a substitution")
    result[i] = proposal["rival"]
    return result


def compare(rows, refs, choose):
    outcomes, runs = Counter(), Counter()
    for k, row in rows.items():
        words = row["words"]
        c = choose(row)
        before = editdistance.eval(words, refs[k])
        after = editdistance.eval(change(words, c), refs[k]) if c else before
        saved = before-after
        require(abs(saved) <= 1, "Not a single word")
        outcomes.update(rows=1, initial=before, errors=after, changed=int(bool(c)), helped=int(saved > 0),
                        harmed=int(saved < 0), neutral=int(bool(c) and not saved))
        group, = (i for i, g in enumerate(RUNS) if k[0] in g)
        runs[group] += saved
    require(outcomes["initial"] == 188, "Baseline changed")
    outcomes["saved_by_run"] = [runs[i] for i in range(len(RUNS))]
    return dict(outcomes)


def baseline(data, source, out):
    all_rows, rows, refs = key(data, source, out)
    result = {}
    for name, n in [("first", 1), ("three", 3), ("all", None)]:
        counts = Counter(contests=sum(len(row["contests"][:n]) for row in all_rows))
        for k, row in rows.items():
            words = row["words"]
            before = editdistance.eval(words, refs[k])
            gain = [before - editdistance.eval(change(words, c), refs[k]) for c in row["contests"][:n]]
            counts.update(rows=int(bool(gain)), scored=len(gain), helpful=gain.count(1),
                          harmful=gain.count(-1), neutral=gain.count(0), reachable=int(1 in gain))
        result[name] = counts
    require([result[n]["contests"] for n in ("first", "three", "all")] == [170, 301, 315],
            "Unexpected support")
    result["limit"] = gate(result["first"]["reachable"], result["three"]["reachable"], result["three"]["contests"])

    def pick(row):
        return next(iter(row["contests"]), None)

    def vote(row):
        c = pick(row)
        return c if c and c["support"] > c["kept"] else None

    result["switch"] = compare(rows, refs, pick)
    result["vote"] = compare(rows, refs, vote)
    return result


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for name in ("source", "data", "out"):
        ap.add_argument("--"+name, type=Path, required=True)
    opt = ap.parse_args()
    print(json.dumps(baseline(opt.data, opt.source, opt.out), indent=2))
