"""python -I -B checks/run_all.py : one line a claim.  With the argument `ledger` it also writes ledger.tsv from the same source."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import base, p95, p96, p97, p98

rows = []
for c in base.CLAIMS:
    res, what = c["f"]()
    print(f"{c['id']}\t{res}\t{what}")
    rows.append([c["id"], c["page"], c["place"].replace("-r", "–r"), c["kind"], c["says"], c["given"], res, c["repair"], c["ink"], c["status"], c["earlier"], c["note"]])
if sys.argv[1:] == ["ledger"]:
    assert all("\t" not in x and "\n" not in x and x for r in rows for x in r)
    open(os.path.join(os.path.dirname(HERE), "ledger.tsv"), "w", encoding="utf-8").write("".join("\t".join(r) + "\n" for r in rows))
