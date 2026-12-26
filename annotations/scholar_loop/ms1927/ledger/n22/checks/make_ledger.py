import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from run_all import results
out = []
for x, r, t in results():
    note = x["note"] if x["f"] is None else (x["note"] + ". " if x["note"] != "-" else "") + "Computed: " + t
    row = [x["id"], x["page"], x["place"], x["kind"], x["says"], x["given"], r, x["repair"], x["ink"], x["status"], x["earlier"], note]
    assert len(row) == 12 and all(c and "\t" not in c and "\n" not in c for c in row), row
    out.append("\t".join(row))
open(os.path.join(H, "..", "ledger.tsv"), "w", encoding="utf8").write("\n".join(out) + "\n")
