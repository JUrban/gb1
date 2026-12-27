#!/usr/bin/env python3
"""Formula marks that the edition's second pass left unread (`¤`), with what a reader of the scholar loop read there.

    python scripts/loop_marks.py [OUT.json]

Reads the published files only: annotations/gaps2930/pNNN.json (rows with `marks_left`) and the ledgers of the
scholar loop, annotations/scholar_loop/ms2930/ledger/cNN/{ledger.tsv, pageNNN/changes.tsv}.  A reading is taken where a
ledger line proposes, for that row, to put something at an unread mark (`rNN.K: ¤ → …` or `unread -> …`) and says that
the ink shows it; the wording and what the reader saw come from changes.tsv.  The edition prints these as proposals
in block G (src/edition/machine.py); the mark in the text stays, because no blind reader has typed the sign.
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AT_MARK = r"r0*{row}(?:\.\d+\+?)?: *(?:¤|unread) *(?:→|->)"


def readings(pages, ledgers, changes):
    """pages: {page: {row: marks_left}}; ledgers: {(unit, line): [columns of ledger.tsv]}; changes: {(unit, page): [[row.word,
    kind, text, certainty, seen, line]]} -> [{page, row, reading, certainty, seen, ledger, verdict}], one for each
    change that a ledger line puts at an unread mark of a row that has one and calls shown by the ink."""
    out = []
    for (unit, page), rows in sorted(changes.items()):
        for c in rows:
            m = re.match(r"r0*(\d+)", c[0])
            if not m or len(c) < 6 or c[1] != "change":
                continue
            row = int(m.group(1)); led = ledgers.get((unit, c[5]))
            if not pages.get(page, {}).get(row) or led is None or len(led) < 10:
                continue
            if re.search(AT_MARK.format(row=row), led[7]) and led[8].startswith("shown"):
                out.append(dict(page=page, row=row, reading=c[2], certainty=int(c[3]) if c[3].isdigit() else None, seen=c[4],
                                ledger=f"{unit} {c[5]}", verdict=led[9]))
    return sorted(out, key=lambda x: (x["page"], x["row"]))


def load():
    pages = {}
    for f in sorted(glob.glob(f"{HERE}/annotations/gaps2930/p*.json")):
        d = json.load(open(f, encoding="utf-8")); p = int(re.search(r"p(\d+)\.json$", f).group(1))
        pages[p] = {int(r): v.get("marks_left", 0) for r, v in d["rows"].items() if v.get("marks_left")}
    ledgers, changes = {}, {}
    for f in sorted(glob.glob(f"{HERE}/annotations/scholar_loop/ms2930/ledger/c*/ledger.tsv")):
        unit = os.path.basename(os.path.dirname(f))
        for ln in open(f, encoding="utf-8"):
            c = ln.rstrip("\n").split("\t")
            if re.fullmatch(r"L\d+", c[0]):
                ledgers[(unit, c[0])] = c
        for g in sorted(glob.glob(f"{os.path.dirname(f)}/page*/changes.tsv")):
            p = int(re.search(r"page(\d+)", g).group(1))
            changes[(unit, p)] = [ln.rstrip("\n").split("\t") for ln in open(g, encoding="utf-8") if ln.strip()]
    return pages, ledgers, changes


def main():
    pages, ledgers, changes = load(); got = readings(pages, ledgers, changes)
    out = sys.argv[1] if len(sys.argv) > 1 else f"{HERE}/annotations/scholar_loop/ms2930/unread_marks.json"
    json.dump(dict(what="formula marks the edition's second pass left unread, as a reader of the scholar loop read them",
                   written_by="scripts/loop_marks.py", reader="claude-opus-5-6, stage 6 of the scholar loop (the computed ledger; annotations/scholar_loop/ms2930/ledger/PROVENANCE.json): "
                   "a reader who had the unit's pages, the lecture account and a checker, and went to the ink for every change", checked_blind=False,
                   sources=["annotations/gaps2930/pNNN.json", "annotations/scholar_loop/ms2930/ledger/cNN/ledger.tsv", "annotations/scholar_loop/ms2930/ledger/cNN/pageNNN/changes.tsv"],
                   marks_left=sum(sum(v.values()) for v in pages.values()), readings=got), open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"unread formula marks: {sum(sum(v.values()) for v in pages.values())} on {sum(bool(v) for v in pages.values())} pages; read by the loop with the ink: {len(got)} "
          f"({', '.join('p%d l%02d' % (x['page'], x['row']) for x in got)}) -> {os.path.relpath(out, HERE)}")


if __name__ == "__main__":
    main()
