"""Writes ledger.tsv from the claims registered in p42, p43, p44, p46 and the results computed now."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_all import results
from base import ROOT
with open(os.path.join(ROOT, "ledger.tsv"), "w", encoding="utf-8") as h:
    for n, c, r, what in results():
        st = c["status"] or {"PASS": "holds as read", "FAIL": "open", "not checkable": "not checkable"}[r]
        note = (c["note"] + ". " if c["note"] != "-" else "")
        for p in ("first: ", "asked: "):
            if note.startswith(p): note = p[:-2] + " " + note[len(p):]
        row = [f"L{n:02d}", c["page"], c["place"], c["kind"], c["says"], c["formal"], r, c["repair"], c["ink"], st, c["earlier"], note + "Computed: " + what]
        assert len(row) == 12 and not any("\t" in x or "\n" in x or not x for x in row)
        h.write("\t".join(row) + "\n")
