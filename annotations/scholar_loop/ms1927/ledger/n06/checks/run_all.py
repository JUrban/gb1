"""python -I -B checks/run_all.py : one line a claim (id, PASS or FAIL, what was computed)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import claims
for n in sorted(k for k in dir(claims) if len(k) == 3 and k[0] == "L" and k[1:].isdigit()):
    ok, txt = getattr(claims, n)()
    print(f"{n}\t{'PASS' if ok else 'FAIL'}\t{txt}")
