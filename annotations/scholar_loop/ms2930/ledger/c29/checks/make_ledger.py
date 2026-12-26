"writes ledger.tsv from claims.py and the results"
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import L
from run_all import results
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(R, "ledger.tsv"), "w") as f:
    for c, (i, res, txt) in zip(L, results()):
        pg, pl, kind, says, claim, _, rep, ink, st, earlier, note = c
        n = note if note != "-" else ""
        if earlier != "-" and not n.startswith(("first", "asked")): n = "first; " + n
        full = (n + (" | " if n else "") + "computed: " + txt) if res != "not checkable" else n
        row = [i, str(pg), pl, kind, says, claim, res, rep, ink, st, earlier, full]
        row = [x.replace("\t", " ").replace("\n", " ") or "-" for x in row]; assert len(row) == 12
        f.write("\t".join(row) + "\n")
