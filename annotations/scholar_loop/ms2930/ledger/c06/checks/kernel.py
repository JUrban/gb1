"""Derivations by substitution and detachment, checked by machine.
A proof term is an application tree over named formulas (axioms, lemmas proved before); `f a` is one detachment, the
substitutions are found by unification (condensed detachment).  `\\x y. t` is a derivation from premises x, y; it is
compiled into K = A->(B->A) and S = (A->(B->C))->((A->B)->(A->C)) (deduction theorem) before it is checked, and is
therefore only allowed in a System in which K and S have been proved."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from logic import parse, show, instance_of
sys.setrecursionlimit(100000)
_n = [0]
def fresh():
    _n[0] += 1; return ("var", _n[0])
def walk(t, s):
    while t[0] == "var" and t[1] in s: t = s[t[1]]
    return t
def occ(v, t, s):
    t = walk(t, s)
    return t[1] == v if t[0] == "var" else any(occ(v, x, s) for x in t[1:])
def unify(a, b, s):
    st = [(a, b)]
    while st:
        a, b = st.pop(); a = walk(a, s); b = walk(b, s)
        if a == b: continue
        if a[0] == "var":
            if occ(a[1], b, s): return False
            s[a[1]] = b
        elif b[0] == "var": st.append((b, a))
        elif a[0] != b[0]: return False
        else: st += list(zip(a[1:], b[1:]))
    return True
def res(t, s):
    t = walk(t, s)
    return t if t[0] == "var" else (t[0],) + tuple(res(x, s) for x in t[1:])
def rename(t, m):
    if t[0] == "var":
        if t[1] not in m: m[t[1]] = fresh()
        return m[t[1]]
    return (t[0],) + tuple(rename(x, m) for x in t[1:])
def pretty(t):
    m = {}
    def go(t):
        if t[0] == "var": return ("var", m.setdefault(t[1], "P%d" % (len(m) + 1)))
        return (t[0],) + tuple(go(x) for x in t[1:])
    return show(go(t))
def pt(src):
    toks = re.findall(r"[\\().]|[A-Za-z][A-Za-z0-9_']*", src); p = [0]
    def expr():
        if p[0] < len(toks) and toks[p[0]] == "\\":
            p[0] += 1; vs = []
            while toks[p[0]] != ".": vs.append(toks[p[0]]); p[0] += 1
            p[0] += 1; b = expr()
            for v in reversed(vs): b = ("lam", v, b)
            return b
        f = None
        while p[0] < len(toks) and toks[p[0]] != ")":
            if toks[p[0]] == "(": p[0] += 1; a = expr(); assert toks[p[0]] == ")"; p[0] += 1
            elif toks[p[0]] == "\\": a = expr()
            else: a = toks[p[0]]; p[0] += 1
            f = a if f is None else ("@", f, a)
        return f
    t = expr(); assert p[0] == len(toks); return t
def free(v, t):
    return t == v if isinstance(t, str) else free(v, t[1]) or free(v, t[2])
def comp(t):
    if isinstance(t, str): return t
    if t[0] == "@": return ("@", comp(t[1]), comp(t[2]))
    return abst(t[1], comp(t[2]))
def abst(v, t):
    if t == v: return ("@", ("@", "S", "K"), "K")
    if not free(v, t): return ("@", "K", t)
    if t[2] == v and not free(v, t[1]): return t[1]
    return ("@", ("@", "S", abst(v, t[1])), abst(v, t[2]))
def haslam(t):
    return not isinstance(t, str) and (t[0] == "lam" or haslam(t[1]) or haslam(t[2]))
class System:
    def __init__(self, **ax):
        self.th = {k: parse(v) for k, v in ax.items()}; self.steps = 0
    def principal(self, src):
        t = pt(src)
        if haslam(t):
            assert "K" in self.th and "S" in self.th, "no deduction theorem yet"
            t = comp(t)
        s = {}
        def go(t):
            if isinstance(t, str): return rename(self.th[t], {})
            f = go(t[1]); a = go(t[2]); r = fresh(); self.steps += 1
            if not unify(f, ("imp", a, r), s): raise ValueError("detachment impossible in " + src)
            return r
        return res(go(t), s)
    def prove(self, name, formula, src):
        """derive `formula` (sign for sign an instance of what src yields) and keep it as a lemma"""
        g = self.principal(src)
        if instance_of(parse(formula), g) is None:
            raise ValueError("%s: got %s, wanted %s" % (name, pretty(g), formula))
        self.th[name] = parse(formula); return True
