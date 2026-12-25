"""Reconstruct the 119 transaction from published materials only. No global key."""

import csv
import itertools
import json
import sys
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/ms1927"), str(ROOT / "scripts"), str(ROOT / "src")]
import alignfmt
import collate as C
import formula_check as F
import formulas
import layout_pass as L
import texparse

PACKET = ROOT / "annotations/collation_2930"
NAME = "P3060525_R"
PAGE = 119
SOURCE = PACKET / "c4/page119"
POSITIONS = list(range(23))
MACROS = {"frA": r"\mathfrak{A}", "seq": r"\to"}


def packet():
    """Read only the public page, reproducing the marked layout including the page number."""
    layout = json.loads((PACKET / "layout/p008.json").read_text())
    if layout["page_number"] != "119" or layout["order"] is not None:
        raise ValueError("unexpected layout")
    lines, expected = [], {}
    with (SOURCE / "rows.tsv").open() as f:
        reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(reader)
        for label, line, *_ in reader:
            r = int(label[1:])
            parts = [a.split(":", 1) for a in line.split()]
            if [int(a) for a, b in parts] != list(range(1, len(parts) + 1)):
                raise ValueError("not consecutive")
            expected[r] = " ".join(b for a, b in parts)
            lines.append({"line": r, "lm_text": expected[r].replace("~~", "")})
    if list(expected) != POSITIONS:
        raise ValueError("wrong page coverage")
    page = {
        "name": NAME,
        "lines": lines,
        "rows": [e for e in layout["rows"] if L.used(e)],
        "marks": layout["marks"],
        "number": "119",
        "order": None,
    }
    text, notes, src = L.present_run([page], "mark", True, sources=True)
    if notes or text[NAME] != expected:
        raise ValueError("marked layout differs from packet")
    for row in lines:
        r = row["line"]
        row.update(corrected={"text": text[NAME][r]}, layout_sources=src[NAME][r])
    ctx = C.Ctx()
    ctx.names = [NAME]
    ctx.mapping = {NAME: PAGE}
    with TemporaryDirectory() as tmp, patch.object(C, "a", ctx):
        ctx.run = str(Path(tmp) / "reh2930")
        dest = Path(ctx.run) / "readings_corrected_layout_marked"
        dest.mkdir(parents=True)
        (dest / f"{NAME}.json").write_text(json.dumps({"lines": lines}))
        # Close files that the project functions leave to garbage collection.
        with ExitStack() as files:

            def tracked_open(*args, **kwargs):
                return files.enter_context(open(*args, **kwargs))

            with patch.object(C, "open", tracked_open, create=True):
                tokens = C.base(NAME)
                ops = C.read_edits(str(PACKET / "c4"))[NAME]
    return tokens, ops


def apply(tokens, ops, threshold=60):
    with patch.object(C, "page_rows", return_value=set(POSITIONS)):
        output, skipped, elsewhere = C.apply_pages(
            {NAME: ops}, threshold, {NAME: tokens}
        )
    if elsewhere:
        raise ValueError("expected one page")
    return output[NAME], len(skipped[NAME])


def selections():
    """Reconstruct only p119, including the one bracketed word at token 38."""
    page = (ROOT / "transcription/de/p119.md").read_text()
    tokens = texparse.tokenize_block(page.replace("[wollen?]", "wollen"))
    if len(tokens) != 105 or tokens[38]["t"] != "wollen":
        raise ValueError("tokenisation changed")
    ids = {}
    clean = set()
    for line in (ROOT / "annotations/align/p119.txt").read_text().splitlines():
        body = line.partition("#")[0].strip()
        if not body:
            continue
        row, region = body.split(None, 1)
        spec = alignfmt.parse_spec(region)
        if not isinstance(spec, list):
            continue
        number = int(row.rstrip("!"))
        ids[number] = spec
        if not row.endswith("!"):
            clean.add(number)
    if sorted(itertools.chain.from_iterable(ids.values())) != list(range(105)):
        raise ValueError("incomplete alignment")
    return {
        name: (rows, [tokens[i] for i in sorted(j for r in rows for j in ids[r])])
        for name, rows in (("all", set(ids)), ("strict", clean))
    }


def score(tokens, selection):
    allowed, ref = selection
    hyp = [t for t in tokens if t["row"] in allowed and t["pg"] == NAME]
    ctx = C.Ctx()
    ctx.names = [NAME]
    ctx.mapping = {NAME: PAGE}
    ctx.nums = [PAGE]
    ctx.fkey = {
        str(PAGE): [
            ("m", formulas.expand(t["t"], MACROS)) if t["k"] == "m" else ("w", t["t"])
            for t in ref
        ]
    }
    with patch.object(C, "a", ctx):
        stats, _ = C.formulas(PAGE, {NAME: hyp}, {NAME})
        words = [t[1] for t in C.mixed_key(PAGE) if t[0] == "w"]
    return {
        "rows": len(allowed),
        "words": len(words),
        "word_edits": formulas.dist(words, C.wordlist(hyp)),
        "read": len(live(hyp)),
        **{
            k: stats[k]
            for k in ("n", "exact", "off", "unread", "extra", "wrong", "symbols")
        },
    }


def live(tokens):
    return [t for t in tokens if not t["struck"] and F.FORMULA.fullmatch(t["text"])]


