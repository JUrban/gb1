import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import L
def results():
    for i, c in enumerate(L, 1):
        if c[5] is None: yield f"L{i:02d}", "not checkable", c[-1]; continue
        ok, txt = c[5](); yield f"L{i:02d}", "PASS" if ok else "FAIL", txt
if __name__ == "__main__":
    for r in results(): print("\t".join(r), flush=True)
