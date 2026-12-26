import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import C

def results():
    for x in C:
        if x["f"] is None: yield x, "not checkable", x["note"]
        else:
            r, t = x["f"](); yield x, "PASS" if r else "FAIL", t
if __name__ == "__main__":
    for x, r, t in results():
        if x["f"]: print(x["id"], r, t, sep="\t", flush=True)
