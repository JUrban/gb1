"""python -I -B checks/run_all.py : one line a claim.  With --ledger also writes ledger.tsv from the entries of claims.py."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from claims import C
rows = []
for c in C:
    if c["fn"] is None:
        res = "not checkable"
    else:
        try:
            ok, what = c["fn"]()
        except Exception as e:
            ok, what = False, f"ERROR {type(e).__name__}: {e}"
        res = "PASS" if ok else "FAIL"
        print(c["id"], res, what, sep="\t")
    rows.append([c["id"], c["page"], c["place"], c["kind"], c["says"], c["given"], res, c["repair"], c["ink"], c["status"], c["earlier"], c["note"]])
if "--ledger" in sys.argv:
    with open(os.path.join(here, "..", "ledger.tsv"), "w", encoding="utf-8") as f:
        for r in rows:
            assert len(r) == 12 and all(x and "\t" not in x and "\n" not in x for x in r)
            f.write("\t".join(r) + "\n")
