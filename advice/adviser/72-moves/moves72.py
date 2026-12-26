"""Which collation choices change a reading? Public 1927 release packets and rehearsal 119."""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from contextlib import ExitStack
from itertools import combinations
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "51-columns"))
import columns51 as lab
import destinations51 as screen

C = lab.C
OPTIONS = [s for i in range(4) for s in combinations(C.MOVES, i)]


def terms(path):
    """The numbered strip words before the layout pass, with the packet's strike flags."""
    out = []
    frames = set()
    with path.with_name("rows.tsv").open() as f:
        reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(reader)
        for label, line, *_ in reader:
            r = int(label[1:])
            assert r not in frames
            frames.add(r)
            if line == "(nothing read)":
                continue
            for i, field in enumerate(line.split(), 1):
                n, w = field.split(":", 1)
                assert int(n) == i
                out.append(
                    {
                        "row": r,
                        "k": i,
                        "text": w.strip("~") if w.startswith("~~") else w,
                        "struck": w.startswith("~~"),
                        "pg": "P",
                    }
                )
    return out, frames


def edits(path):
    """Use the worker parser with the glob restricted to this packet file."""
    ctx = C.Ctx()
    folder = path.parents[1]
    names = json.loads(folder.with_name(folder.name + "_index.json").read_text())
    (name,) = [x["name"] for x in names if x["pid"] == path.parent.name]
    ctx.names = [name]
    with ExitStack() as files:

        def tracked(*args, **kw):
            return files.enter_context(open(*args, **kw))

        with (
            patch.object(C, "a", ctx),
            patch.object(C.glob, "glob", return_value=[str(path)]),
            patch.object(C, "open", tracked, create=True),
        ):
            result = C.read_edits(str(folder))[name]
    return [e for e in result if e["cert"] >= 60]


def old(path):
    cnt = screen.counts(path.read_text().splitlines())
    return any(
        cnt[k] for k in ("repeated_move_new", "insert_on_moved_word", "new_other_row")
    )


def span(e):
    n = list(map(int, re.findall(r"\d+", e["where"])))
    return (n[0], max(n[:2]))


def dest(e):
    if e["op"] == "insert":
        return e["row"], span(e)[0]
    target = e["where"] if e["op"] == "new" else e["text"]
    return tuple(map(int, re.search(r"r(\d+)\s*[:,]\s*(\d+)", target).groups()))


def opportunities(ops, words):
    """Classify other operations on the source and destination of each move."""
    links = defaultdict(list)
    lookup = {(t["row"], t["k"]): t for t in words}
    for i, m in enumerate(ops):
        if m["op"] != "move":
            continue
        first, last = span(m)
        for j, x in enumerate(ops):
            if i == j:
                continue
            kind = x["op"]
            row = x["row"]
            if (
                kind in ("move", "insert", "new")
                and dest(x) == dest(m)
                and (kind != "move" or i < j)
            ):
                links["destination_" + kind].append((i, j))
            if kind in ("keep", "new") or row != m["row"]:
                continue
            lo, hi = span(x)
            if kind == "insert":
                if first <= lo <= last or (lo == 0 and first == 1):
                    links["inside" if first <= lo < last else "edge"].append((i, j))
            elif lo <= last and hi >= first:
                links["source_" + kind].append((i, j))
                if lo == last and kind in ("formula", "replace"):
                    if kind == "formula":
                        f = x["text"]
                        if not f.startswith("$"):
                            f = f"${f}$"
                        parts = C.formula_parts(lookup[row, lo], f, x["cert"])
                    else:
                        parts = C.new_toks(x["text"], row, x["cert"])
                    if len(parts) > 1:
                        links["multi_before" if j < i else "multi_after"].append((i, j))
    return links


def inverted(words, ops, page):
    """Move spans out of physical order in the input to apply. Inspect before edits.

    For a joint layout, pass the same page argument as to apply. Missing addresses
    by themselves do not count. Returns edit indices and the order of numbered words.
    """
    found = {}
    for i, op in enumerate(ops):
        if op["op"] != "move":
            continue
        first, last = span(op)
        seen = [
            t["k"]
            for t in words
            if t["row"] == op["row"]
            and (page is None or t.get("pg", page) == page)
            and t["k"] is not None
            and first <= t["k"] <= last
        ]
        if seen != sorted(seen):
            found[i] = seen
    return found


def visible(tokens):
    return [(t["text"], t["struck"]) for t in tokens]


def signature(tokens):
    return [(t["text"], t["struck"], t["row"], t["k"], t.get("cert")) for t in tokens]


def compare(base, other):
    if Counter(visible(base)) != Counter(visible(other)):
        return "content"
    if visible(base) != visible(other):
        return "order"
    if signature(base) != signature(other):
        return "address"
    return "same"


def replay(path):
    words, frames = terms(path)
    ops = edits(path)
    links = opportunities(ops, words)
    outputs = {}
    skips = {}
    for switches in OPTIONS:
        label = "+".join(switches) or "default"
        got, left = C.apply(words, ops, rows=frames, page="P", moves=switches)
        outputs[label] = got
        skips[label] = [x["src"] for x in left]
    return ops, links, outputs, skips


def released():
    totals = Counter()
    patterns = Counter()
    changes = defaultdict(Counter)
    cases = {}
    for path in sorted(screen.published()):
        tag = str(path.parent.relative_to(screen.DATA / "collators"))
        ops, links, outputs, skips = replay(path)
        flags = {
            k: compare(outputs["default"], v)
            for k, v in outputs.items()
            if k != "default"
        }
        switched = flags["order+stay+source"] != "same"
        detected = old(path)
        extended = detected or bool(set(links) & {"destination_insert", "multi_before"})
        changed = any(x != "same" for x in flags.values())
        totals.update(
            pages=1,
            moves=sum(e["op"] == "move" for e in ops),
            old=int(detected),
            extended=int(extended),
            extended_missed=int(changed and not extended),
            extended_unchanged_flag=int(not changed and extended),
            combined=int(switched),
            any=int(changed),
            missed=int(changed and not detected),
            unchanged_flag=int(not changed and detected),
            skipped=len(skips["default"]),
            skip_changed=int(any(s != skips["default"] for s in skips.values())),
        )
        patterns.update({k: len(v) for k, v in links.items()})
        for k, v in flags.items():
            changes[k][v] += 1
        if (
            detected
            or changed
            or set(links) & {"multi_before", "multi_after", "destination_insert"}
        ):
            cases[tag] = {
                "old": detected,
                "changes": {k: v for k, v in flags.items() if v != "same"},
                "links": {
                    k: [[int(ops[t]["src"].split(":")[-1]) for t in pair] for pair in v]
                    for k, v in links.items()
                },
            }
    return {"totals": totals, "patterns": patterns, "changes": changes, "cases": cases}


if __name__ == "__main__":
    print(json.dumps(released(), indent=2, sort_keys=True))
