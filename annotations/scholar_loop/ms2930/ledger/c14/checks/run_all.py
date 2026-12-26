"""python -I -B checks/run_all.py : one line a claim.  With the argument "ledger" it also writes ledger.tsv."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import L, ROOT
rows = []; n = {}
for i, c in enumerate(L, 1):
    k = f"L{i:02d}"
    if c["fn"] is None: v, w = "not checkable", "-"
    else:
        ok, w = c["fn"](); v = "PASS" if ok else "FAIL"
    n[v] = n.get(v, 0) + 1
    print(f"{k}\t{v}\t{w}")
    rows.append([k, f"{c['page']:03d}", c["place"], c["kind"], c["says"], c["claim"], v, c["repair"], c["ink"], c["status"], c["earlier"], c["note"]])
if sys.argv[1:] == ["ledger"]:
    assert all(len(r) == 12 and not any("\t" in x or "\n" in x or not x for x in r) for r in rows)
    with open(os.path.join(ROOT, "ledger.tsv"), "w", encoding="utf8") as f:
        f.writelines("\t".join(r) + "\n" for r in rows)
    print(len(rows), n)
