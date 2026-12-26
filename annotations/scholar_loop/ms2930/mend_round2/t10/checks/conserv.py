r"""II, III, IV (and V 1, V 2) add no formula in -> alone to group I: the translation of derivations, carried out.

Formulas: ("var",x) ("imp",a,b) ("and",a,b) ("or",a,b) ("iff",a,b) ("not",a), as tools/logic.py parses them.
A proof is a node  (conclusion, "ax", name, substitution) | (conclusion, "mp", minor, major) | (conclusion, "hyp").
check() is the only judge: it knows the axioms, substitution and detachment, and nothing else."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from logic import parse, show
sys.setrecursionlimit(20000)

AXS = {"I1": "A -> (B -> A)", "I2": "(A -> (A -> B)) -> (A -> B)", "I3": "(A -> (B -> C)) -> (B -> (A -> C))",
       "I4": "(B -> C) -> ((A -> B) -> (A -> C))",
       "II1": "(A & B) -> A", "II2": "(A & B) -> B", "II3": "(A -> B) -> ((A -> C) -> (A -> (B & C)))",
       "III1": "A -> (A | B)", "III2": "B -> (A | B)", "III3": "(B -> A) -> ((C -> A) -> ((B | C) -> A))",
       "IV1": "(A <-> B) -> (A -> B)", "IV2": "(A <-> B) -> (B -> A)", "IV3": "(A -> B) -> ((B -> A) -> (A <-> B))",
       "V1": "(A -> B) -> (~B -> ~A)", "V2": "(A -> ~A) -> ~A", "V2b": "A -> ~~A", "V3": "~~A -> A"}
AX = {k: parse(v) for k, v in AXS.items()}
I = ("I1", "I2", "I3", "I4")
FALSUM = "f0"                       # the variable that stands for the false, only used when there is a bar

def imp(a, b): return ("imp", a, b)
def chain(xs, y):
    for x in reversed(xs): y = imp(x, y)
    return y
def inst(f, s): return s.get(f[1], f) if f[0] == "var" else (f[0],) + tuple(inst(x, s) for x in f[1:])
def variables(f): return {f[1]} if f[0] == "var" else set().union(*[variables(x) for x in f[1:]])
def pure(f): return f[0] == "var" or (f[0] == "imp" and pure(f[1]) and pure(f[2]))

# ---- the judge
def check(p, allowed, hyps=()):
    """number of lines of the derivation p if every line is an instance of an allowed axiom or a detachment, else None"""
    seen, st = set(), [p]
    while st:
        q = st.pop()
        if id(q) in seen: continue
        seen.add(id(q))
        if q[1] == "ax":
            if q[2] not in allowed or inst(AX[q[2]], q[3]) != q[0]: return None
        elif q[1] == "mp":
            if q[3][0] != ("imp", q[2][0], q[0]): return None
            st += [q[2], q[3]]
        elif q[1] != "hyp" or q[0] not in hyps: return None
    return len(seen)                # the nodes cannot form a circle: tuples are built after their parts

# ---- building proofs
def ax(name, **s): return (inst(AX[name], s), "ax", name, s)
def mp(minor, major):
    if major[0][0] != "imp" or major[0][1] != minor[0]: raise ValueError("no detachment")
    return (major[0][2], "mp", minor, major)
def hyp(f): return (f, "hyp")
def app(p, qs):
    for q in qs: p = mp(q, p)
    return p
def S(a, b, c):
    """(a->(b->c)) -> ((a->b)->(a->c)) from I 2, I 3, I 4:  S = B (B (B W) C) (B B)"""
    ab, ac, bc = imp(a, b), imp(a, c), imp(b, c); aac, abc = imp(a, ac), imp(a, bc)
    BB = mp(ax("I4", A=a, B=b, C=c), ax("I4", A=a, B=bc, C=imp(ab, ac)))        # (a->bc)->(a->(ab->ac))
    C = ax("I3", A=a, B=ab, C=ac)                                               # ... ->(ab->(a->ac))
    BW = mp(ax("I2", A=a, B=c), ax("I4", A=ab, B=aac, C=ac))                    # ... ->(ab->ac)
    x, y, z = BB[0][2], C[0][2], BW[0][2]
    inner = mp(C, mp(BW, ax("I4", A=x, B=y, C=z)))
    return mp(BB, mp(inner, ax("I4", A=abc, B=x, C=z)))
def ded(h, p):
    """deduction theorem: from a proof p that may use the premise h, a proof of h -> p without it"""
    memo, uses = {}, {}
    def u(q):
        if id(q) not in uses: uses[id(q)] = q[0] == h if q[1] == "hyp" else q[1] == "mp" and (u(q[2]) | u(q[3]))
        return uses[id(q)]
    def go(q):
        if id(q) not in memo:
            if not u(q): r = mp(q, ax("I1", A=q[0], B=h))
            elif q[1] == "hyp": r = mp(ax("I1", A=h, B=h), ax("I2", A=h, B=h))
            elif not u(q[3]) and q[2][1] == "hyp": r = q[3]
            else: r = mp(go(q[2]), mp(go(q[3]), S(h, q[2][0], q[0])))
            memo[id(q)] = r
        return memo[id(q)]
    return go(p)
def lam(hs, p):
    for h in reversed(hs): p = ded(h, p)
    return p

# ---- the translation: a formula becomes a finite list of formulas in -> alone (read: all of them)
class Tr:
    def __init__(self, P): self.P = sorted(P); self.memo = {}
    def T(self, f):
        if f not in self.memo: self.memo[f] = self._T(f)
        return self.memo[f]
    def _T(self, f):
        k = f[0]
        if k == "var":
            assert f[1] in self.P; return [f]
        a = self.T(f[1])
        if k == "not": return [chain(a, ("var", FALSUM))]
        b = self.T(f[2])
        if k == "imp": return [chain(a, y) for y in b]
        if k == "and": return a + b
        if k == "iff": return [chain(a, y) for y in b] + [chain(b, x) for x in a]
        if k == "or": return [imp(chain(a, p), imp(chain(b, p), p)) for p in (("var", v) for v in self.P)]
    # the lemmas (a) -(d) of answer.md; X.. are formulas, lower case letters lists of proofs of T(X)
    def intro(self, X, fn):
        hs = self.T(X); return [lam(hs, q) for q in fn([hyp(h) for h in hs])]
    def elim(self, xy, x): return [app(q, x) for q in xy]
    def inj(self, X, Y, side, w):
        out = []
        for v in self.P:
            p = ("var", v); u1, u2 = chain(self.T(X), p), chain(self.T(Y), p)
            out.append(lam([u1, u2], app(hyp((u1, u2)[side]), w)))
        return out
    def cases(self, X, Y, Z, xz, yz, d):
        out = []
        for j, z in enumerate(self.T(Z)):
            cs, p = [], z
            while p[0] == "imp": cs.append(p[1]); p = p[2]
            c = [hyp(h) for h in cs]; dp = d[self.P.index(p[1])]
            bx = lam(self.T(X), app(app(xz[j], [hyp(h) for h in self.T(X)]), c))
            by = lam(self.T(Y), app(app(yz[j], [hyp(h) for h in self.T(Y)]), c))
            out.append(lam(cs, app(dp, [bx, by])))
        return out
    def axiom(self, name, s):
        """a list of proofs, from I alone, of the formulas of T(instance of the axiom)"""
        A, B, C = (s.get(x, ("var", x)) for x in "ABC"); E, L = self.elim, self.intro; AB = imp(A, B); BA = imp(B, A); AC = imp(A, C)
        n = lambda X: len(self.T(X)); no = lambda X: ("not", X)
        if name == "I1": return L(A, lambda a: L(B, lambda b: a))
        if name == "I2": return L(imp(A, AB), lambda f: L(A, lambda a: E(E(f, a), a)))
        if name == "I3": return L(imp(A, imp(B, C)), lambda f: L(B, lambda b: L(A, lambda a: E(E(f, a), b))))
        if name == "I4": return L(imp(B, C), lambda g: L(AB, lambda f: L(A, lambda a: E(g, E(f, a)))))
        if name == "II1": return L(("and", A, B), lambda d: d[:n(A)])
        if name == "II2": return L(("and", A, B), lambda d: d[n(A):])
        if name == "II3": return L(AB, lambda f: L(AC, lambda g: L(A, lambda a: E(f, a) + E(g, a))))
        if name == "III1": return L(A, lambda a: self.inj(A, B, 0, a))
        if name == "III2": return L(B, lambda b: self.inj(A, B, 1, b))
        if name == "III3": return L(BA, lambda f: L(imp(C, A), lambda g: L(("or", B, C), lambda d: self.cases(B, C, A, f, g, d))))
        if name == "IV1": return L(("iff", A, B), lambda d: d[:n(B)])
        if name == "IV2": return L(("iff", A, B), lambda d: d[n(B):])
        if name == "IV3": return L(AB, lambda f: L(BA, lambda g: f + g))
        if name == "V1": return L(AB, lambda f: L(no(B), lambda k: [lam(self.T(A), app(k[0], E(f, [hyp(h) for h in self.T(A)])))]))
        if name == "V2": return L(imp(A, no(A)), lambda f: [lam(self.T(A), app(app(f[0], [hyp(h) for h in self.T(A)]), [hyp(h) for h in self.T(A)]))])
        if name == "V2b": return L(A, lambda a: [lam(self.T(no(A)), app(hyp(self.T(no(A))[0]), a))])
        raise ValueError(name)
    def derivation(self, p):
        """a derivation from I - IV, V 1, V 2 -> list of derivations from I of the formulas T(conclusion)"""
        memo = {}
        def go(q):
            if id(q) not in memo:
                memo[id(q)] = self.axiom(q[2], q[3]) if q[1] == "ax" else self.elim(go(q[3]), go(q[2]))
            return memo[id(q)]
        return go(p)

def proof_vars(p):
    seen, out, st = set(), set(), [p]
    while st:
        q = st.pop()
        if id(q) in seen: continue
        seen.add(id(q)); out |= variables(q[0])
        if q[1] == "mp": st += [q[2], q[3]]
    return out
def axioms_used(p):
    seen, out, st = set(), set(), [p]
    while st:
        q = st.pop()
        if id(q) in seen: continue
        seen.add(id(q))
        if q[1] == "ax": out.add(q[2])
        if q[1] == "mp": st += [q[2], q[3]]
    return out
def reduce_to_I(p):
    """p: derivation of a pure -> formula; returns the derivation of the SAME formula from I alone"""
    P = proof_vars(p) | ({FALSUM} if axioms_used(p) & {"V1", "V2", "V2b"} else set())
    r = Tr(P).derivation(p); assert len(r) == 1 and r[0][0] == p[0]; return r[0]
