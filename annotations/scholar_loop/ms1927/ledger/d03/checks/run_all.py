"""python -I -B checks/run_all.py          prints one line a claim
   python -I -B checks/run_all.py ledger   also writes ledger.tsv from the claims and these results"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from claims import OUT
rows = []
for i, (page, place, kind, says, given, f, rep, ink, st, dec, note) in enumerate(OUT, 1):
    k = f"L{i:02d}"
    if f is None: res, what = "not checkable", note
    else:
        ok, what = f(); res = "PASS" if ok else "FAIL"
    print(f"{k}\t{res}\t{what}", flush=True)
    n = note if f is None else what if note == '-' else f"{note}. Computed: {what}" if not note.startswith("first:") else f"{note}. {what}"
    rows.append([k, f"{page:03d}", place, kind, says, given, res, rep, ink, st, dec, n])
if sys.argv[1:] == ["ledger"]:
    assert all(len(r) == 12 and not any("\t" in c or "\n" in c for c in r) for r in rows)
    open(os.path.join(H, "..", "ledger.tsv"), "w").write("".join("\t".join(r) + "\n" for r in rows))
