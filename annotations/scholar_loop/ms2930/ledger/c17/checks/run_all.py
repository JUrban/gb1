"""python -I -B checks/run_all.py : one line a claim, id, PASS / FAIL / not checkable, what was computed."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import claims
from table import ROWS

def results():
    for r in ROWS:
        if r["fn"] is None:
            yield r, "not checkable", r["note"]
        else:
            ok, text = getattr(claims, r["fn"])(); yield r, "PASS" if ok else "FAIL", text
if __name__ == "__main__":
    for r, v, t in results(): print(r["id"], v, t, sep="\t")
