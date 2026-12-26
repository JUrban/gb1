"""python -I -B checks/run_all.py : one line a claim."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import claims
def results():
    for k in sorted(n for n in dir(claims) if re.fullmatch(r"L\d\d", n)):
        ok, what = getattr(claims, k)(); yield k, "PASS" if ok else "FAIL", what
if __name__ == "__main__":
    for r in results(): print("\t".join(r), flush=True)
