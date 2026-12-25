"""Count address conflicts in a second reading. Leave applied pages and editions alone."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from marks import F


def original_marks(lists):
    marks = Counter()
    for holder, tokens in lists.items():
        for t in tokens:
            k = t.get("k")
            if type(k) is int and t["text"].count("¤") == 1:
                marks[t.get("pg") or holder, t["row"], k] += 1
    return {key for key, n in marks.items() if n == 1}


def deletions(edits, skipped):
    """Only unambiguous single-mark deletes which were placed."""
    commands = defaultdict(list)
    for page, es in edits.items():
        for e in es:
            if e in skipped.get(page, []) or e["op"] not in ("delete", "formula"):
                continue
            if re.fullmatch(r"[1-9][0-9]*", e["where"]):
                commands[page, e["row"], int(e["where"])].append(e["op"])
    return {k for k, ops in commands.items() if ops == ["delete"]}


def counts(a, b, holder, read, marks, deleted, legacy=False):
    first, second = F.formulas_by_row(a, holder), F.formulas_by_row(b, holder)
    totals = Counter()
    for pg, row in sorted(set(first) | set(second)):
        if pg not in read:
            continue
        left, right = first[pg, row], second[pg, row]
        def addresses(values, tokens):
            raw = [(pg, row, tokens[idx].get("k")) for idx, *_ in values]
            n = Counter(raw)
            return [k if type(k[2]) is int and n[k] == 1 and k in marks else None for k in raw]
        la, rb = addresses(left, a), addresses(right, b)
        match = F.pair if legacy else F.pair_by_mark
        for i, j in match(left, right):
            if i is None:
                totals["extra"] += 1
                continue
            prefixes = ["all_"] + (["long_"] if len(left[i][1]) >= 4 else [])
            for prefix in prefixes:
                totals[prefix+"first"] += 1
                if j is None:
                    totals[prefix+"missing"] += 1
                    continue
                same = left[i][1] == right[j][1]
                category = prefix + ("same_" if same else "different_")
                if la[i] is None or rb[j] is None:
                    totals[category+"unclear_address"] += 1
                elif la[i] == rb[j]:
                    totals[category+"same_address"] += 1
                else:
                    totals[category+"conflict"] += 1
                if la[i] is not None and la[i] in deleted:
                    totals[category+"at_deleted_mark"] += 1
    return totals


def audit(run, applied, dirs, mapping, legacy=False):
    C = F.C
    C.setup(run, mapping)
    raw = C.all_edits(dirs)
    if not raw:
        raise ValueError("No second reading found")
    edits = {n: [e for e in es if e["op"] in ("formula", "insert", "delete", "new")]
             for n, es in raw.items()}
    marks = original_marks(C.run_lists())
    second, skipped, _ = C.apply_pages(edits, 0)
    deleted = deletions(edits, skipped)
    total = Counter(packets_read=len(edits), skipped=sum(map(len, skipped.values())),
                    no_result=len(set(edits)-set(second)))
    for name in sorted(second):
        path = applied / (name+".json")
        if not path.is_file():
            total["missing_applied"] += 1
            continue
        first = json.loads(path.read_bytes())["tokens"]
        total.update(counts(first, second[name], name, set(edits), marks, deleted, legacy))
    return dict(sorted(total.items()))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("run")
    p.add_argument("applied", type=Path)
    p.add_argument("dirs")
    p.add_argument("--map", required=True)
    p.add_argument("--legacy", action="store_true", help="use the original within-row pairing")
    opt = p.parse_args()
    print(json.dumps(audit(opt.run, opt.applied, [x for x in opt.dirs.split(",") if x], opt.map, opt.legacy), indent=2))
