"""Shared helpers.  D stands for the German A (the formula of the restricted epsilon), P,Q for the Latin formula variables
A,B, S,T,B,C,K for the other German letters, w for u'.  Every claim is a function with its ledger line in the decorator."""
import os, sys, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import *
CLAIMS = []


def claim(page, place, kind, says, given, repair="-", ink="-", status="holds as read", earlier="-", note="-"):
    def deco(f):
        CLAIMS.append(dict(id=f"L{len(CLAIMS) + 1:02d}", page=page, place=place, kind=kind, says=says, given=given, repair=repair,
                           ink=ink, status=status, earlier=earlier, note=note, f=f))
        return f
    return deco


def fo(s, n):
    """valid over 1..n elements?"""
    c = valid_upto(s, n, limit=600_000)
    return ("PASS", f"no countermodel up to {n}") if c is None else ("FAIL", f"countermodel with {c[0]} element(s)")


def tt(s):
    c = counter(s)
    return ("PASS", "truth table") if c is None else ("FAIL", f"false under {c}")


SOL = "((ex a. D(a)) & (all a. all b. (D(a) & D(b) -> a = b)))"
# with the parameter fixed: Du(a) for D(a,u), Dw(a) for D(a,u')
SOLU = SOL.replace("D(", "Du("); SOLW = SOL.replace("D(", "Dw(")
SOLP = "(all z. ((ex a. D(a,z)) & (all a. all b. (D(a,z) & D(b,z) -> a = b))))"

# numbers 0..N-1 and all sets A, B of them
N = 7
SETS = [frozenset(i for i in range(N) if m >> i & 1) for m in range(2 ** N)]
R = range(N)


def imp(p, q): return (not p) or q
def least(A, a): return a in A and all(imp(c < a, c not in A) for c in R)          # German A of page 97
def KA(A, a): return imp(bool(A), least(A, a)) and imp(not A, a == 0)              # K_A a
def comp(A): return frozenset(R) - A


def kappa(A):
    c = [a for a in R if KA(A, a)]
    assert len(c) == 1
    return c[0]


def cands(A, ax=(1, 2, 3)):
    """all values e that the axioms (I) Ab->Ae, (II) Ab->e<=b, (III) e/=0->Ae allow for e = eps_a Aa"""
    return [e for e in R if (1 not in ax or not A or e in A) and (2 not in ax or all(e <= b for b in A)) and (3 not in ax or e == 0 or e in A)]


def num(test, sets=SETS):
    """test(A) for every set A"""
    for A in sets:
        if not test(A):
            return "FAIL", f"fails for A={sorted(A)}"
    return "PASS", f"all {len(sets)} sets A of numbers < {N}"


def pairs(test, ext=True):
    """test(A, B, ea, eb, b) for all A, B (equivalent if ext), all values ea, eb the axioms allow, all b"""
    k = 0
    for A in SETS:
        for B in ([A] if ext else SETS):
            for ea in cands(A):
                for eb in cands(B):
                    for b in R:
                        k += 1
                        if not test(A, B, ea, eb, b):
                            return "FAIL", f"A={sorted(A)} ea={ea} eb={eb} b={b}"
    return "PASS", f"{k} cases, numbers < {N}"
