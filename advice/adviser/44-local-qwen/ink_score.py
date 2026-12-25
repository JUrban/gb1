"""Measure reachable words on the dev rows, independently of local model responses."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re
import tarfile

import score
from qwen_text import page_rows

ORIGINAL = re.compile(r"^  (?:raw|first|alt +\d+) *: *([^\n]*)$", re.M)
VIEWS = ("shift", "narrow", "wide")


def hits(ref, readings):
    found = set()
    for reading in readings:
        hyp = reading.split()
        for i, j in score.pairs(ref, hyp):
            if i is not None and j is not None and ref[i] == hyp[j]:
                found.add(i)
    return found


def possible(ref, readings):
    """Union of exact matches over all minimum-cost paths, as a diagnostic."""
    from editdistance import eval as distance
    found = set()
    for reading in readings:
        hyp = reading.split()
        optimum = distance(ref, hyp)
        for i, word in enumerate(ref):
            for j, candidate in enumerate(hyp):
                if word == candidate and (distance(ref[:i], hyp[:j]) +
                                          distance(ref[i+1:], hyp[j+1:]) == optimum):
                    found.add(i)
    return found


def counts(reference, candidates, row):
    ref = reference.split()
    old = hits(ref, candidates)
    replay = hits(ref, [row["replay"]])
    changed = hits(ref, [row[tag] for tag in VIEWS])
    new = changed - old
    any_old = possible(ref, candidates)
    any_new = possible(ref, [row[tag] for tag in VIEWS])
    row_bag = set(" ".join(candidates).split())
    return Counter(tokens=len(ref), found=len(old), missing=len(ref) - len(old),
                   replay_only_added=len(replay - old), extra=len(new),
                   extra_beyond_replay=len(new - replay),
                   old_any_tie=len(any_old), extra_any_tie=len(any_new - any_old),
                   extra_disjoint=len(new - any_old), rows_helped=int(bool(new)),
                   extra_absent_from_row=sum(ref[i] not in row_bag for i in new),
                   extra_letters=sum(bool(re.search("[a-zäöü]", ref[i])) for i in new),
                   **{view: len(hits(ref, [row[view]]) - old) for view in VIEWS})


def evaluate(run):
    with tarfile.open(score.ARCHIVE) as archive:
        historical, _, _ = score.snapshot(archive, "text")
    lines, _ = score.read_initial(run / "readings", historical)
    raw = json.loads((run / "ink/views.json").read_text())["rows"]
    views = {(row["page"], row["line"]): row for row in raw}
    if set(views) != set(lines) or len(raw) != len(views):
        raise ValueError("Incomplete optical views")
    results = {}
    total = Counter()
    for page in score.PAGES:
        source = run / f"page/passes/text/pages/p{page:03d}.txt"
        blocks = page_rows(source.read_text(), page)
        stats = Counter()
        for key, block in blocks.items():
            k = page, int(key)
            row = views[k]
            candidates = ORIGINAL.findall(block)
            if candidates[:2] != [lines[k]["greedy"], lines[k]["lm_text"]]:
                raise ValueError(f"Different input {k}")
            stats["strips"] += 1
            stats["replay_changed"] += row["replay"] != candidates[0]
            stats["variant_changed"] += any(row[t] != candidates[0] for t in VIEWS)
            if k in historical:
                stats["scored"] += 1
                stats["replay_changed_scored"] += row["replay"] != candidates[0]
                stats.update(counts(historical[k]["ref"], candidates, row))
        results[page] = dict(stats)
        total.update(stats)
    if total["scored"] != 61 or total["tokens"] != 420 or total["strips"] != 87:
        raise ValueError("Unexpected archive coverage")
    return {"by_page": results, "total": dict(total)}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="directory made with ink.py")
    print(json.dumps(evaluate(parser.parse_args().out), indent=2))
