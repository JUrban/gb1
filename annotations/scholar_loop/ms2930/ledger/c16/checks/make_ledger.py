"""writes ledger.tsv from the claims and the computed verdicts"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from claims import results
rows = []; n = {}
for i, v, what, c in results():
    n[v] = n.get(v, 0) + 1; note = c["note"] + ("" if v == "PASS" and "random" not in what else "; computed: " + what)
    r = [i, c["page"], c["place"], c["kind"], c["says"], c["given"], v, c["repair"], c["ink"], c["status"], c["earlier"], note.removeprefix("-; ")]
    assert len(r) == 12 and not any("\t" in x or "\n" in x or not x for x in r), i
    assert (v == "FAIL") == (c["status"] not in ("holds as read", "not checkable")), (i, v, c["status"])
    rows.append("\t".join(r))
open(os.path.join(os.path.dirname(H), "ledger.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
print(len(rows), n)
