"""writes ledger.tsv from the claims and their computed verdicts"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from run_all import results
n = {}
with open(os.path.join(H, "..", "ledger.tsv"), "w", encoding="utf-8") as o:
    for i, (page, place, kind, says, formal, repair, ink, status, earlier, note), v, msg in results():
        row = [i, str(page), place, kind, says, formal, v, repair, ink, status, earlier, (note + "; " if note != "-" else "") + "computed: " + msg]
        assert len(row) == 12 and not any("\t" in x or "\n" in x or not x for x in row), i
        assert (v == "FAIL") <= (status != "holds as read") and (v == "not checkable") == (status == "not checkable"), i
        n[v] = n.get(v, 0) + 1; o.write("\t".join(row) + "\n")
print(n)
