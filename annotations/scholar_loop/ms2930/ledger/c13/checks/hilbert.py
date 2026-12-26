"""Derivations from the axioms of p. 22 (I-V) with substitution instances and detachment only.
P collects lines; verify() re-checks every line independently of how it was made."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import parse, show, instance_of, taut
AX = {"I1": "A -> (B -> A)", "I2": "(A -> (A -> B)) -> (A -> B)", "I3": "(A -> (B -> C)) -> (B -> (A -> C))",
      "I4": "(B -> C) -> ((A -> B) -> (A -> C))",
      "II1": "A & B -> A", "II2": "A & B -> B", "II3": "(A -> B) -> ((A -> C) -> (A -> B & C))",
      "III1": "A -> A | B", "III2": "B -> A | B", "III3": "(B -> A) -> ((C -> A) -> (B | C -> A))",
      "IV1": "(A <-> B) -> (A -> B)", "IV2": "(A <-> B) -> (B -> A)", "IV3": "(A -> B) -> ((B -> A) -> (A <-> B))",
      "V1": "(A -> B) -> (~B -> ~A)", "V2": "(A -> ~A) -> ~A", "V3": "~~A -> A"}
imp = lambda a, b: ("imp", a, b)
F = lambda x: parse(x) if isinstance(x, str) else x
def put(f, m):
    return m.get(f[1], f) if f[0] == "var" else (f[0],) + tuple(put(x, m) for x in f[1:])
class P:
    def __init__(s, *hyps):
        s.h = [F(x) for x in hyps]; s.L = []
        for x in s.h: s.add(x, ("hyp",))
    def add(s, f, why): s.L.append((f, why)); return f
    def ax(s, n, **m): return s.add(put(parse(AX[n]), {k: F(v) for k, v in m.items()}), ("ax", n))
    def mp(s, a, ab):
        assert ab[0] == "imp" and ab[1] == a, "detachment does not fit"
        return s.add(ab[2], ("mp", a, ab))
    # derived rules, each reduced to axioms + detachment
    def ante(s, b, a): return s.mp(b, s.ax("I1", A=b, B=a))                      # B  =>  A->B
    def contract(s, f): return s.mp(f, s.ax("I2", A=f[1], B=f[2][2]))            # A->(A->B) => A->B
    def swap(s, f): return s.mp(f, s.ax("I3", A=f[1], B=f[2][1], C=f[2][2]))
    def chain(s, f, g): return s.mp(f, s.mp(g, s.ax("I4", A=f[1], B=f[2], C=g[2])))
    def conj(s, f, g): return s.mp(g, s.mp(f, s.ax("II3", A=f[1], B=f[2], C=g[2])))
    def disj(s, f, g): return s.mp(g, s.mp(f, s.ax("III3", A=f[2], B=f[1], C=g[1])))
    def refl(s, a): return s.contract(s.ax("I1", A=a, B=a))
    def contra(s, f): return s.mp(f, s.ax("V1", A=f[1], B=f[2]))
    def dni(s, a):                                                               # A->~~A from I, V 1), V 2)
        n = ("not", F(a)); g = s.chain(s.ax("I1", A=a, B=n), s.ax("V1", A=n, B=a))
        return s.chain(g, s.ax("V2", A=n))
    def left(s, f): return s.mp(f, s.ax("IV1", A=f[1], B=f[2]))
    def right(s, f): return s.mp(f, s.ax("IV2", A=f[1], B=f[2]))
    def join(s, f, g): return s.mp(g, s.mp(f, s.ax("IV3", A=f[1], B=f[2])))
    def importation(s, f):                                                       # A->(B->C) => A&B->C
        A, B = f[1], f[2][1]
        g = s.chain(s.ax("II1", A=A, B=B), f)
        return s.contract(s.chain(s.ax("II2", A=A, B=B), s.swap(g)))
    def exportation(s, f):                                                       # A&B->C => A->(B->C)
        A, B, C = f[1][1], f[1][2], f[2]
        g = s.chain(s.ax("I1", A=A, B=B), s.ax("II3", A=B, B=A, C=B))
        g = s.mp(s.refl(B), s.swap(g))                                           # A->(B->A&B)
        return s.chain(g, s.mp(f, s.ax("I4", A=B, B=f[1], C=C)))
    def verify(s, goal):
        """every line: hypothesis, instance of an axiom, or detachment from earlier lines; the last line is the goal"""
        seen = set()
        for f, w in s.L:
            if w[0] == "hyp": ok = f in s.h
            elif w[0] == "ax": ok = instance_of(show(f), AX[w[1]]) is not None
            else: ok = w[1] in seen and w[2] in seen and w[2] == ("imp", w[1], f)
            if not ok: return False
            seen.add(f)
        return s.L[-1][0] == F(goal)
