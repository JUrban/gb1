"""Can one recover the earlier construction from the uncorrected rows alone?"""

import contextlib
import io
import json
import math
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE.parent / "113-styles"),
    str(HERE.parents[2] / "config/scholar_search"),
]
import examples113 as src
import search as worker

WITNESS = {50: (18, 6, 9), 18: (50, 17, 19)}
OFFSETS = {"before": range(-5, 0), "around": (-2, -1, 1, 2), "after": range(1, 6)}
TERMS = {
    "admitted": "zugelass|zulass|zuläss",
    "formation": "bild|gewonnen|entsteh|definier",
    "real": r"\breell",
    "relation": "relation",
    "reducibility": "redu[cz]ierbarkeit",
    "bound": "ober\\w* grenze",
    "normal": "normalmeng",
}


def read():
    rows = {}
    proposals = []
    pages = set()
    for name, file in src.packets("collation", 92).items():
        if src.excluded(name):
            continue
        page = int(file.parent.name.removeprefix("page"))
        if page in pages:
            raise ValueError("duplicate page")
        pages.add(page)
        for line in file.with_name("rows.tsv").read_text().splitlines()[1:]:
            row, text, *_ = line.split("\t")
            key = page, int(row.removeprefix("r"))
            if key in rows or text.count("~~") % 2:
                raise ValueError("layout changed")
            rows[key] = text
        for line in file.read_text().splitlines():
            row, op, _, text, _, _ = line.split("\t")
            if op in ("insert", "new", "replace", "formula") and text:
                proposals.append((page, int(row[1:]), text))
    if len(pages) != 76:
        raise ValueError("inventory changed")
    return rows, proposals


def evidence(entries):
    other = [(p, r, re.sub(r"(?<!\S)\d+:", "", t)) for p, r, t in entries if p != 50]
    hits = {
        k: [(p, r) for p, r, t in other if re.search(pattern, t, re.IGNORECASE)]
        for k, pattern in TERMS.items()
    }
    return {
        "entries": len(other),
        "matches": {k: len(v) for k, v in hits.items()},
        "admitted_and_relation": sorted(set(hits["admitted"]) & set(hits["relation"])),
        "reducibility": hits["reducibility"],
    }


def visible(text, struck):
    # The original physical reading. No insertions, destinations, doubts or edits.
    t = text.replace("~~", "") if struck else re.sub("~~.*?~~", " ", text)
    return "" if t == "(nothing read)" else t


def make_corpus(rows, folder, struck, mask=None):
    path = folder / "rows.tsv"
    path.write_text(
        "".join(
            f"input\t{p}\tr{r:02d}\tM\t{'' if (p, r) == mask else visible(t, struck)}\n"
            for (p, r), t in sorted(rows.items())
        )
    )
    return str(path)


def command(path, folder, p, r):
    with contextlib.redirect_stdout(io.StringIO()):
        out = worker.main(["row", str(p), str(r)], corpus=path, folder=str(folder))
    far = "\n".join(out).split("## ELSEWHERE:")[1]
    addresses = [
        (int(a), int(b))
        for a, b in re.findall(r"^p\. (\d+) r(\d+) ", far, re.MULTILINE)
    ]
    return {
        "far": [f"{a}.{b:02d}" for a, b in addresses],
        "covers": sum(covers(p, a, b) for a, b in addresses),
    }


def covers(source, page, center):
    target, lo, hi = WITNESS[source]
    return page == target and center - 2 <= lo and center + 2 >= hi


def window(words, p, r, offsets):
    return set().union(*(words.get((p, r + i), ()) for i in offsets))


def rank(query, source, dest, idf):
    # Keys arrive in page then row order, including for equal scores.
    best = {}
    for (page, center), tokens in sorted(dest.items()):
        if abs(source - page) <= worker.NEAR:
            continue
        score = math.fsum(idf[t] for t in sorted(query & tokens))
        if score > 0 and (page not in best or score > best[page][0]):
            best[page] = (score, center)
    target = WITNESS[source][0]
    order = sorted(best, key=lambda p: (-best[p][0], p))
    report = {
        "top3": [f"{k}.{best[k][1]:02d}" for k in order[:3]],
        "rank": None,
        "covers": False,
    }
    if target in best:
        value, r = best[target]
        report.update(
            rank=order.index(target) + 1,
            center=r,
            ties=[
                1 + sum(sc > value for sc, _ in best.values()),
                sum(sc >= value for sc, _ in best.values()),
            ],
            covers=covers(source, target, r),
        )
    return report


def trial(rows, folder, struck, source, row):
    path = make_corpus(rows, folder, struck, (source, row))
    c = worker.Corpus(path)
    words = {(r["page"], int(r["row"][1:])): set(r["words"]) for r in c.rows}
    if words[source, row]:
        raise ValueError("mask failed")
    results = {
        "worker": {
            str(j): command(path, folder, source, j)
            for j in ([20, 17] if source == 50 else [9])
        }
    }
    for width, targets in [
        (1, words),
        (5, {(p, r): window(words, p, r, range(-2, 3)) for p, r in words}),
    ]:
        for name, span in OFFSETS.items():
            query = window(words, source, row, span)
            rec = rank(query, source, targets, c.idf)
            if source == 50 and name == "before":
                drop = [
                    rank(query - {w}, source, targets, c.idf) for w in sorted(query)
                ]
                rec["drop_one"] = {
                    "n": len(drop),
                    "top3_covers": sum(x["covers"] and x["rank"] <= 3 for x in drop),
                    "ranks": dict(Counter(str(x["rank"]) for x in drop)),
                }
            results[f"{name}_{width}"] = rec
    return results


def report():
    rows, proposals = read()
    data = {
        "rows": len(rows),
        "away_from_50": {
            "input": evidence((p, r, t) for (p, r), t in rows.items()),
            "edits": evidence(proposals),
        },
    }
    with tempfile.TemporaryDirectory() as d:
        for struck in [False, True]:
            for source, row in [(50, 20), (18, 9)]:
                data[f"{source}_keep_strikes_{struck}"] = trial(
                    rows, Path(d), struck, source, row
                )
    return data


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
