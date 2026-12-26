"""Replay public edits on historical proposals. Audit the printed rows separately."""

import csv
import io
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"
sys.path[:0] = [str(SCRIPTS), str(SCRIPTS / "ms1927"), str(SCRIPTS.parent / "src")]
import collate as c
import gaps2930 as g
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

DIR = "annotations/gaps2930"
G1 = "the edition's words, formulas from the second pass"
G2 = "the edition's reading with the collator's changes"


def listing():
    paths = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", GAP, DIR], cwd=ROOT, text=True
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
def published():
    pages, _ = listing()
    result = {}
    for p in sorted(pages):
        d = json.loads(source(GAP, pages[p]))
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


def audit(new):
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
    for k, d in published().items():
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


def align_input(words, toks):
    live = [
        t
        for t in toks
        if not t["struck"]
        and (t["text"].startswith("$") or t["text"] == MARK or g.NORM(t["text"]))
    ]
    E = [
        ("m",) if t["tok"] == MARK else ("w", g.NORM(t["tok"]))
        for t in words
        if t["tok"] == MARK or g.NORM(t["tok"])
    ]
    Q = [
        ("m",)
        if t["text"].startswith("$") or t["text"] == MARK
        else ("w", g.NORM(t["text"]))
        for t in live
    ]
    return E, Q, live


def recover():
    old, new = proposals(OLD), proposals(NEW)
    _, edits = listing()
    raw = {}
    for k, d in sorted(published().items()):
        if d["how"] != G1:
            continue
        p, r = k
        if k not in new or k not in old:
            yield k, "absent", None
            continue
        if p not in raw:
            raw[p] = source(GAP, edits[p])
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
        words = surface(new[k])
        with patch.dict(machine._CACHE, {"tc": {}}):
            text, counts, _, _ = g.merge_row(words, toks)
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


def replay():
    out = Counter(across2=0, across4=0)
    flags = defaultdict(list)
    for k, state, item in recover():
        out[state] += 1
        if item is None:
            flags[state].append(k)
            continue
        words, toks = item
        row = published()[k]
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
        E, Q, live = align_input(words, toks)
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


def run():
    return {"published": audit(proposals(NEW)), "replay": replay()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False, sort_keys=True))
