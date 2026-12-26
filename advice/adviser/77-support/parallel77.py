"""Replay the current H63 row search on the two public paired spans of g01.

Addresses and ranks only. This is a known-pair diagnostic, outside the H63 trial.
"""

import contextlib
import io
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "config/scholar_search")]
import search

from exposure77 import HELD, inspect, readings, sl, span
from support77 import DATA

PROBES = {(90, 18): "keine freien Variablen", (92, 17): "ohne freie Variablen"}


def tasks():
    """Both directions, every row. Use the other step on that page as a foil."""
    labeled = {}
    for line in (DATA / "ms2930/argue/g01/steps.tsv").read_text().splitlines():
        tag, locus, *_ = line.split("\t")
        if tag in ("S1", "S2"):
            labeled[tag] = span(locus)
    if set(labeled) != {"S1", "S2"} or labeled["S1"] & labeled["S2"]:
        raise ValueError("changed step pairs")
    queries = {}
    for tag, addresses in labeled.items():
        if {p for p, _ in addresses} != {90, 92}:
            raise ValueError("changed paired pages")
        for key in sorted(addresses):
            positive = {k for k in addresses if k[0] != key[0]}
            negative = {
                k for k in labeled["S1" if tag == "S2" else "S2"] if k[0] != key[0]
            }
            queries[key] = (tag, positive, negative)
    return queries


def edition():
    rows = {}
    for p in sorted(set(range(1, 126)) - HELD):
        for i, mode, text, _ in sl.edition_rows(p)[0]:
            if mode in ("T", "M") and text.strip():
                if (p, i) in rows:
                    raise ValueError("duplicate address")
                rows[p, i] = (mode, text)
    return rows


def write(path, rows, mask=None, blank=None):
    with path.open("w", encoding="utf8") as f:
        for key, (mode, raw) in rows.items():
            if key == blank:
                raw = "…"
            if key == mask:
                raw, n = re.subn(PROBES[key], "…", raw, flags=re.I)
                if n != 1:
                    raise ValueError("missing scope phrase")
            p, i = key
            print(
                "public", p, f"r{i:02}", mode, " ".join(raw.split()), sep="\t", file=f
            )


def near(path, key):
    with contextlib.redirect_stdout(io.StringIO()):
        lines = search.main(
            ["row", *map(str, key)], corpus=str(path), folder=str(path.parent)
        )
    if not lines or not any(s.startswith("## NEAR") for s in lines):
        raise ValueError("row unavailable")
    out = []
    for line in lines:
        if line.startswith("## ELSEWHERE"):
            break
        if m := re.match(r"p\. (\d+) r(\d+) ", line):
            out.append((int(m[1]), int(m[2])))
    if len(out) > 8 or any(p == key[0] or p in HELD for p, _ in out):
        raise ValueError("unexpected search results")
    return out


def rank(hits, goal):
    return next((n for n, r in enumerate(hits, 1) if r in goal), None)


def windows(hits):
    return {(p, i + delta) for p, i in hits for delta in (-1, 0, 1)}


def skipped(path, rows, questions):
    """At most two windows per condition. Hide one whole query row at a time."""
    methods = ["center_one", "previous_one", "center_two", "flanks"]
    cases = {}
    for (p, i), (_, same, other) in questions.items():
        write(path, rows, blank=(p, i))
        here = near(path, (p, i))[:2]
        previous = near(path, (p, i - 1))[:1] if (p, i - 1) in rows else []
        following = near(path, (p, i + 1))[:1] if (p, i + 1) in rows else []
        rec = {}
        for label, hits in zip(
            methods, (here[:1], previous, here, previous + following), strict=True
        ):
            retrieved = windows(hits)
            rec[label] = dict(
                parallel=bool(same & retrieved),
                adjacent=bool(other & retrieved),
                rows=len(retrieved & rows.keys()),
            )
        cases[f"{p}.{i:02}"] = rec
    totals = {}
    for method in methods:
        stats = [case[method] for case in cases.values()]
        totals[method] = dict(
            parallel=sum(t["parallel"] for t in stats),
            adjacent=sum(t["adjacent"] for t in stats),
            parallel_only=sum(t["parallel"] and not t["adjacent"] for t in stats),
            adjacent_only=sum(t["adjacent"] and not t["parallel"] for t in stats),
            rows=sum(t["rows"] for t in stats),
        )
    for first, second in (("center_one", "previous_one"), ("center_two", "flanks")):
        totals[second]["gains_over_center"] = sum(
            c[second]["parallel"] and not c[first]["parallel"] for c in cases.values()
        )
        totals[second]["losses_from_center"] = sum(
            not c[second]["parallel"] and c[first]["parallel"] for c in cases.values()
        )
    return totals


def run():
    corpus = edition()
    variants = readings()
    addresses = {
        tuple(map(int, x.split("."))) for x in inspect()["g01"]["paired_addresses"]
    }
    questions = tasks()
    result = {}
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "corpus.tsv"
        for label in ("edition", "ref", "first", "strict"):
            rows = corpus.copy()
            if label != "edition":
                for k in addresses:
                    rows[k] = ("T", variants[k][label])
            write(path, rows)
            by_row = {}
            for key, (tag, same, other) in questions.items():
                hits = near(path, key)
                by_row["%d.%02d" % key] = dict(
                    step=tag, parallel=rank(hits, same), adjacent=rank(hits, other)
                )
            summary = {
                field: {
                    str(n): sum((v[field] or 9) <= n for v in by_row.values())
                    for n in (1, 3, 8)
                }
                for field in ("parallel", "adjacent")
            }
            scope = {}
            for key in PROBES:
                partner = PROBES.keys() - {key}
                for masked in (False, True):
                    write(path, rows, key if masked else None)
                    hits = near(path, key)
                    nearby = {
                        (p, i + delta) for p, i in partner for delta in (-1, 0, 1)
                    }
                    before = near(path, (key[0], key[1] - 1))[:1]
                    scope["%d.%02d" % key + ("_masked" if masked else "")] = dict(
                        previous_top="%d.%02d" % before[0] if before else None,
                        previous_window_hit=bool(windows(before) & partner),
                        exact=rank(hits, partner),
                        within_one=rank(hits, nearby),
                        top="%d.%02d" % hits[0] if hits else None,
                    )
            result[label] = dict(summary=summary, scope=scope, by_row=by_row)
        result["blank_row_edition"] = skipped(path, corpus, questions)
    return result


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
