import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import CL
for f in CL:
    r, t = f(); print(f.__name__, r, t, sep="\t")
