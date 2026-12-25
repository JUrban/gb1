"""Reconcile words and transcription order with fixed physical-order outputs on the pilot."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re

import editdistance

from page_cost import readings, score
from score1927 import words
import alignfmt


def flatten(parts):
    return [w for part in parts for w in part]


def reorder53(lines, transcription):
    # Coordinates are within the word-only reference, after excluding approximate rows.
    # Split the two interrupted rows. Only the key changes order.
    spans = [(19, 0, 2), (20, 0, 7), (18, 0, 3), (20, 7, 10), (21, 2, 6), (21, 0, 2)]
    ids = [(i, n) for i, a, b in spans for n in range(a, b)]
    require = score.require
    require(sorted(ids) == [(i, n) for i in range(18, 22) for n in range(len(lines[i]))],
            "changed word positions on page 53")
    middle = [lines[i][n] for i, n in ids]
    # One intervening word in the Markdown is outside this clean selection.
    matches = [i for i in range(len(transcription)) if transcription[i:i+2] == middle[:2]
               and transcription[i+3:i+1+len(middle)] == middle[2:]]
    require(len(matches) == 1, "page 53 cannot be verified against its transcription")
    return (flatten(lines[i] for i in sorted(lines) if i < 18) + middle
            + flatten(lines[i] for i in sorted(lines) if i > 21))


def reference(p, lines):
    score.require(p in score.PAGES, "unexpected pilot page")
    specs = {i: x["spec"] for i, x in alignfmt.load(p).items()
             if not x["approx"] and isinstance(x["spec"], list)}
    score.require(set(specs) == set(lines), "different clean rows")
    order = flatten(specs[i] for i in sorted(specs))
    score.require(len(set(order)) == len(order), "overlapping reference positions")
    physical = flatten(lines[i] for i in sorted(lines))
    if p == 53:
        # Verify the documented interruptions at original token resolution.
        sequence = [specs[i] for i in sorted(specs) if i < 7]
        sequence += [specs[8], specs[7]]
        sequence += [specs[i] for i in sorted(specs) if 8 < i < 18]
        sequence += [specs[19], specs[20][:13], specs[18], specs[20][13:], specs[21][3:], specs[21][:3]]
        sequence += [specs[i] for i in sorted(specs) if i > 21]
        score.require(not lines[8] and flatten(sequence) == sorted(order), "changed page 53 order")
        text = (score.ROOT / "transcription/de/p053.md").read_text(encoding="utf-8")
        ordered = reorder53(lines, words(re.sub(r"\$[^$]*\$", " ", text)))
    else:
        score.require(order == sorted(order), "unexpected order change")
        ordered = physical
    score.require(Counter(ordered) == Counter(physical), "reference population changed")
    return physical, ordered


def report(run):
    refs, variants = readings(run)
    result = {}
    counts = {}
    for p in score.PAGES:
        lines = {i: words(refs[q, i]["ref"]) for q, i in sorted(refs) if q == p}
        physical, ordered = reference(p, lines)
        counts[p] = dict(rows=len(lines), tokens=sum(len(refs[p, i]["ref"].split()) for i in lines),
                         words=len(ordered), key_order_distance=editdistance.eval(physical, ordered))
        for name, candidates in variants.items():
            raw = [candidates[p, i] for i in lines]
            hyp = words(" ".join(raw))
            score.require(hyp == flatten(words(s) for s in raw), "word normalization crosses rows")
            r = result.setdefault(name, dict(physical=0, ordered=0, by_page={}))
            a, b = editdistance.eval(physical, hyp), editdistance.eval(ordered, hyp)
            r["by_page"][p] = dict(physical=a, ordered=b)
            r["physical"] += a
            r["ordered"] += b
    score.require([x["words"] for x in counts.values()] == [97, 70, 117, 77], "different word counts")
    return dict(pages=counts, versions=result)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--pilot", type=Path, required=True)
    print(json.dumps(report(ap.parse_args().pilot), indent=2))
