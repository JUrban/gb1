"""Is the checker itself sound and strict?  1) every theorem used without premise is true in all structures of 1-2 things;
2) forbidden steps are refused."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kernel, itertools
from kernel import *
seen = []; mk = kernel._mk
def spy(f, ps, why):
    t = mk(f, ps, why)
    if not t.hyps: seen.append(f)
    return t
kernel._mk = spy
from run_all import results
r = [x for _, x, _ in results()]
u = {}
for f in seen: u.setdefault(db(f), f)
bad = n = 0
import time; T0 = time.time()
for f in sorted(u.values(), key=lambda f: len(show(f))):
    if time.time() - T0 > 35: break
    try: bad += valid_upto(f, 2, 1100) is not None; n += 1
    except ValueError: pass
print("theorems made", len(u), "tested", n, "false", bad)
A = lambda *v: ("pred", "A", v)
def refused(fn):
    try: fn()
    except (ValueError, AssertionError): return True
    return False
i = taut_(I(A("a"), A("a")))
print("refused:", refused(lambda: gen(i, "a", "x")), refused(lambda: exi(i, "a", "x")), refused(lambda: tc([], I(("ex","x",A("x")), ("all","x",A("x"))))),
      refused(lambda: ax_all(("all","x",("ex","y",A("x","y"))), "y")), refused(lambda: pull("all","or",A("x"),"x",A("x"))),
      refused(lambda: Thm(A("a"), (), "", None)))
