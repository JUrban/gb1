"""Replay public edits on historical proposals. Audit the printed rows separately."""

import argparse
import csv
import io
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from importlib.abc import SourceLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"
sys.path[:0] = [str(SCRIPTS), str(SCRIPTS / "ms1927"), str(SCRIPTS.parent / "src")]
import collate as c
from edition import machine

from places56 import (
    GAP,
    MARK,
    NEW,
    OLD,
    ROOT,
    bins,
    compare,
    development,
    earlier,
    proposals,
    source,
    split,
)

FIX = "9050433dde9742785f6832a970e6ecddfae295a1"


REPEATS = "693decbe07021b7226483886cf6a09372e78d6fe"


class Snapshot(SourceLoader):
    """Read only the reviewed publisher snapshots, with the checkout's support modules."""

    def __init__(self, rev):
        if rev not in (GAP, FIX, REPEATS):
            raise ValueError("unreviewed revision")
        self.rev = rev

    def get_filename(self, fullname):
        return str(SCRIPTS / "gaps2930.py")

    def get_data(self, path):
        if path != self.get_filename(None):
            raise ValueError("unexpected source")
        return source(self.rev, "scripts/gaps2930.py").encode()


@lru_cache(None)
def publisher(rev):
    loader = Snapshot(rev)
    spec = spec_from_loader("published_" + rev[:8], loader)
    mod = module_from_spec(spec)
    paths = sys.path[:]
    try:
        loader.exec_module(mod)
    finally:
        sys.path[:] = paths
    return mod


g = publisher(GAP)
DIR = "annotations/gaps2930"
G1 = "the edition's words, formulas from the second pass"
G2 = "the edition's reading with the collator's changes"


@lru_cache(None)
def listing(rev=GAP):
    paths = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", rev, DIR], cwd=ROOT, text=True
    ).splitlines()
    pages = {}
    edits = {}
    allow = development()
    for f in paths:
        for pattern, index in [
            (r"/p(\d+)\.json", pages),
            (r"/answers/\w+/c\d+/page(\d+)\.edits.tsv", edits),
        ]:
            m = re.fullmatch(DIR + pattern, f)
            if m and (p := int(m[1])) in allow:
                if p in index:
                    raise ValueError("multiple sources")
                index[p] = f
    if not pages or set(pages) != set(edits):
        raise ValueError("source coverage")
    return pages, edits


@lru_cache(None)
def published(rev=GAP):
    pages, _ = listing(rev)
    result = {}
    for p in sorted(pages):
        d = json.loads(source(rev, pages[p]))
        if p != d["page"] or earlier(p) != (d["starting_text"] == "readings"):
            raise ValueError("page identity")
        for row, t in d["rows"].items():
            result[p, int(row)] = t
    return result


def surface(s):
    # Preserve original token indices. This is a projection of the old machine input.
    words = []
    for tok in s.split():
        cls = "H"
        if (tok[0], tok[-2:]) in {("[", "?]"), ("⟨", "?⟩")}:
            cls = "L" if tok[0] == "[" else "U"
            tok = tok[1:-2]
        words.append({"tok": tok.lower().replace("ß", "ss"), "cls": cls})
    return words


def bare(t):
    return t.count(MARK) == 1 and t != MARK and not any(x.isalnum() for x in t)


def visible(text):
    return re.sub(r"~~.*?~~", "", c.INLINE_MATH.sub("", text))


def skeleton(text):
    # Retain both unfilled places and the locations of the typed formulas.
    prose, restore = c.protect_math(text)
    text = restore(re.sub(r"~~.*?~~", "", prose))
    groups = c.INLINE_MATH.split(text)
    return tuple(tuple(split(t, 1)) for t in groups)


def audit(new, rev=GAP):
    groups = defaultdict(Counter)
    exceptions = []
    eligibility = []
    allow = development()
    en = {
        (int(t["page"]), int(t["line"])): t["english"]
        for t in csv.DictReader(
            io.StringIO(source(NEW, "transcription/machine_readings.tsv")),
            delimiter="\t",
        )
        if int(t["page"]) in allow
    }
    for k, d in published(rev).items():
        label = "G1" if d["how"] == G1 else "G2" if d["how"] == G2 else "other"
        s = groups[label]
        s["rows"] += 1
        s["reported"] += d["marks_left"]
        s["typed"] += d["formulas"]
        if "$" in c.INLINE_MATH.sub("", d["text"]):
            s["unbalanced"] += 1
        raw = d["text"].count(MARK)
        found = visible(d["text"]).count(MARK)
        s["literal"] += raw
        s["live"] += found
        if found != d["marks_left"]:
            s["discrepancies"] += 1
            words = [v["tok"] for v in surface(new.get(k, ""))]
            glued = [t for t in words if MARK in t and t != MARK]
            s["punctuation"] += sum(bare(t) for t in glued)
            s["with_letters"] += sum(not bare(t) for t in glued)
            exceptions.append([*k, label, d["marks_left"], found, glued])
        if k in new and d["how"] == G2 and d["at_marks"] is not None:
            s["eligible"] += 1
            eng = en.get(k, "")
            fits = bool(eng and d["at_marks"] and eng.count(MARK) == len(d["at_marks"]))
            s["english_fits"] += int(fits)
            a, b, _ = compare(
                split(new[k]),
                split(c.INLINE_MATH.sub(" ¤ ", re.sub(r"~~.*?~~", "", d["text"]))),
            )
            if a != b:
                s["eligible_different"] += 1
                eligibility.append([*k, fits])
    return {"by_source": groups, "exceptions": exceptions, "english_check": eligibility}


