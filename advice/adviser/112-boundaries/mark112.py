"""Exploratory replay on unambiguous one-mark rows, selected before joining H92."""

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

from join112 import ROOT, fnorm, joined, panel
from split112 import packets

sys.path.insert(0, str(ROOT / "scripts/ms1927"))
import formula_check as fc  # noqa: E402


def load(file):
    words = {}
    edits = defaultdict(list)
    for line in file.with_name("rows.tsv").read_text().splitlines():
        tag, numbered, *_ = line.split("\t")
        if re.fullmatch(r"r\d+", tag):
            row = int(tag[1:])
            if row in words:
                raise ValueError("duplicate row")
            words[row] = numbered
    for line in file.read_text().splitlines():
        tag, op, where, text, cert, _ = (v.strip() for v in line.split("\t"))
        row = int(tag[1:])
        edits[row].append(dict(row=row, op=op, where=where, text=text, cert=cert))
    return words, edits


def mark(text):
    m = re.search(r"(?:^|\s)(\d+):¤(?:\s|$)", text)
    if (
        text.count("¤") == 1
        and m
        and len(re.findall(r"(?:^|\s)" + m[1] + ":", text)) == 1
    ):
        return int(m[1])
    return None


def render(k, row, edits):
    """Replay edits on just the shared mark. Reject any other operation or prose."""
    if any(e["row"] != row for e in edits):
        return None
    if not edits or edits[0]["op"] != "formula" or edits[0]["where"] != str(k):
        return None
    if any(e["op"] != "insert" or e["where"] != f"after {k}" for e in edits[1:]):
        return None
    if any(
        not re.fullmatch(r"(?:\s*\$[^$]+\$\s*)+", e["text"]) or int(e["cert"]) < 60
        for e in edits
    ):
        return None
    out, skipped = fc.C.apply(
        [dict(row=row, k=k, text="¤", struck=False)],
        [dict(e, cert=int(e["cert"])) for e in edits],
        moves=("order", "source"),
    )
    if skipped or any(t["struck"] or not fc.FORMULA.fullmatch(t["text"]) for t in out):
        raise ValueError("isolated mark replay failed")
    return out if all(fnorm(t["text"]) for t in out) else None


def signs(tokens):
    return tuple(x for t in tokens for x in fnorm(t["text"]))


def splits(counts):
    """Yield the two readers' isolated token lists before the comparator runs."""
    a, b = packets("collation", 92), packets("formulas_second", 54)
    counts["leaves"] = len(b)
    for pg in sorted(b):
        first, edits1 = load(a[pg])
        second, edits2 = load(b[pg])
        for row in first.keys() & second.keys():
            counts["rows"] += 1
            if first[row] != second[row]:
                continue
            counts["same_prompt_row"] += 1
            k = mark(first[row])
            if k is None:
                continue
            counts["one_standalone_mark"] += 1
            x = render(k, row, edits1[row])
            y = render(k, row, edits2[row])
            if not x or not y:
                continue
            counts["both_replayable"] += 1
            if min(len(x), len(y)) != 1 or max(len(x), len(y)) == 1:
                continue
            counts["one_against_many"] += 1
            counts["reverse_equal"] += signs(x[::-1]) == signs(y[::-1])
            yield pg, row, x, y, len(edits1[row]) > 1 or len(edits2[row]) > 1


def compare112(x, y, page):
    """Reproduce the pre-H95 comparator without changing the default elsewhere."""
    with patch.dict(os.environ, GB_SAME_DIVIDED="0"):
        return fc.compare(x, y, page)


def replay():
    """Find unique mark splits. Count the comparison's flag before joining labels."""
    counts = Counter()
    found = {}
    for pg, row, x, y, inserted in splits(counts):
        if signs(x) != signs(y):
            continue
        counts["same_stream"] += 1
        counts["at_least_one_insert"] += inserted
        _, extra = compare112(x, y, pg)
        counts["extra_second"] += bool(extra)
        counts["different_at_mark"] += x[0]["second"]["same"] is False
        counts["first_long_at_mark"] += len(signs(x[:1])) >= 4
        counts["unpaired_first"] += any(t["second"]["text"] is None for t in x[1:])
        if x[0]["second"]["text"] != y[0]["text"]:
            raise ValueError("original mark was not paired")
        found[pg, row] = (signs(x[:1]), signs(y[:1]))
    counts["leaves_with_match"] = len({pg for pg, _ in found})
    return counts, found


def audit(rows):
    counts, found = replay()
    hits = []
    for r in rows:
        if (r["pg"], r["row"]) not in found:
            continue
        key = r["pg"], r["row"]
        if sum((t["pg"], t["row"]) == key for t in rows) != 1:
            raise ValueError("ambiguous H92 row")
        if tuple(tuple(fnorm(r[k])) for k in ("first", "second")) != found[key]:
            raise ValueError("different candidates")
        hits.append(r)
    ink = [r for r in hits if "outcome" in r]
    return dict(
        replay=counts,
        h94_cleared=sum(r["cleared"] for r in ink),
        in_h92=len(hits),
        kinds=Counter(r["kind"] for r in hits),
        longer_first=sum(r["delta"] > 0 for r in hits),
        long=sum(r["sub"] == "long" for r in hits),
        h94=panel(ink),
        h94_contains_first=panel([r for r in ink if r["contains_first"]]),
    )


if __name__ == "__main__":
    print(
        json.dumps(
            audit(joined(Path(sys.argv[1]).read_bytes())), sort_keys=True, indent=2
        )
    )
