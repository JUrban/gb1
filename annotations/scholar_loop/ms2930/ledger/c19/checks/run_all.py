import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import CLAIMS
def results():
    for c in CLAIMS:
        try: ok, what = c["fn"]()
        except Exception as e: ok, what = False, f"{type(e).__name__}: {e}"
        yield c, "not checkable" if ok is None else "PASS" if ok else "FAIL", what
if __name__ == "__main__":
    for c, r, w in results(): print(c["id"], r, w, sep="\t")
