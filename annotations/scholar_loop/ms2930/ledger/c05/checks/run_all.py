"""python -I -B checks/run_all.py : one line a claim.  With the argument 'ledger' it also writes ledger.tsv."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import CL, ROOT
rows = []; n = {}
for i, page, place, kind, says, formal, fn, rep, ink, status, earlier, note in CL:
    if fn is None: res, what = "not checkable", note
    else:
        ok, what = fn(); res = "PASS" if ok else "FAIL"
    n[res] = n.get(res, 0) + 1
    if (res == "PASS") != (status == "holds as read") and res != "not checkable": what += "  [STATUS DOES NOT AGREE]"
    print(f"{i}\t{res}\t{what}")
    row = [i, f"page{page:03d}", place, kind, says, formal, res, rep, ink, status, earlier, (note if note != "-" else "") + ("" if fn is None else (" | " if note != "-" else "") + "computed: " + what)]
    assert len(row) == 12 and all(x and "\t" not in x and "\n" not in x for x in row), i
    rows.append("\t".join(row))
if sys.argv[1:] == ["ledger"]:
    open(os.path.join(ROOT, "ledger.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
    print(len(rows), n, file=sys.stderr)
