"""Run from the reader's folder: python -I -B checks/run_all.py   (one line a claim)

Pages 1-3 hold no formula.  Only L01 has a core a program can decide; its formula is the
reader's formalisation, not something written on the page.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from logic import contradiction, satisfiable_upto

NAIVE = "ex y. all x. (E(x,y) <-> ~E(x,x))"      # unrestricted comprehension for "not in itself"
CONTROL = "ex y. all x. (E(x,y) <-> ~(x = x))"   # comprehension for an empty predicate: must be satisfiable


def L01():
    # x := y in the matrix gives E(y,y) <-> ~E(y,y), propositionally "P <-> ~P": refutation in every domain
    general = contradiction("P <-> ~P")
    small = not satisfiable_upto(NAIVE, 3)
    control = bool(satisfiable_upto(CONTROL, 3))
    ok = general and small and control
    return ("PASS" if ok else "FAIL",
            f"instance x:=y contradictory {general}; no model up to 3 {small}; control satisfiable {control}")


def nc(why):
    return lambda: ("not checkable", why)


CLAIMS = [
    ("L01", L01),
    ("L02", nc("report of a programme; no axioms or derivation given")),
    ("L03", nc("about whole theories; no axioms given")),
    ("L04", nc("about the method of analysis; infinite domain, no formula")),
    ("L05", nc("historical examples of restrictions; no derivability claim made")),
]

if __name__ == "__main__":
    for name, f in CLAIMS:
        print(name, *f(), sep="\t")
