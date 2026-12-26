"""Kernel: theorems are made only by axiom, substitution, detachment.  replay() re-checks a finished proof with separate code."""
import itertools, sys
sys.setrecursionlimit(100000)
# formulas: str (letter) | ('not',x) | ('imp',x,y) | ('or',x,y) | ('nand',x,y)
def sub(f, m, memo=None):
    if isinstance(f, str): return m.get(f, f)
    return (f[0],) + tuple(sub(x, m) for x in f[1:])
class Thm:
    __slots__ = ("f", "how")
    def __init__(s, f, how): s.f = f; s.how = how
class System:
    """mode 'imp': X, X->Y / Y.  mode 'or': the same with X->Y written ~X v Y.  mode 'nand': X, X/(Y/Z) / Z."""
    def __init__(s, name, mode, axioms):
        s.name, s.mode, s.axioms = name, mode, dict(axioms); s.lem = {}
    def neg(s, a): return ('nand', a, a) if s.mode == 'nand' else ('not', a)
    def imp(s, a, b):
        return {'imp': lambda: ('imp', a, b), 'or': lambda: ('or', ('not', a), b), 'nand': lambda: ('nand', a, ('nand', b, b))}[s.mode]()
    def split(s, f):
        if s.mode == 'imp': assert f[0] == 'imp'; return f[1], f[2]
        if s.mode == 'or': assert f[0] == 'or' and f[1][0] == 'not'; return f[1][1], f[2]
        assert f[0] == 'nand' and f[2][0] == 'nand'; return f[1], f[2][2]
    def ax(s, n, **m):
        return s.inst(Thm(s.axioms[n], ('ax', n)), **m)
    def inst(s, t, **m):
        return Thm(sub(t.f, m), ('sub', t, m)) if m else t
    def mp(s, major, minor):
        a, b = s.split(major.f)
        assert a == minor.f, ("detachment", a, minor.f)
        return Thm(b, ('mp', major, minor))
    def L(s, n, **m):
        return s.inst(s.lem[n], **m)
def value(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == 'not': return not value(f[1], v)
    a, b = value(f[1], v), value(f[2], v)
    return {'imp': (not a) or b, 'or': a or b, 'nand': not (a and b)}[f[0]]
def letters(f): return {f} if isinstance(f, str) else set().union(*(letters(x) for x in f[1:]))
def taut(f):
    ls = sorted(letters(f)); return all(value(f, dict(zip(ls, r))) for r in itertools.product((True, False), repeat=len(ls)))
def text(f):
    if isinstance(f, str): return f
    if f[0] == 'not': return "~" + text(f[1])
    return "(" + text(f[1]) + {'imp': "->", 'or': " v ", 'nand': "/"}[f[0]] + text(f[2]) + ")"
def replay(t, mode, axioms):
    """Write the proof out as numbered lines; decide each by the rules alone.  Returns number of lines; raises on error."""
    order, num, stack = [], {}, [(t, False)]
    while stack:
        x, done = stack.pop()
        if id(x) in num: continue
        if done: num[id(x)] = len(order); order.append(x); continue
        stack.append((x, True))
        stack += [(y, False) for y in x.how[1:] if isinstance(y, Thm)]
    forms = []
    for x in order:
        k = x.how[0]
        if k == 'ax': ok = x.f == axioms[x.how[1]]
        elif k == 'sub': ok = x.f == sub(forms[num[id(x.how[1])]], x.how[2])
        elif k == 'mp':
            M, m = forms[num[id(x.how[1])]], forms[num[id(x.how[2])]]
            if mode == 'imp': ok = M == ('imp', m, x.f)
            elif mode == 'or': ok = M == ('or', ('not', m), x.f)
            else: ok = M[0] == 'nand' and M[1] == m and M[2][0] == 'nand' and M[2][2] == x.f
        else: ok = False
        if not ok: raise ValueError(f"line {len(forms)+1} does not follow")
        forms.append(x.f)
    return len(forms)
