"""python -I -B checks/run_all.py : one line a claim."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import C
for name, f in C:
    res, txt = f()
    print(name, res, txt, sep="\t")