def parse_edits(text, row):
    for line in text.splitlines():
        data = [x.strip() for x in line.split("\t")] + [""] * 6
        if data[0] != f"r{row:02}":
            continue
        cert = int(float(re.sub("[^0-9.]", "", data[4]) or 0))
        if cert >= 60:
            yield {
                "row": row,
                "op": data[1].lower(),
                "where": data[2],
                "text": data[3],
                "cert": cert,
            }


def align_input(words, toks, rev=GAP):
    def mark(t):
        return (
            t == MARK if rev == GAP else MARK in t and not g.NORM(t.replace(MARK, ""))
        )

    live = [
        t
        for t in toks
        if not t["struck"]
        and (t["text"].startswith("$") or t["text"] == MARK or g.NORM(t["text"]))
    ]
    E = [
        ("m",) if mark(t["tok"]) else ("w", g.NORM(t["tok"]))
        for t in words
        if mark(t["tok"]) or g.NORM(t["tok"])
    ]
    Q = [
        ("m",)
        if t["text"].startswith("$") or t["text"] == MARK
        else ("w", g.NORM(t["text"]))
        for t in live
    ]
    return E, Q, live


def recover(rev=GAP):
    old, new = proposals(OLD), proposals(NEW)
    _, edits = listing(rev)
    raw = {}
    for k, d in sorted(published(rev).items()):
        if d["how"] != G1:
            continue
        p, r = k
        if k not in new or k not in old:
            yield k, "absent", None
            continue
        if p not in raw:
            raw[p] = source(rev, edits[p])
        e = list(parse_edits(raw[p], r))
        if any(t["op"] in {"move", "new"} for t in e):
            yield k, "external", None
            continue
        base = [
            {"text": w["tok"], "k": j + 1, "row": r, "struck": False}
            for j, w in enumerate(surface(old[k]))
        ]
        toks, unplaced = c.apply(base, e, rows={r})
        if unplaced:
            yield k, "unplaced", None
            continue
        if rev == FIX:
            toks, _ = publisher(rev).repair_formula_lines(toks, e)
        words = surface(new[k])
        with patch.dict(machine._CACHE, {"tc": {}}):
            text, counts, _, _ = publisher(rev).merge_row(words, toks)
        if counts["formulas"] != d["formulas"]:
            yield k, "formula_count", None
        elif skeleton(text) != skeleton(d["text"]):
            yield k, "skeleton", None
        else:
            yield k, "matched", (words, toks)


