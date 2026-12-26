"""python -I -B checks/run_all.py : one line a claim."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p13, p14, p15, p16
fs = {k: f for m in (p13, p14, p15, p16) for k, f in vars(m).items() if k[0] == "L" and k[1:].isdigit()}
for k in sorted(fs):
    print(k, *fs[k](), sep="\t")
