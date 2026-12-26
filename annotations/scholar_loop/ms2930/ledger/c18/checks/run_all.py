"""python -I -B checks/run_all.py : one line a claim.  With the argument `ledger` it also writes ledger.tsv."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import C
from calc import ROOT, sensitivity

rows, n = [], {}
for c in C:
    ok, msg = c["fn"](); r = "not checkable" if ok is None else "PASS" if ok else "FAIL"; n[r] = n.get(r, 0) + 1
    print(f"{c['id']}\t{r}\t{msg}")
    if sys.argv[1:] == ["ledger"]:
        note = c["note"].strip()
        if c["f"]:
            s, m = sensitivity(c["f"], c["steps"]); note = (note + " " if note else "") + f"Computed: {msg}. Of {m} variants with one sign changed the same step would accept {s}."
        else: note = (note + " " if note else "") + f"Computed: {msg}."
        row = [c["id"], f"page{c['page']:03d}", c["place"], c["kind"], c["says"], c["prog"], r, c["rep"], c["ink"], c["status"], c["dec"], note]
        assert len(row) == 12 and not any("\t" in x or "\n" in x or not x for x in row); rows.append("\t".join(row))
if rows: open(os.path.join(ROOT, "ledger.tsv"), "w", encoding="utf8").write("\n".join(rows) + "\n")
print("#", len(C), n, file=sys.stderr)
