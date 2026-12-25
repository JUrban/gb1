"""Measure the effect of removing row boundaries on already-frozen development scores."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import tarfile

import editdistance

import score
from qwen_text import restore_spacing


def costs(rows):
    """One physical page, in order. Retain gaps in row numbers for the block control."""
    ids = [i for i, _, _ in rows]
    score.require(ids and ids == sorted(set(ids)), "bad line order")
    segments = []
    previous = None
    separate = 0
    for i, reference, candidate in rows:
        a, b = reference.split(), candidate.split()
        distance = editdistance.eval(a, b)
        score.require(distance == score.word_edits(reference, candidate)["total"], "row scoring mismatch")
        separate += distance
        if previous is None or i != previous+1:
            segments.append(([], []))
        segments[-1][0].extend(a)
        segments[-1][1].extend(b)
        previous = i
    block = sum(editdistance.eval(a, b) for a, b in segments)
    ref = [x for a, _ in segments for x in a]
    hyp = [x for _, b in segments for x in b]
    whole = editdistance.eval(ref, hyp)
    score.require(whole == score.word_edits(" ".join(ref), " ".join(hyp))["total"]
                  and whole <= block <= separate, "inconsistent page costs")
    return dict(rows=len(ids), blocks=len(segments), tokens=len(ref),
                per_row=separate, per_block=block, per_page=whole)


def readings(run):
    with tarfile.open(score.ARCHIVE) as ar:
        refs, images, expected, _ = score.archived_scores(ar)
        score.check_archive(ar, refs, images, expected)
    first, _ = score.read_initial(run / "readings", refs)
    variants = {"a1-dev": {k: row["first"] for k, row in refs.items()}}
    for label, src in (("text", refs), ("look", images)):
        for mode in ("strict", "best"):
            variants[f"archive_{label}_{mode}"] = {k: row[mode] for k, row in src.items()}
    for arm in ("page", "b512", "b2048"):
        folder = run / arm / "passes/text/answers"
        answers, _ = score.parse_answers(score.read_pages(folder, "text"), "text", first)
        raw = {k: answers.get(k, {}).get("strict", row["first"]) for k, row in refs.items()}
        variants["q4-"+arm] = raw
        variants["q4-"+arm+"_spacing"] = {k: restore_spacing(refs[k]["first"], v) for k, v in raw.items()}
    return refs, variants


def report(run):
    refs, variants = readings(run)
    output = {}
    for label, candidates in variants.items():
        by_page = {}
        total = Counter()
        for p in score.PAGES:
            rows = [(i, refs[q, i]["ref"], candidates[q, i]) for q, i in sorted(refs) if q == p]
            by_page[p] = costs(rows)
            total.update(by_page[p])
        score.require(total["rows"] == 61 and total["tokens"] == 420, "wrong sample")
        output[label] = dict(total=total, by_page=by_page)
    return output


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--pilot", type=Path, required=True)
    print(json.dumps(report(ap.parse_args().pilot), indent=2))
