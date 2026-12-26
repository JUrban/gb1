"""python -I -B checks/run_all.py : one line a claim"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import C
def results():
    for i, meta, f in C:
        ok, msg = f()
        yield i, meta, "not checkable" if ok is None else "PASS" if ok else "FAIL", msg
if __name__ == "__main__":
    for i, meta, v, msg in results(): print(f"{i}\t{v}\t{msg}")
