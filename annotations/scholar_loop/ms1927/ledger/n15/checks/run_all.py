"""python -I -B checks/run_all.py : one line a claim.  With the argument "ledger" it also writes ledger.tsv."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import C
from kernel import ROOT
EXTRA = [(81, "r01-r02", "other", "The term with epsilon is a function of a predicate, beta a function of a statement.", "a remark on what the signs apply to"),
         (81, "r25", "other", "The term shall be determined by the extent of the predicate.", "a demand, met by the axiom r28.1 (see the claim on both axioms)")]
rows = []
for c in C:
    try: ok, what = c["fn"]()
    except Exception as e: ok, what = False, f"error {type(e).__name__}: {e}"
    print(f"{c['id']}\t{'PASS' if ok else 'FAIL'}\t{what[:150]}")
    note = what + ("" if c["note"] == "-" else ". " + c["note"])
    if c["note"].startswith("first"): note = c["note"] + ". " + what
    rows.append([c["id"], str(c["page"]), c["place"], c["kind"], c["asserts"], c["given"], "PASS" if ok else "FAIL", c["repair"], c["ink"], c["status"], c["first"], note])
for i in range(len(EXTRA)): print(f"L{len(C) + 1 + i:02d}\tnot checkable\tinformal")
if "ledger" in sys.argv:
    for i, (p, pl, k, a, g) in enumerate(EXTRA, len(C) + 1): rows.append([f"L{i:02d}", str(p), pl, k, a, g, "not checkable", "-", "-", "not checkable", "-", "informal"])
    assert all(len(r) == 12 and not any("\t" in x or "\n" in x for x in r) for r in rows)
    open(os.path.join(ROOT, "ledger.tsv"), "w", encoding="utf-8").write("".join("\t".join(r) + "\n" for r in rows))
