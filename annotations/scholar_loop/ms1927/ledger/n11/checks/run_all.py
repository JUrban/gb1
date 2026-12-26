import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import R
for n in sorted(R):
    ok, what = R[n]()
    print(f"L{n:02d}\t{'PASS' if ok else 'FAIL'}\t{what}", flush=True)