def costs(A, B):
    # Costs are doubled for exact integer ties.
    n, m = len(A), len(B)
    val = [[10**9] * (m + 1) for _ in range(n + 1)]
    val[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if i:
                val[i][j] = min(
                    val[i][j], val[i - 1][j] + (3 if A[i - 1][0] == "m" else 2)
                )
            if j:
                val[i][j] = min(
                    val[i][j], val[i][j - 1] + (3 if B[j - 1][0] == "m" else 2)
                )
            if i and j and A[i - 1][0] == B[j - 1][0]:
                val[i][j] = min(
                    val[i][j], val[i - 1][j - 1] + 2 * (A[i - 1] != B[j - 1])
                )
    return val


def alternatives(E, Q):
    """Every possible destination for each formula, by word gap and exact mark."""
    n, m = len(E), len(Q)
    left = costs(E, Q)
    right = costs(E[::-1], Q[::-1])
    value = left[-1][-1]
    result = {}
    for j, t in enumerate(Q):
        if t != ("m",):
            continue
        where = set()
        for i in range(n + 1):
            gap = sum(e[0] == "w" and any(s.isalpha() for s in e[1]) for e in E[:i])
            if left[i][j] + 3 + right[n - i][m - j - 1] == value:
                where.add((gap, None))
            if (
                i < n
                and E[i] == t
                and left[i][j] + right[n - i - 1][m - j - 1] == value
            ):
                where.add((gap, i))
        result[j] = where
    consumed = 0
    for i, j in g.align_rows(E, Q):
        if j in result:
            gap = sum(
                e[0] == "w" and any(s.isalpha() for s in e[1]) for e in E[:consumed]
            )
            if (gap, i) not in result[j]:
                raise ValueError("production is not an optimum")
        consumed += i is not None
    return result


def shifts(toks, printed, n):
    def project(t):
        return split(c.INLINE_MATH.sub(" ¤ ", t.replace(MARK, " ")), n)

    a = project(" ".join(t["text"] for t in toks if not t["struck"]))
    b = project(printed)
    x, y, _ = compare(a, b)
    return [
        j + 1 for j, (u, v) in enumerate(zip(bins(x), bins(y), strict=True)) if u != v
    ]


def replay(rev=GAP):
    out = Counter(across2=0, across4=0)
    flags = defaultdict(list)
    for k, state, item in recover(rev):
        out[state] += 1
        if item is None:
            flags[state].append(k)
            continue
        words, toks = item
        row = published(rev)[k]
        if "$" in c.INLINE_MATH.sub("", row["text"]):
            flags["dollar"].append(k)
            continue
        complete = sum(
            len(c.INLINE_MATH.findall(t["text"])) for t in toks if not t["struck"]
        )
        if complete != row["formulas"]:
            flags["inline_count"].append([*k, complete, row["formulas"]])
            continue
        out["scored"] += 1
        E, Q, live = align_input(words, toks, rev)
        opts = alternatives(E, Q)
        typed = [j for j in opts if live[j]["text"].startswith("$")]
        if len(typed) != row["formulas"]:
            raise ValueError("count")
        out["typed"] += len(typed)
        out["with_typed"] += bool(typed)
        out["no_fixed_word"] += (
            bool(typed)
            and not compare(
                split(visible(" ".join(t["text"] for t in toks if not t["struck"]))),
                split(visible(row["text"])),
            )[2]
        )
        out["same_formula_strings"] += int(
            c.INLINE_MATH.findall(row["text"]) == [live[j]["text"] for j in typed]
        )
        for name, indices in [
            ("across2", shifts(toks, row["text"], 2)),
            ("across4", shifts(toks, row["text"], 4)),
            ("choice", [h for h, j in enumerate(typed, 1) if len(opts[j]) > 1]),
            (
                "word_gap",
                [h for h, j in enumerate(typed, 1) if len({p for p, _ in opts[j]}) > 1],
            ),
        ]:
            if indices:
                out[name] += len(indices)
                flags[name].append([*k, indices])
    return {"counts": out, "rows": flags}


def repaired_edits():
    """Probe each single-address public edit separately with unique occurrence labels."""
    before, after = publisher(FIX), publisher(REPEATS)
    sites, tested = [], Counter()
    _, edits = listing(FIX)
    by_page = {p: source(FIX, path) for p, path in edits.items()}
    for (p, r), row in sorted(published(FIX).items()):
        for e in parse_edits(by_page[p], r):
            if "$" not in e["text"] or e["op"] not in ("formula", "insert"):
                continue
            # Isolate one edit. A placeholder suffices for formula or insertion.
            k = int(re.search(r"\d+", e["where"])[0]) or 1
            base = [{"row": r, "text": MARK, "struck": False, "k": k}]
            raw, skipped = c.apply(base, [e], rows={r})
            if skipped:
                raise ValueError("edit did not apply")
            tested[e["op"]] += 1
            for j, t in enumerate(raw):
                t["second"] = j + 1
            old, n = before.repair_formula_lines(raw, [e])
            new, m = after.repair_formula_lines(raw, [e])
            if n != m:
                raise ValueError("repair scope changed")
            if not n:
                continue
            formulas = [t for t in old if c.INLINE_MATH.fullmatch(t["text"])]
            xs = [t["text"] for t in formulas]
            a = [x for x, t in zip(xs, formulas, strict=True) if not t["struck"]]
            b = c.INLINE_MATH.findall(re.sub(r"~~.*?~~", "", row["text"]))
            if not all(x in b for x in a):
                raise ValueError("repaired formula absent from published row")
            sites.append(
                {
                    "page": p,
                    "row": r,
                    "op": e["op"],
                    "formulas": len(xs),
                    "repeated": len(xs) != len(set(xs)),
                    "same_tokens": old == new,
                    "retained": [t.get("second") for t in formulas],
                }
            )
    return {"tested": tested, "repairs": sites}


def run(rev=GAP):
    report = {"published": audit(proposals(NEW), rev), "replay": replay(rev)}
    if rev == FIX:
        report["isolated_edits"] = repaired_edits()
        # Only the published-row arm of third-run, before the given-line check.
        report["visible_marks"] = [
            {
                "address": [p, r],
                "visible": visible(d["text"]).count(MARK),
                "reported": d["marks_left"],
                "doubtful_formulas": d["doubtful_formulas"],
            }
            for (p, r), d in sorted(published(FIX).items())
            if MARK in visible(d["text"])
        ]
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repaired",
        action="store_true",
        help="audit the corrected release at 9050433d",
    )
    rev = FIX if parser.parse_args().repaired else GAP
    print(json.dumps(run(rev), indent=2, ensure_ascii=False, sort_keys=True))
