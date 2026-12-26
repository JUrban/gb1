"""D = German A, B and C = German B and C; Du(a) stands for D(a,u).  U is Sol for u, Z is Sol for every z.  Checks behind answer.md."""
import os, sys
T = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"); sys.path.insert(0, T)
from logic import *
n = [0]
def K(ok, says):
    n[0] += 1; print(f"K{n[0]:02d} {'PASS' if ok else 'FAIL'} {says}")
U = "((ex a. Du(a)) & (all a. all b. (Du(a) & Du(b) -> a = b)))"
Z = "(all z. ((ex a. D(a,z)) & (all a. all b. (D(a,z) & D(b,z) -> a = b))))"
P = "(ex a. ex b. (Du(a) & D(b,v) & (B(a) -> C(a,b,v))))"
def Q(l): return f"(ex a. (Du(a) & (B(a) -> (ex b. (D(b,v) & C(a,b,{l}))))))"
G = "(ex a. (Du(a) & (B(a) -> (all v. ex b. (D(b,v) & C(a,b,v))))))"
val = lambda s, k: valid_upto(s, k, limit=600_000)
# ledger form: premiss for all v, Sol for u and all z
m = val(f"{U} & {Z} & (all v. {P}) -> {Q('c')}", 2)
K(m is not None and m[0] == 2, "r26.4 -> r27 with last letter c: countermodel with 2 elements (Sol granted, premiss for every v)")
K(val(f"{U} & {Z} & (all v. {P}) -> {Q('v')}", 2) is None, "the same with last letter v: no countermodel up to 2 (samples; proof is K03)")
# complete: witnesses a0,b0 of the premiss put into the conclusion.  d=Du(a0) e=D(b0,v) b=B(a0) s=C(a0,b0,v) t=C(a0,b0,c)
K(taut("(d & e & (b -> s)) -> (d & (b -> (e & s)))"), "r26.4 -> r27 with v: its instance at the premiss's own witnesses is a tautology (proof, Sol not needed)")
K(not taut("(d & e & (b -> s)) -> (d & (b -> (e & t)))"), "the same instance with c is no tautology")
m = val(f"{U} & {Z} & (all v. {Q('c')}) -> {G}", 2)
K(m is not None, "from r27 with c (for every v) the goal r26.8/r28 does not follow: countermodel")
K(val(f"{U} & {Z} & (all v. {Q('v')}) -> {G}", 2) is None, "from r27 with v (for every v) the goal: no countermodel up to 2 (samples; proof is K07)")
# complete: a0 with Du(a0); if the goal fails at a0, then b0=B(a0) and at some v0 no b has D(b,v0)&C(a0,b,v0).
# r27 at v0 gives a1,b1: d1=Du(a1), b1=B(a1), e=D(b1,v0), s1=C(a1,b1,v0); q: a1=a0; s0=C(a0,b1,v0)
K(taut("(d0 & (d1 & d0 -> q) & (q -> ((b0 <-> b1) & (s0 <-> s1))) & d1 & (b1 -> e & s1)) -> ~(b0 & ~(e & s0))"),
  "r27 with v -> goal: the instances at a0, v0, a1, b1 refute the denial of the goal (proof, uniqueness from Sol used)")