def labels(ops):
    """Decode the collator's explicit instructions. Fail on any other transaction."""
    group = [o for o in ops if o["op"] in ("move", "new")]
    sources = [o["row"] for o in group]
    if sources != [3, 5, 6, 7, 8, 9, 10] or any(
        o["cert"] < 60 or o["where" if o["op"] == "new" else "text"] != "after r00:1"
        for o in group
    ):
        raise ValueError("requires complete declared column group")
    new = {o["text"]: o["row"] for o in group if o["op"] == "new"}
    right = {o["row"] for o in ops if o["op"] == "insert" and o["cert"] >= 60}
    if sorted(new.values()) != [3, 6] or right != {7, 8, 10}:
        raise ValueError("unexpected insertion")
    return sources, new, right


def identity(t, new):
    if t["k"] is None and t["text"] in new:
        return "L", new[t["text"]]
    if t.get("by") == "move":
        return "L", t["row"]
    return "R", t["row"]


def arrange(base, ops, *, source=False, order=False, stay=False):
    """Only 119. Three counterfactuals on the same tokens after application.

    source = physical row for the two added left formulas, independent of position.
    order = sort the seven declared blocks. Any travelling addition rides its block.
    stay = keep the three later right additions in their declared physical rows.
    """
    sources, new, right = labels(ops)
    out = [dict(t) for t in base]
    head = out.pop(0)
    if (head["row"], head["k"]) != (0, 1):
        raise ValueError("anchor absent")
    blocks = []
    rest = []
    for t in out:
        side, r = identity(t, new)
        if side == "L":
            if source and t["k"] is None:
                t["row"] = r
            if not blocks or r != blocks[-1][0]:
                blocks.append((r, []))
            blocks[-1][1].append(t)
        elif (
            not stay
            and t["k"] is None
            and r in right
            and blocks
            and blocks[-1][0] == r
            and not rest
        ):
            blocks[-1][1].append(t)
        else:
            rest.append(t)
    if sorted(b[0] for b in blocks) != sources:
        raise ValueError("partial group or ambiguous order")
    if order:
        blocks.sort(key=lambda block: sources.index(block[0]))
    if stay:
        rest.sort(key=lambda t: t["row"])  # stable, no other layout moves here
    result = [head] + [t for _, block in blocks for t in block] + rest
    if not (order or stay or source) and result != base:
        raise ValueError("baseline mismatch")
    if Counter((t["text"], t["struck"], t["k"]) for t in base) != Counter(
        (t["text"], t["struck"], t["k"]) for t in result
    ):
        raise ValueError("content changed")
    return result


def other_ops(ops):
    """Synthetic formula-only echo. No moves, identical symbols in the physical rows."""
    out = []
    for op in ops:
        if op["op"] == "new":
            out.append(dict(op, op="insert", where="after 0"))
        elif op["op"] in ("formula", "insert") and F.FORMULA.fullmatch(op["text"]):
            out.append(op)
    return out


def compare(first, second):
    tmp = [dict(t) for t in first]
    counts, extra = F.compare(tmp, second, NAME)
    return {
        k: sum(v for key, v in counts.items() if isinstance(key, tuple) and key[1] == k)
        for k in ("same", "different", "no formula there")
    } | {"extra": len(extra), "extra_rows": [e["row"] for e in extra]}


def physical(first, ref):
    """Pair in declared physical order. Return discrepancies by formula number only."""
    cand = [F.symbols(t["text"]) for t in live(first)]
    expected = [
        tuple(formulas.fnorm(formulas.expand(t["t"], MACROS)))
        for t in ref
        if t["k"] == "m"
    ]
    if len(cand) != len(expected):
        raise ValueError("different number of formulas")
    return [
        [i, t["row"], formulas.dist(a, b)]
        for i, (a, b, t) in enumerate(zip(expected, cand, live(first), strict=True), 1)
        if a != b
    ]


def run():
    tokens, ops = packet()
    selected = selections()
    applied, skip = apply(tokens, ops)
    echo, skip2 = apply(tokens, other_ops(ops), 0)
    if skip2 or Counter(t["text"] for t in live(applied)) != Counter(
        t["text"] for t in live(echo)
    ):
        raise ValueError("echo failed to preserve formula inventory")
    sources, new, right = labels(ops)
    output = {
        "applicable": sum(o["cert"] >= 60 for o in ops),
        "skipped": skip,
        "live": len(live(applied)),
        "expected_left": sources,
        "observed_left": [
            identity(t, new)[1] for t in live(applied) if identity(t, new)[0] == "L"
        ],
        "right_before_prose": [
            t["row"]
            for t in applied[: next(i for i, t in enumerate(applied) if t["row"] == 1)]
            if t["row"] in right and t["k"] is None
        ],
        "variants": {},
    }
    for source, order, stay in itertools.product([False, True], repeat=3):
        test = arrange(applied, ops, source=source, order=order, stay=stay)
        variant = (
            "+".join(
                k
                for k, v in [("source", source), ("order", order), ("stay", stay)]
                if v
            )
            or "base"
        )
        output["variants"][variant] = {
            **{k: score(test, v) for k, v in selected.items()},
            "echo": compare(test, echo),
        }
        if source and order and stay:
            output["residuals"] = physical(test, selected["all"][1])
    return output


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
