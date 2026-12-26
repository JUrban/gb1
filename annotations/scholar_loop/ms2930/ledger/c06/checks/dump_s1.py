"""Runs find_s1 once and writes the derivations found as numbered detachments (s1_steps.txt: name, major, minor)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from find_s1 import *
g = {k: GO[k] for k in ("Kk", "W", "a", "b", "mpp", "efq", "cm")}
f = run(AX, g, 20, 57)
ids = {}; out = []
def add(t):
    if isinstance(t, str): return t
    if t not in ids:
        a, b = add(t[1]), add(t[2]); ids[t] = "n%d" % (len(ids) + 1); out.append("%s\t%s\t%s" % (ids[t], a, b))
    return ids[t]
for k, src in f.items(): out.append("goal\t%s\t%s" % (k, add(pt(src))))
open(os.path.join(HERE, "s1_steps.txt"), "w").write("\n".join(out) + "\n"); print(len(out), "lines")
