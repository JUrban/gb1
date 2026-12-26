"""writes ../ledger.tsv from the claims and their results"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_all import results
from page import ROOT
n = {}
with open(os.path.join(ROOT, "ledger.tsv"), "w", encoding="utf8") as o:
    for c, r, w in results():
        note = (c["note"] + " | " if c["note"] != "-" else "") + "computed: " + w
        cols = [c["id"], c["page"], c["place"], c["kind"], c["says"], c["formal"], r, c["repair"], c["ink"], c["status"] if r != "FAIL" else "open", c["earlier"], note]
        assert len(cols) == 12 and not any("\t" in x or "\n" in x for x in cols)
        o.write("\t".join(cols) + "\n"); n[r] = n.get(r, 0) + 1
print(n)
