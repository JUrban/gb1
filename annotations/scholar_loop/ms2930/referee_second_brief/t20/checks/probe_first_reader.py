"""How much of the first reader's K14 really uses the premise?  (reads his kernel, changes nothing)"""
import sys, os, re, collections, random
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, H + "/proof/checks")
from kernel import *
import so
f = lambda s, **m: F(f"${s}$", m)
src = open(H + "/proof/checks/run_all.py", encoding="utf8").read()
exec(src[src.index("def rnd(seed)"):src.index("cnt = coll")])
last = lines = tot = 0; rules = collections.Counter()
for s in range(400):
    E, pr = rnd(s); dep = []
    for r, a, g in E.steps:
        ix = a[:2] if r == "mp" else a[:1] if r in ("sub", "all", "ex", "allinv", "exinv") else ()
        d = r == "prem" or any(dep[i] for i in ix); dep.append(d)
        if d: rules[r] += 1
    last += dep[-1]; lines += sum(dep); tot += len(dep)
print("last line rests on premise:", last, "of 400; lines:", lines, "of", tot, dict(rules))
