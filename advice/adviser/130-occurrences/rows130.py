"""Approximate row-local replays from public development packets, without answer keys."""

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "129-qwen-rows"))
import inventory129 as inventory

# isort: split
import formula_check as fc

GAP = ROOT / "annotations/gaps2930"
TEST = {25, 45, 64, 85, 91, 113}


def edits(path, allowed, minimum):
    out = defaultdict(list)
    for line in path.read_text().splitlines():
        cols = line.strip("\n").split("\t")
        if not re.fullmatch(r"r[0-9]+", cols[0]) or int(cols[0][1:]) not in allowed:
            continue
        tag, op, where, text, cert, _ = (c.strip() for c in cols)
        score = int(float(re.sub(r"[^0-9.]", "", cert) or 0))
        row = int(tag[1:])
        if score >= minimum:
            out[row].append(
                {"row": row, "op": op, "where": where, "text": text, "cert": score}
            )
    return out


def prompts(path):
    pairs = [
        line.split("\t")[:2]
        for line in path.with_name("rows.tsv").read_text().splitlines()
    ]
    return {int(tag[1:]): text for tag, text in pairs if re.fullmatch(r"r\d+", tag)}


def numbered(row, line):
    tokens = []
    for word in line.split():
        m = re.fullmatch(r"(\d+):(.+)", word)
        if not m or int(m[1]) != len(tokens) + 1:
            return None
        t = m[2]
        tokens.append(
            {
                "text": t.strip("~"),
                "struck": t.startswith("~~"),
                "k": int(m[1]),
                "row": row,
            }
        )
    return tokens


def originals():
    a, b = (inventory.entries(d) for d in (inventory.pool.FIRST, inventory.pool.SECOND))
    for name in sorted(a.keys() & b.keys()):
        page, f = a[name]
        p, g = b[name]
        if page != p or not inventory.b.eligible(page, name):
            raise ValueError("ineligible leaf")
        x, y = prompts(f), prompts(g)
        agreed = {k: x[k] for k in x.keys() & y.keys() if x[k] == y[k]}
        yield "1927", page, agreed, f, g


def gaps():
    dirs = json.loads((GAP / "answers/pages_of_readers.json").read_text())
    seen = set()
    for folder, pages in sorted(dirs.items()):
        if "/c" not in folder:
            continue
        peer = folder.replace("/c", "/f")
        for p in pages:
            if p in TEST:
                continue
            if p in seen or p not in dirs[peer]:
                raise ValueError("check gap page")
            seen.add(p)
            allowed = json.loads((GAP / f"p{p:03}.json").read_text())["rows"]
            f, g = (
                GAP / "answers" / d / f"page{p:03}.edits.tsv" for d in (folder, peer)
            )
            yield "1929", p, {int(r): None for r in allowed}, f, g


def replay(pages, counts):
    """1929/30 has no full numbered prompt. Use unread barriers through
    the maximum addressed index. No guessed words or cross-row moves."""
    for book, page, rows, f, g in pages:
        counts["leaves"] += 1
        one, two = edits(f, rows, 60), edits(g, rows, 0)
        for row, line in sorted(rows.items()):
            counts["rows"] += 1
            x, y = one[row], two[row]
            if any(e["op"] in ("move", "new") for e in x + y):
                counts["layout_skipped"] += 1
                continue
            if line is None:
                hi = max(
                    [0]
                    + [int(z) for e in x + y for z in re.findall(r"\d+", e["where"])]
                )
                line = " ".join(f"{k}:¤" for k in range(1, hi + 1))
            base = numbered(row, line)
            if base is None:
                counts["numbering_skipped"] += 1
                continue
            a, b = (
                fc.C.apply(base, side, rows=(row,), moves=("order", "source"))
                for side in (x, y)
            )
            if a[1] or b[1]:
                counts["edit_skipped"] += 1
                continue
            if not all(
                fc.formulas_by_row(tokens, str(page)) for tokens in (a[0], b[0])
            ):
                counts["not_both"] += 1
                continue
            counts["paired_rows"] += 1
            yield book, page, row, a[0], b[0]
