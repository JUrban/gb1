"""Condensed detachment: a theorem is only ever made from axioms by substitution (most general unifier) and detachment.
Formulas: ('v',name), ('n',f), ('i',f,g), ('o',f,g).  In mode 'PM' an arrow is expanded to ~f | g."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import logic
cnt = [0]
def conv(t, pm):
    k = t[0]
    if k == 'var': return ('v', t[1])
    if k == 'not': return ('n', conv(t[1], pm))
    if k == 'or': return ('o', conv(t[1], pm), conv(t[2], pm))
    if k == 'imp':
        a, b = conv(t[1], pm), conv(t[2], pm)
        return ('o', ('n', a), b) if pm else ('i', a, b)
    raise ValueError(t)
def fresh(f):
    m = {}
    def go(t):
        if t[0] == 'v':
            if t[1] not in m: cnt[0] += 1; m[t[1]] = ('v', f"_{cnt[0]}")
            return m[t[1]]
        return (t[0],) + tuple(go(x) for x in t[1:])
    return go(f)
def walk(t, s):
    while t[0] == 'v' and t[1] in s: t = s[t[1]]
    return t
def occurs(n, t, s):
    t = walk(t, s)
    return t[1] == n if t[0] == 'v' else any(occurs(n, x, s) for x in t[1:])
def unify(a, b, s):
    a, b = walk(a, s), walk(b, s)
    if a == b: return True
    if a[0] == 'v':
        if occurs(a[1], b, s): return False
        s[a[1]] = b; return True
    if b[0] == 'v': return unify(b, a, s)
    return a[0] == b[0] and all(unify(x, y, s) for x, y in zip(a[1:], b[1:]))
def app(t, s):
    t = walk(t, s)
    return t if t[0] == 'v' else (t[0],) + tuple(app(x, s) for x in t[1:])
class System:
    def __init__(self, axioms, pm=False):
        self.pm = pm
        self.ax = {n: (conv(logic.parse(f), pm), frozenset([n])) for n, f in axioms.items()}
    def imp(self, a, b): return ('o', ('n', a), b) if self.pm else ('i', a, b)
    def D(self, p, *qs):
        """detach the qs one after the other from p"""
        for q in qs:
            fp, fq = fresh(p[0]), fresh(q[0]); cnt[0] += 1; r = ('v', f"_{cnt[0]}"); s = {}
            if not unify(fp, self.imp(fq, r), s): raise ValueError("detachment impossible")
            p = (app(r, s), p[1] | q[1])
        return p
    def proves(self, th, goal):
        """is the goal (a string) a substitution instance of the theorem th?"""
        g = conv(logic.parse(goal), self.pm); m = {}
        def match(t, u):
            if t[0] == 'v': return m.setdefault(t[1], u) == u
            return t[0] == u[0] and all(match(x, y) for x, y in zip(t[1:], u[1:]))
        return match(th[0], g)
# proofs as lambda terms: strings are bound variables, theorems (tuples) constants, lists applications
class Lam:
    def __init__(self, x, b): self.x, self.b = x, b
def lam(xs, b):
    for x in reversed(xs.split()): b = Lam(x, b)
    return b
def build(sy, t, S, K, I):
    """bracket abstraction (the deduction theorem) with S, K, I, then the detachments"""
    def free(x, t):
        return t == x if isinstance(t, str) else any(free(x, u) for u in t) if isinstance(t, list) else False
    def elim(t):
        if isinstance(t, Lam): return ab(t.x, elim(t.b))
        if isinstance(t, list): return [elim(u) for u in t]
        return t
    def ab(x, t):
        if t == x and isinstance(t, str): return I
        if not free(x, t): return [K, t]
        if len(t) == 2 and t[1] == x and not free(x, t[0]): return t[0]
        return [S, ab(x, t[0] if len(t) == 2 else t[:-1]), ab(x, t[-1])]
    def run(t): return sy.D(*[run(u) for u in t]) if isinstance(t, list) else t
    return run(elim(t))
