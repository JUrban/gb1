"""Reproduce the citation test and run both retrieval channels at every stop."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import books75
import parallel75 as p
import prepare75 as host

METHODS = ("near", "local", "ask", "mix*")
CUTS = (1, 3, 10)


def target(q, c):
    pages = {int(x) for x in p.REF.findall(q.question)} | set(q.exclude)
    for x in p.REF.findall(c[4]):
        n = int(x)
        if n in p.PAGES and n not in pages:
            return n


def nearest(n):
    return sorted((k for k in p.PAGES if k != n), key=lambda k: (abs(k - n), k))


def rank(pages, t):
    return str(pages.index(t) + 1) if t in pages[:10] else "-"


def loc(d):
    return (
        f"{d.page}:{d.location.split()[0]}"
        if d.source == "Bernays"
        else f"{d.source} {d.page}"
    )


def run(folder, out=None):
    pages = host.rows()
    ms = p.Index(p.manuscript(pages))
    bk = p.Index(host.books(folder), False)
    print(
        f"{len(pages)} pages, {sum(map(len, pages.values()))} rows, {len(ms.docs)} manuscript and {len(bk.docs)} book windows"
    )
    if out:
        out.mkdir(parents=True, exist_ok=False)
    counts = Counter()
    tests = {}
    laws = list(
        p.pm_laws(
            dict(
                books75.sections(
                    "Principia", books75.read(folder, "Principia"), inspect=True
                )
            )
        )
    )
    print(*p.law_lines(laws), sep="\n")
    print("agenda\tmanuscript\tbooks")
    for q in host.agenda():
        a, b = p.retrieve(ms, bk, q)
        print(
            q.key, *(" | ".join(map(loc, hits[:3])) or "-" for hits in (a, b)), sep="\t"
        )
        if out:
            (out / (q.key + ".md")).write_text(
                p.packet(q, pages, ms, a, b, laws) + "\n"
            )
    for q, c in host.logs(pages):
        (n,) = q.exclude
        a, b = p.retrieve(ms, bk, q)
        counts["stops"] += 1
        for why, _query, hits in p.leads(q, pages, ms):
            if why.startswith("Possible"):
                print("follow", q.key, why, " | ".join(map(loc, hits)), sep="\t")
        counts["law_cards"] += p.distribution(q, pages)
        counts["with_ms"] += bool(a)
        counts["with_books"] += bool(b)
        if out:
            (out / (q.key + ".md")).write_text(
                p.packet(q, pages, ms, a, b, laws) + "\n"
            )
        t = target(q, c)
        if not t:
            continue
        r = int(re.search(r"r(\d+)", c[1])[1])
        key = n, r, t
        if key in tests:
            continue
        tests[key] = [
            rank(nearest(n), t),
            rank([d.page for d in ms.search("", q.context, q.exclude)], t),
            rank([d.page for d in a], t),
            rank(p.blend(q, ms, a), t),
        ]
    print(dict(counts))
    print(
        "item",
        "supplied",
        "also implicit",
        "with MS",
        "with books",
        "with translated terms",
        sep="\t",
    )
    for item in host.agenda():
        path = host.DATA / "argue" / item.key / "steps.tsv"
        rows = path.read_text().splitlines()
        supplied = sum(line.split("\t")[3] == "supplied" for line in rows)
        queries = list(p.step_queries(rows, item.exclude))
        tally = Counter()
        for q in queries:
            a, b = p.retrieve(ms, bk, q)
            tally["a"] += bool(a)
            tally["b"] += bool(b)
            tally["terms"] += any(x == "German terms" for x, _ in p.probes(q, pages))
            if out:
                (out / (item.key + "-" + q.key + ".md")).write_text(
                    p.packet(q, pages, ms, a, b, laws) + "\n"
                )
        print(
            item.key,
            supplied,
            len(queries) - supplied,
            tally["a"],
            tally["b"],
            tally["terms"],
            sep="\t",
        )
    print("page", "row", "cited", *METHODS, sep="\t")
    for key, v in tests.items():
        print(*key, *v, sep="\t")
    print("sample", "n", "method", *CUTS, sep="\t")
    for label, subset in [
        ("all", tests),
        ("gap>4", {k: v for k, v in tests.items() if abs(k[0] - k[2]) > 4}),
    ]:
        for i, name in enumerate(METHODS):
            print(
                label,
                len(subset),
                name,
                *(
                    sum(v[i] != "-" and int(v[i]) <= limit for v in subset.values())
                    for limit in CUTS
                ),
                sep="\t",
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--books", required=True, type=Path)
    cli.add_argument(
        "--out", type=Path, help="Optional fresh private directory for all packets"
    )
    args = cli.parse_args()
    run(args.books, args.out)
