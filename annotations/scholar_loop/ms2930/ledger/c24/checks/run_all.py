"""python -I -B checks/run_all.py   prints one line a claim; with the word 'ledger' it also writes ledger.tsv."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import CLAIMS
rows = []
for i, (f, page, place, kind, says, given, repair, ink, status, earlier, note) in enumerate(CLAIMS, 1):
    ok, what = f()
    res = "not checkable" if ok is None else "PASS" if ok else "FAIL"
    print(f"L{i:02d}\t{res}\t{what}", flush=True)
    rows.append([f"L{i:02d}", page, place, kind, says, given, res, repair, ink, status, earlier, f"{note}; computed: {what}" if note != "-" else f"computed: {what}"])
if "ledger" in sys.argv:
    assert all(len(r) == 12 and not any("\t" in c or "\n" in c for c in r) for r in rows)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ledger.tsv"), "w").write("".join("\t".join(r) + "\n" for r in rows))
