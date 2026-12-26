import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import claims
def results():
    out = {}
    for k in sorted(n for n in dir(claims) if len(n) == 3 and n[0] == "L" and n[1:].isdigit()):
        ok, what = getattr(claims, k)(); out[k] = ("PASS" if ok else "FAIL", what)
    return out
if __name__ == "__main__":
    for k, (r, w) in results().items(): print(k, r, w, sep="\t")
