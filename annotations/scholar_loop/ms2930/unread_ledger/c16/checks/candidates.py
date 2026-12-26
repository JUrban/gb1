"""Candidates for the formulas nobody read, computed BEFORE the ink of their rows was opened."""
import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import *

OPS = ["&", "|", "->", "<->"]


def p65_r10():
    """X op Y op Z (each letter once, both bracketings, no bars) equivalent to (A->C)&(B->C)."""
    t = "(A -> C) & (B -> C)"; out = []; n = 0
    for x, y, z in itertools.permutations("ABC"):
        for o, p in itertools.product(OPS, repeat=2):
            for s in (f"({x} {o} {y}) {p} {z}", f"{x} {o} ({y} {p} {z})"):
                n += 1
                if equiv(s, t):
                    out.append(s)
    return n, out


def p65_r13():
    """(l1 op l2) p (l3 op l4), two letters a side, no bars, equivalent to A <-> B."""
    out = []; n = 0
    sides = [f"({x} {o} {y})" for x, y in (("A", "B"), ("B", "A")) for o in OPS[:3]]
    for s, u in itertools.product(sides, repeat=2):
        for p in OPS[:3]:
            n += 1
            if equiv(f"{s} {p} {u}", "A <-> B"):
                out.append(f"{s} {p} {u}")
    return n, out


def p66_r12():
    """Q x. A(x) op A(v), or turned round: which are provable and give all x. A(x) -> A(b) by putting b for v?"""
    goal = parse("(all x. A(x)) -> A(b)"); out = []; n = 0
    for v in "abc":
        for q in ("all", "ex"):
            for s in (f"({q} x. A(x)) -> A({v})", f"A({v}) -> {q} x. A(x)"):
                n += 1
                t = parse(s.replace(f"A({v})", "A(b)"))
                if v != "b" and valid_upto(s, 3) is None and t == goal:
                    out.append(s)
    return n, out


if __name__ == "__main__":
    for f in (p65_r10, p65_r13, p66_r12):
        n, o = f(); print(f.__name__, n, "tried;", len(o), "pass:", " ; ".join(o))
