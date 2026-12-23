#!/usr/bin/env python
"""Which rejected words get a second look, and with what result.

A reader rejects a word (`different`) or cannot decide (`unclear`) by comparing the ink with
three known outlines of the word.  Those three were chosen among the 12 best-aligned crops of
the word; for a frequent word with two forms that can be the rarer form (für: joined to the
following word, with a loop at the foot; the usual form is a bare stroke).  Rows where at
most one of the three outlines shown survives when they are chosen among the 40 best-aligned
crops instead are shown again, to a reader who has not seen them, with five outlines from the
larger pool.

    python scripts/review_second_look.py list  VERDICT_DIR BANK OUT.tsv      rows to show again
    python scripts/review_second_look.py apply VERDICT_DIR SECOND_DIR OUT_DIR  tables with the second verdict in place
                                                                              of the first (first kept in `note`)
"""
import csv, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{ROOT}/src")
COLS = ["page", "line", "pos", "reading", "verdict", "better", "note"]


def tables(d):
    for f in sorted(glob.glob(f"{d}/*p[0-9][0-9][0-9].tsv")):
        yield f, list(csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"))


def main():
    cmd = sys.argv[1]
    if cmd == "list":
        from edition.review import Bank
        vdir, bank, out = sys.argv[2:5]
        b12, b40 = Bank(bank, pool=12), Bank(bank, pool=40)
        n = k = 0
        with open(out, "w", encoding="utf-8") as fo:
            fo.write("page\tline\tpos\treading\tfirst\n")
            for _, rows in tables(vdir):
                for r in rows:
                    if r["verdict"] not in ("different", "unclear"):
                        continue
                    n += 1
                    pg = int(r["page"])
                    a = {x["id"] for x in b12.exemplars(r["reading"], 3, not_page=pg)}
                    b = {x["id"] for x in b40.exemplars(r["reading"], 3, not_page=pg)}
                    if len(a & b) <= 1 and b:
                        k += 1
                        fo.write(f"{r['page']}\t{r['line']}\t{r['pos']}\t{r['reading']}\t{r['verdict']}\n")
        print(f"{k} of {n} rejected or unclear rows get a second look -> {out}")
    elif cmd == "apply":
        vdir, sdir, odir = sys.argv[2:5]
        second = {}
        for _, rows in tables(sdir):
            for r in rows:
                second[(int(r["page"]), int(r["line"]), int(r["pos"]))] = r
        os.makedirs(odir, exist_ok=True)
        changed = {}
        for f, rows in tables(vdir):
            for r in rows:
                s = second.get((int(r["page"]), int(r["line"]), int(r["pos"])))
                if s and (s.get("verdict") or "").strip():
                    key = (r["verdict"], s["verdict"].strip())
                    changed[key] = changed.get(key, 0) + 1
                    r["note"] = f"second look ({s.get('note', '').strip()}); first look: {r['verdict']} ({r.get('note', '').strip()})"
                    r["verdict"], r["better"] = s["verdict"].strip(), (s.get("better") or "").strip()
            with open(f"{odir}/{os.path.basename(f)}", "w", encoding="utf-8", newline="") as fo:
                fo.write("\t".join(COLS) + "\n")
                for r in rows:
                    fo.write("\t".join((r.get(c) or "").replace("\t", " ").replace("\n", " ").strip() for c in COLS) + "\n")
        print("first -> second:", {f"{a} -> {b}": n for (a, b), n in sorted(changed.items())})


if __name__ == "__main__":
    main()
