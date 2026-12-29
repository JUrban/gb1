"""Rebuild strict pairs before the third pass. Only public 1929/30 inputs."""

import json
import re
from collections import Counter, defaultdict
from functools import lru_cache

from selection131 import ANS, GAP, OLD, Case, fc, gaps, rate, table


def readers():
    packets = json.loads((ANS / "pages_of_readers.json").read_text())
    pairs = {}
    for folder, pages in packets.items():
        if "/c" not in folder:
            continue
        peer = folder.replace("/c", "/f")
        for p in set(pages) - gaps.TEST:
            if p in pairs or p not in packets[peer]:
                raise ValueError("non-unique page or missing reader")
            pairs[p] = tuple(ANS / d / f"page{p:03}.edits.tsv" for d in (folder, peer))
    return pairs


@lru_cache(None)
def edits(path):
    # Same six-column format as collate.read_edits, without packet staging.
    result = defaultdict(list)
    for line in path.read_text().splitlines():
        cols = [s.strip() for s in line.split("\t")]
        if m := re.fullmatch(r"r(\d+)", cols[0]):
            _, op, where, text, cert, _ = cols
            r = int(m[1])
            score = int(float(re.sub(r"[^0-9.]", "", cert) or 0))
            result[r].append(
                {
                    "row": r,
                    "op": op.lower(),
                    "where": where,
                    "text": text,
                    "cert": score,
                }
            )
    return result


def forms(path, row, given, first=False):
    base = [
        {"row": row, "k": i, "text": t, "struck": False}
        for i, t in enumerate(given.split(), 1)
    ]
    es = [
        e.copy()
        for e in edits(path).get(row, [])
        if (
            e["cert"] >= 60
            if first
            else e["op"] in ("insert", "formula", "delete", "new")
        )
    ]
    if any(e["op"] in ("move", "new") for e in es):
        return None
    tokens, miss = fc.C.apply(base, es, rows=(row,), moves=("order", "source"))
    if miss:
        raise ValueError("unplaced edit")
    tokens, _ = gaps.repair_formula_lines(tokens, es)
    return tokens, gaps.row_formulas(tokens)


def equal_pairs(a, b):
    return {
        i
        for i, j in fc.pair_by_mark(a, b)
        if i is not None and j is not None and a[i][1] == b[j][1]
    }


def replay(paths):
    expected = defaultdict(list)
    for t in json.loads((ANS / "scholar/edition_score.json").read_text()):
        if t["page"] in paths:
            expected[t["page"], t["row"]].append(t["first"])
    skipped, seen, cases = [], set(), []
    total = 0
    for g in json.loads((ANS / "third/rows.json").read_text()):
        p, r = g["page"], g["row"]
        if g["kind"] != "doubtful" or p in gaps.TEST:
            continue
        if (p, r) in seen:
            raise ValueError("duplicate address")
        seen.add((p, r))
        (third,) = (ANS / "third").glob(f"t*/page{p:03}.edits.tsv")
        a, b, c = [
            forms(path, r, g["given"], first=i == 0)
            for i, path in enumerate((*paths[p], third))
        ]
        if None in (a, b, c):
            skipped.append((p, r))
            continue
        toks, first = a
        if [x[2] for x in first] != expected[p, r]:
            raise ValueError((p, r, "first sequence changed"))
        total += len(first)
        # Match independently to the first list. Never transfer confidence by spelling.
        agree = equal_pairs(first, b[1])
        hit = equal_pairs(first, c[1])
        for i in sorted(agree):
            k, _, text, _ = first[i]
            cases.append(Case(p, r, text, toks[k]["cert"], i in hit))
    return len(seen), skipped, total, cases


def strata(cases):
    low = [x for x in cases if x.cert < 80]
    high = [x for x in cases if x.cert >= 80]
    pages = {x.page for x in low} & {x.page for x in high}
    both = {x.address for x in low} & {x.address for x in high}
    for label, select in [
        ("All strict pairs", lambda x: True),
        ("At least four signs", lambda x: len(fc.symbols(x.text)) >= 4),
        (f"Shared pages ({len(pages)})", lambda x: x.page in pages),
        (f"Shared rows ({len(both)})", lambda x: x.address in both),
        ("Shared pages outside 49-51", lambda x: x.page in pages - {49, 50, 51}),
    ]:
        yield label, rate(list(filter(select, low))), rate(list(filter(select, high)))


def screen(paths):
    """Superset screen. Search every first edit outside the published gap rows."""
    counts, batches, addresses, low = Counter(), Counter(), set(), []
    for p, (f, g) in sorted(paths.items()):
        gap = {int(k) for k in json.loads((GAP / f"p{p:03}.json").read_text())["rows"]}
        x, y = edits(f), edits(g)
        for r in sorted((x.keys() | y.keys()) - gap):
            counts["rows_checked"] += 1
            for e in x.get(r, []):
                if e["cert"] < 60 or ("$" not in e["text"] and e["op"] != "formula"):
                    continue
                spans = re.findall(r"\$[^$]+\$", e["text"])
                if not spans or len(spans) * 2 != e["text"].count("$"):
                    raise ValueError((p, r, "unexpected formula delimiters"))
                if (p, r) not in addresses:
                    addresses.add((p, r))
                    batches[f.parent.parent.name] += 1
                counts["formula_edits"] += 1
                counts["spans"] += len(spans)
                if e["cert"] < 80:
                    # Allow a matching second span anywhere in the row.
                    second = [
                        t
                        for w in y.get(r, [])
                        for t in re.findall(r"\$[^$]+\$", w["text"])
                    ]
                    match = any(fc.same_formula(a, b) for a in spans for b in second)
                    low.append((p, r, e["op"], e["cert"], match))
    return counts, batches, addresses, low


if __name__ == "__main__":
    paths = readers()
    rows, skipped, total, cases = replay(paths)
    print("Rows offered, skipped, first formulas replayed", rows, skipped, total)
    if Counter(x for x in cases if x.cert < 80) != Counter(table(OLD)[1]):
        raise ValueError("strict low group differs from original table")
    print("First confidence <80 | >=80")
    for name, left, right in strata(cases):
        print(name, left, right)
    counts, batches, addresses, low = screen(paths)
    print("Outside published gap rows", counts)
    print("Rows with formula edits", len(addresses), batches)
    print("Low first edits (page,row,op,certainty,any match)", low)
