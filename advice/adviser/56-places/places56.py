"""Compare placements of formula regions around words fixed by all maximum word matchings."""

import csv
import io
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "55-neither"))
from cases55 import EXCLUDE, digest, folds_data
from htr.charset import normalize

OLD = "d556bd797823fc9147920ea33fc5727f17bb2269"
NEW = "37f45293b75658dec65afefefc3c334c91201533"
GAP = "415a54ff4d42079575f6d4a57fa67e959d9c5bba"
MARK = "¤"
RESERVED = {25, 45, 64, 85, 91, 113}


def source(rev, path):
    return subprocess.check_output(["git", "show", f"{rev}:{path}"], cwd=ROOT).decode()


def development():
    config = json.loads((ROOT / "config/folds.json").read_text())
    keep = {p for f in config["folds"] for p in f["pages"]}
    if (
        keep != set(range(1, 126)) - RESERVED - {49, 73, 78, 86, 110, 111}
        or set(config["test_pages_excluded"]) != RESERVED
    ):
        raise ValueError("folds changed")
    return set(range(1, 126)) - RESERVED


def earlier(page):
    return page <= 71 or 80 <= page <= 84


def proposals(rev):
    data = {}
    allow = development()
    content = source(rev, "transcription/machine_readings.tsv")
    for r in csv.DictReader(io.StringIO(content), delimiter="\t"):
        p = int(r["page"])
        if p not in allow:
            continue
        key = p, int(r["line"])
        if key in data:
            raise ValueError("duplicate")
        data[key] = r["proposal"]
    return data


def split(text, minimum=2):
    toks = []
    for t in normalize(text.replace(MARK, " ¤ ")).split():
        w = re.sub("[^a-zäöü0-9]", "", t)
        if t == MARK:
            toks.append(MARK)
        elif w.isalpha() and len(w) >= minimum:
            toks.append(w)
    if toks.count(MARK) != text.count(MARK):
        raise ValueError("lost mark")
    return tuple(toks)


def lengths(a, b):
    dp = [[0] * (len(b) + 1)]
    for x in a:
        row = [0]
        for j, y in enumerate(b):
            row.append(
                max(dp[-1][j] + int(x == y and x != MARK), row[-1], dp[-1][j + 1])
            )
        dp.append(row)
    return dp


def fixed(a, b):
    """All LCSs contain an edge if it is the sole feasible edge at its rank."""
    left = lengths(a, b)
    right = lengths(a[::-1], b[::-1])
    opts = defaultdict(list)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if (
                x == y
                and x != MARK
                and left[i][j] + 1 + right[len(a) - i - 1][len(b) - j - 1]
                == left[-1][-1]
            ):
                opts[left[i][j]].append((i, j))
    if len(opts) != left[-1][-1]:
        raise ValueError("missing rank")
    return tuple(opts[k][0] for k in sorted(opts) if len(opts[k]) == 1)


def profile(seq, indices):
    out = []
    start = 0
    for stop in list(indices) + [len(seq)]:
        if start > stop or stop < len(seq) and seq[stop] == MARK:
            raise ValueError("bad anchor")
        out.append(seq[start:stop].count(MARK))
        start = stop + 1
    return tuple(out)


def bins(prof):
    return tuple(i for i, n in enumerate(prof) for _ in range(n))


def compare(a, b):
    anchor = fixed(a, b)
    x = profile(a, [i for i, _ in anchor])
    y = profile(b, [j for _, j in anchor])
    return x, y, anchor


def tally(x, y):
    parts = list(zip(x, y, strict=True))
    n, m = sum(x), sum(y)
    cap = sum(min(u, v) for u, v in parts)
    crossings = sum(i != j for i, j in zip(bins(x), bins(y)))
    return Counter(
        {
            "rows": 1,
            "no_fixed_word": int(len(x) == 1),
            "old": n,
            "new": m,
            "ordinal_pairs": min(n, m),
            "ordinal_crossings": crossings,
            "rows_crossing": int(crossings > 0),
            "matched_in_intervals": cap,
            "rows_forced_loss": int(cap < min(n, m)),
            "loss": min(n, m) - cap,
            "old_in_changed_intervals": sum(u for u, v in parts if u != v),
            "new_in_changed_intervals": sum(v for u, v in parts if u != v),
        }
    )


def group(x, y):
    return (
        "empty"
        if not sum(x) + sum(y)
        else "equal_positive"
        if sum(x) == sum(y)
        else "unequal"
    )


def history(first, second, early, minimum):
    a = {k for k in first if earlier(k[0]) == early}
    b = {k for k in second if earlier(k[0]) == early}
    out = defaultdict(Counter)
    flagged = []
    for k in sorted(a & b):
        x, y, _ = compare(split(first[k], minimum), split(second[k], minimum))
        count = tally(x, y)
        out[group(x, y)].update(count)
        if count["loss"]:
            flagged.append([*k, x, y])
    return {
        "old_only": len(a - b),
        "new_only": len(b - a),
        "common": len(a & b),
        "groups": out,
        "loss_rows": flagged,
    }


def archived(minimum):
    panel = {}
    for f, rows in folds_data():
        for raw, look, _ in rows:
            k = tuple(raw["key"])
            if k[0] in EXCLUDE or k == (22, 20):
                continue
            if k in panel:
                raise ValueError("duplicate")
            panel[k] = tuple(
                split(t, minimum) for t in (raw["first"], look["strict"], raw["ref"])
            )
    if len(panel) != 518:
        raise ValueError("archive")
    out = defaultdict(Counter)
    for a, b, c in panel.values():
        x, y, pairs = compare(a, b)
        stats = out[group(x, y)]
        stats.update(tally(x, y))
        aa, bb = dict(fixed(a, c)), dict(fixed(b, c))
        common = [(i, j, aa[i]) for i, j in pairs if i in aa and aa[i] == bb.get(j)]
        u, v, w = [profile(t, [p[d] for p in common]) for d, t in enumerate([a, b, c])]
        if x != y and u == v:
            stats["difference_lost"] += 1
        if u == v:
            stats["both" if u == w else "same_wrong"] += 1
        elif u == w:
            stats["first_only"] += 1
        elif v == w:
            stats["chain_only"] += 1
        else:
            stats["neither"] += 1
        if not common:
            stats["no_reference_anchor"] += 1
    return out


def run():
    a, b = proposals(OLD), proposals(NEW)
    return {
        "input": digest([[k, v.get(k)] for v in (a, b) for k in sorted(v)]),
        "lengths": {
            str(m): {
                "earlier": history(a, b, True, m),
                "later": history(a, b, False, m),
                "archive": archived(m),
            }
            for m in [2, 4]
        },
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
