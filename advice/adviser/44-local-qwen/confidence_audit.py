"""Audit printed confidence for changed Qwen strict tokens only, without inference."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import tarfile

from shared_words import unique_pairs
from correct import pairs, word_marks, category_p
from htr.charset import normalize
from qwen_local import ALIAS, PORT, VerifyCache, decode, read_one
from next_pages import TARGETS
import score
import visibility

require = score.require


def declarations(changes):
    result = []
    for c in changes:
        require(type(c["sure"]) is int and 0 <= c["sure"] <= 100 and
                c["kind"] in {"raw", "alt", "ending", "conjecture"}, "invalid declaration")
        result.append((normalize(c["to"]).split(), c["kind"], c["sure"], normalize(c["from"]).split()))
    return result


def events(first, final, ref, decl):
    """Match the production word_marks and changes rules on identical strict output."""
    def marks(items):
        return word_marks(first, None, final, [d[:3] for d in items])
    ordinary = marks(decl)
    reverse = marks(decl[::-1])
    clean = unique_pairs(first, final)
    gold = {} if ref is None else {j: i for i, j in pairs(ref, final) if j is not None}
    unique = {} if ref is None else unique_pairs(final, ref)
    for i, j in pairs(first, final):
        src = None if i is None else first[i]
        if j is None:
            yield {"kind": "deleted"}
            continue
        dest = final[j]
        if src == dest:
            continue
        matches = [d for d in decl if dest in d[0]]
        both = [d for d in matches if src in d[3]]
        reported = matches[0] if matches else None
        preferred = both[0] if both else reported
        cat = ordinary[j][1]
        preferred_cat = marks([preferred])[j][1] if preferred else cat
        exact = [d for d in matches if d[0] == [dest] and d[3] == [src]]
        addressed = (i is not None and len(exact) == 1 and reported == exact[0]
                     and first.count(src) == final.count(dest) == 1 and clean.get(i) == j and j in unique)
        correct = None if ref is None else gold[j] is not None and ref[gold[j]] == dest
        yield dict(position=j, kind="inserted" if src is None else "substitution", category=cat,
                   preferred_category=preferred_cat, reversed_category=reverse[j][1],
                   sure=reported[2] if reported else None, preferred_sure=preferred[2] if preferred else None,
                   reversed_sure=matches[-1][2] if matches else None,
                   collision=len(matches) > 1, addressed=addressed, correct=correct)


def probabilities(sample):
    if not sample:
        return dict(n=0)
    n = len(sample)
    result = dict(n=n, hits=sum(x[0] for x in sample))
    for k, name in [(1, "raw"), (2, "table")]:
        result[name] = dict(mean=round(sum(x[k] for x in sample)/n, 6),
                            brier=round(sum((x[k]-x[0])**2 for x in sample)/n, 6))
    return result


def summarize(changes, cal):
    counts, matched, high, anchored = Counter(), [], [], []
    for e in changes:
        counts[e["kind"]] += 1
        if e["kind"] == "deleted":
            continue
        scored = e["correct"] is not None
        counts.update(emitted=1, scored=int(scored), collision=int(e["collision"]),
                      undeclared=int(e["sure"] is None), scored_undeclared=int(scored and e["sure"] is None))
        for mode in ("preferred", "reversed"):
            for field in ("category", "sure"):
                counts[mode+"_"+field+"_diff"] += int(e[field] != e[mode+"_"+field])
        if scored and e["sure"] is not None:
            prob = round(category_p(cal, e["category"]), 4)
            x = (e["correct"], e["sure"]/100, prob)
            matched.append(x)
            if e["sure"] >= 90:
                high.append(x)
            if e["addressed"]:
                anchored.append(x)
    require(counts["scored"] == len(matched)+counts["scored_undeclared"], "lost changed token")
    qualify = (len(matched) >= 20 and sum((p-y)**2 for y, r, p in matched) < sum(
        (r-y)**2 for y, r, p in matched) and abs(sum(p-y for y, r, p in matched)) <= .1*len(matched)+1e-10)
    return dict(counts=counts, paired=probabilities(matched), raw_90=probabilities(high),
                anchored=probabilities(anchored), qualified=qualify)


def panel(arm, records, refs, folder, cal):
    documents = {}
    for p in sorted({p for p, _ in records}):
        rows = score.load_page(decode((folder/f"answers/p{p:03d}.json").read_bytes()), p, arm)["rows"]
        for line, answer in rows.items():
            key = p, score.address(line)
            require(key in records and key not in documents, "unexpected answer address")
            documents[key] = answer
    totals = [sum(score.word_edits(ref, records[k][field])["total"] for k, ref in refs.items())
              for field in ("first", "strict")]
    expected = {"pilot": (61, 420, 76, 66), "near": (97, 545, 201, 188), "far": (97, 545, 201, 184)}
    require((len(refs), sum(len(ref.split()) for ref in refs.values()), *totals) == expected[arm],
            "changed scoring panel")
    all_events = []
    for k, rec in records.items():
        first, final = rec["first"].split(), rec["strict"].split()
        if first == final:
            continue
        info = documents[k]
        strict = visibility.restore_spacing(rec["first"], normalize(info["strict"]))
        require(strict.split() == final, "wrong strict layer")
        truth = refs[k].split() if k in refs else None
        all_events.extend(events(first, final, truth, declarations(info["changes"])))
    return summarize(all_events, cal)


def evaluate(data, pilot, later):
    with redirect_stdout(sys.stderr):
        server = VerifyCache(PORT, ALIAS, reasoning_budget=2048)
        for p in score.PAGES:
            read_one(pilot/"b2048/passes/text", "text", p, server, "page")
        records, more = visibility.collect(data, pilot, later)
    with tarfile.open(score.ARCHIVE) as ar:
        refs, _, _, _ = score.archived_scores(ar)
    original = {k: v["ref"] for k, v in refs.items()}
    continuation = {(p, r["line"]): r["text"] for p in TARGETS for r in more[p]
                    if (r.get("text") or "").strip() and not r.get("approx")}
    cal = decode((score.ROOT/"config/corrector_calibration.json").read_bytes())["strict"]
    results = {}
    for arm, folder in (("pilot", pilot/"b2048"), ("near", later/"near"), ("far", later/"far")):
        results[arm] = panel(arm, records[arm], original if arm == "pilot" else continuation,
                             folder/"passes/text", cal)
    return dict(panels=results, qualified=all(results[a]["qualified"] for a in ("pilot", "near")))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("data", "pilot", "later"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2))
