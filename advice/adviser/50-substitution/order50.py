"""Reconstruct the clean H10 page streams, then vary one marginal note."""

import csv
import json
from collections import Counter
from unittest.mock import patch

from replay50 import ARCHIVE, MACROS, PAGES, clean, formulas, score1927

from ms1927 import collate  # isort: skip


def project(page):
    """Only the clean rows in these four packets. Their only internal layout links are on 53."""
    rows, tokens = clean(page)
    path = ARCHIVE / f"c{PAGES[page][0]}/page{page:03}"
    name = {30: "001", 53: "004", 89: "006", 118: "007"}[page]
    layout = json.loads((ARCHIVE / f"layout/p{name}.json").read_text())
    if int(layout["page_number"]) != page:
        raise ValueError("wrong layout")
    by = {}
    with (path / "rows.tsv").open() as f:
        reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(reader)
        for label, source, *_ in reader:
            row = int(label[1:])
            if row not in rows:
                continue
            by[row] = []
            for k, pair in enumerate(source.split(), 1):
                n, word = pair.split(":", 1)
                if int(n) != k or not word or "~" in word:
                    raise ValueError("unhandled token")
                by[row].append({"row": row, "k": k, "text": word, "struck": False})
    if set(by) != set(rows):
        raise ValueError("missing row")
    order = (
        [r for r in layout["order"] if r in rows] if layout["order"] else sorted(rows)
    )
    if sorted(order) != sorted(rows):
        raise ValueError("incomplete order")
    # Only 53.18 and part of .21 move inside a clean row.
    # 53.02 goes immediately before .03, .19 stays before .20 when .17 is omitted.
    if page == 53:
        if order != [
            1,
            2,
            3,
            6,
            7,
            9,
            8,
            10,
            11,
            12,
            13,
            14,
            15,
            16,
            18,
            19,
            20,
            21,
            24,
        ]:
            raise ValueError("unexpected order on 53")
        by[20] = by[20][:10] + by.pop(18) + by[20][10:] + by[21][2:]
        by[21] = by[21][:2]
        order.remove(18)
    T = [t for i in order for t in by[i]]
    ops = []
    with (path / "edits.tsv").open() as f:
        for label, op, position, tex, cert, _ in csv.reader(
            f, delimiter="\t", quoting=csv.QUOTE_NONE
        ):
            row = int(label[1:])
            if row in rows and int(cert) >= 60:
                if op not in {"keep", "insert", "replace", "formula"}:
                    raise ValueError("unsupported edit")
                ops.append(
                    {
                        "row": row,
                        "op": op,
                        "where": position,
                        "text": tex,
                        "cert": int(cert),
                    }
                )
    result, skipped = collate.apply(T, ops)
    if skipped:
        raise ValueError("unplaced edit")
    return tokens, T, result


def reorder(toks):
    groups = [[a for a in toks if a["row"] == n] for n in (7, 9, 8)]
    before = next(j for j, t in enumerate(toks) if t["row"] == 7)
    blob = [t for group in groups for t in group]
    if [len(g) for g in groups] != [1, 1, 1] or toks[
        before : before + len(blob)
    ] != blob:
        raise ValueError("not the marginal note")
    return (
        toks[:before] + groups[2] + groups[0] + groups[1] + toks[before + len(blob) :]
    )


def rejoin(tokens):
    out = []
    for t in tokens:
        if (
            out
            and t["k"] == "m"
            and out[-1]["k"] == "m"
            and out[-1]["t"].rstrip().endswith("<")
            and t["t"].lstrip().startswith("(")
        ):
            out[-1] = dict(out[-1], t=out[-1]["t"] + " " + t["t"])
        else:
            out.append(t)
    return out


def measure(page, tokens, toks):
    ctx = collate.Ctx()
    ctx.names = ["leaf"]
    ctx.mapping = {"leaf": page}
    ctx.nums = [page]
    ctx.fkey = {
        str(page): [
            ("m", formulas.expand(t["t"], MACROS)) if t["k"] == "m" else ("w", t["t"])
            for t in tokens
        ]
    }
    with patch.object(collate, "a", ctx):
        ref = collate.mixed_key(page)
        hyp = collate.mixed_reading(ctx.names, {"leaf": toks}, {"leaf"})
        st, _ = collate.formulas(page, {"leaf": toks}, {"leaf"})
    words = [x[1] for x in ref if x[0] == "w"]
    read = [x[1] for x in hyp if x[0] == "w"]
    if read != collate.wordlist(toks):
        raise ValueError("word filter")
    return Counter(
        {
            **{
                k: st[k]
                for k in ("n", "exact", "off", "unread", "extra", "symbols", "wrong")
            },
            "read": sum(x[0] == "m" for x in hyp),
            "word_edits": formulas.dist(words, read),
        }
    )


def run():
    stages = {}
    before = 0
    for page in PAGES:
        ref, base, out = project(page)
        words = score1927.words(" ".join(x["t"] for x in ref if x["k"] != "m"))
        before += formulas.dist(words, collate.wordlist(base))
        for name, src in [("as_typed", ref), ("joined", rejoin(ref))]:
            for order, toks in (
                ("layout", out),
                ("note_after", reorder(out) if page == 53 else out),
            ):
                d = stages.setdefault(
                    name + "_" + order, {"all": Counter(), "pages": {}}
                )
                result = measure(page, src, toks)
                d["pages"][page] = result
                d["all"].update(result)
    return {"layout_word_edits": before, "results": stages}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
