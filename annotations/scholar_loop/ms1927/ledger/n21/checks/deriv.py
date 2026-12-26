"""The derivations behind page 112: arrow axioms with either negation pair, and Russell's formulas without associativity."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hilbert import *
ARROW = {"K": "A->(B->A)", "W": "(A->(A->B))->(A->B)", "C": "(A->(B->C))->(B->(A->C))", "B": "(B->C)->((A->B)->(A->C))"}
P1 = {"E": "A->(~A->B)", "M": "(~A->A)->A"}
P2 = {"R": "(A->B)->((A->~B)->~A)", "N": "~~A->A"}
PM4 = {"taut": "(A|A)->A", "add": "A->(B|A)", "perm": "(A|B)->(B|A)", "sum": "(B->C)->((A|B)->(A|C))"}
ASSOC = "(A|(B|C))->(B|(A|C))"
def ski(sy, a):
    D = sy.D; W, K, C, B = a["W"], a["K"], a["C"], a["B"]
    return D(B, D(B, W), D(B, B, C)), K, D(W, K)
def from_pair1():
    """pair II, and the lemmas of the completeness proof (Kalmar), from the arrow axioms and pair I"""
    sy = System({**ARROW, **P1}); a = sy.ax; S, K, I = ski(sy, a); E, M = a["E"], a["M"]
    b = lambda t: build(sy, t, S, K, I); out = {}
    out["S"] = (S, "(A->(B->C))->((A->B)->(A->C))"); out["I"] = (I, "A->A")
    N = b(lam("h", [M, lam("u", [E, "u", "h"])])); out["N"] = (N, P2["N"])
    R = b(lam("f g", [M, lam("h", [E, ["f", [N, "h"]], ["g", [N, "h"]]])])); out["R"] = (R, P2["R"])
    out["k2"] = (b(lam("n a", [E, "a", "n"])), "~A->(A->B)")
    out["k3"] = (b(lam("a m", [R, lam("f", ["f", "a"]), lam("f", "m")])), "A->(~B->~(A->B))")
    out["k4"] = (b(lam("a", [R, lam("u", "a"), I])), "A->~~A")
    out["k5"] = (b(lam("f g", [M, lam("m", ["g", [R, "f", lam("a", "m")]])])), "(A->B)->((~A->B)->B)")
    out["peirce"] = (b(lam("f", [M, lam("m", ["f", lam("a", [E, "a", "m"])])])), "((A->B)->A)->A")
    out["contra"] = (b(lam("f y", [M, lam("m", [E, "y", ["f", "m"]])])), "(~A->~B)->(B->A)")
    return sy, out
def from_pair2():
    sy = System({**ARROW, **P2}); a = sy.ax; S, K, I = ski(sy, a); R, N = a["R"], a["N"]
    b = lambda t: build(sy, t, S, K, I)
    return sy, {"E": (b(lam("a n", [N, [R, lam("u", "a"), lam("u", "n")]])), P1["E"]),
                "M": (b(lam("f", [N, [R, "f", I]])), P1["M"])}
def from_pm4():
    sy = System(PM4, pm=True); a = sy.ax; D = sy.D; taut, add, perm, sm = (a[k] for k in ("taut", "add", "perm", "sum"))
    def comp(*ps):                       # X->Y, Y->Z, ... give X->Z  (sum with ~X for A)
        r = ps[0]
        for p in ps[1:]: r = D(sm, p, r)
        return r
    left = comp(add, perm)                                                  # A -> A|C
    s6 = comp(left, add)                                                    # A -> B|(A|C)
    out = {}
    def fold(s): return comp(perm, D(sm, s), taut)                          # from A->X:  A|X -> X
    out["assoc"] = (comp(D(sm, D(sm, add)), fold(s6)), ASSOC)
    I = comp(add, taut); em = D(perm, I)                                    # A|~A
    dn = em                                                                 # A|~A with ~A for A is A -> ~~A
    out["em"] = (em, "A|~A")
    out["dn"] = (dn, "A->~~A")
    dne = D(perm, D(sm, dn, em)); out["dne"] = (dne, "~~A->A")
    out["K"] = (add, ARROW["K"]); out["B"] = (sm, ARROW["B"]); out["C"] = (out["assoc"][0], ARROW["C"])
    out["W"] = (fold(left), ARROW["W"])
    out["E"] = (comp(dn, left), P1["E"]); out["M"] = (comp(perm, D(sm, dne), taut), P1["M"])
    return sy, out
def report(f):
    sy, out = f()
    return {k: (sy.proves(th, g), "".join(sorted(x + " " for x in th[1])).strip()) for k, (th, g) in out.items()}
if __name__ == "__main__":
    for f in (from_pair1, from_pair2, from_pm4): print(f.__name__, report(f))
