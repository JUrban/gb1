"""A small proof checker: natural deduction for arithmetic with set letters.  Every Thm is made by a rule below.
terms: 'x' | ('0',) | ('S',t) | ('+',a,b) | ('*',a,b) | ('b',i) (bound)
formulas: ('=',a,b) ('<',a,b) ('le',a,b) ('P',name,*args) ('F',) ('->',A,B) ('&',A,B) ('|',A,B) ('all',A) ('ex',A)
STAGE 0: terms are compared letter by letter.  STAGE 1 (after enable_ring): by their polynomial normal form.
STAGE 2 (after enable_cancel): common summands are also dropped on both sides of = and <."""
from collections import Counter
STAGE = 0
class Bad(Exception): pass
def need(c, m):
    if not c: raise Bad(m)
Z = ('0',); F = ('F',)
def S(t): return ('S', t)
def add(a, b): return ('+', a, b)
def mul(a, b): return ('*', a, b)
def eq(a, b): return ('=', a, b)
def lt(a, b): return ('<', a, b)
def le(a, b): return ('le', a, b)
def P(n, *a): return ('P', n) + a
def Imp(*a):
    r = a[-1]
    for x in reversed(a[:-1]): r = ('->', x, r)
    return r
def Not(a): return ('->', a, F)
def And(*a):
    r = a[-1]
    for x in reversed(a[:-1]): r = ('&', x, r)
    return r
def Or(*a):
    r = a[-1]
    for x in reversed(a[:-1]): r = ('|', x, r)
    return r
def Iff(a, b): return ('&', Imp(a, b), Imp(b, a))
def walk(f, t, d=0):
    if isinstance(t, str) or t[0] == 'b': return f(t, d)
    if t[0] in ('all', 'ex'): return (t[0], walk(f, t[1], d + 1))
    k = 2 if t[0] == 'P' else 1
    return t[:k] + tuple(walk(f, x, d) for x in t[k:])
def bind(x, A): return walk(lambda v, d: ('b', d) if v == x else v, A)
def opn(A, t): return walk(lambda v, d: t if v == ('b', d) else v, A)
def sub(A, x, t): return walk(lambda v, d: t if v == x else v, A)
def fv(A):
    s = set(); walk(lambda v, d: (s.add(v) if isinstance(v, str) else None, v)[1], A); return s
def All(xs, A):
    for x in reversed(xs.split()): A = ('all', bind(x, A))
    return A
def Ex(xs, A):
    for x in reversed(xs.split()): A = ('ex', bind(x, A))
    return A
# ---- normal forms
def poly(t):
    if isinstance(t, str) or t[0] == 'b': return Counter({(t,): 1})
    if t == Z: return Counter()
    if t[0] == 'S': return poly(t[1]) + Counter({(): 1})
    a, b = poly(t[1]), poly(t[2])
    if t[0] == '+': return a + b
    r = Counter()
    for m, i in a.items():
        for n, j in b.items(): r[tuple(sorted(m + n, key=str))] += i * j
    return r
def fz(p): return tuple(sorted(p.items(), key=str))
def norm(A):
    h = A[0]
    if h in ('->', '&', '|'): return (h, norm(A[1]), norm(A[2]))
    if h in ('all', 'ex'): return (h, norm(A[1]))
    if h == 'F': return A
    if STAGE == 0: return A
    if h == 'P': return A[:2] + tuple(fz(poly(t)) for t in A[2:])
    a, b = poly(A[1]), poly(A[2])
    if h == 'le': return (h, fz(a), fz(b))
    if STAGE == 2:
        a, b = a - b, b - a
        if h == '=':
            if not a and not b: return ('->', F, F)
            if (not a and b[()]) or (not b and a[()]): return F
        else:
            if not b: return F
            if not a and b[()]: return ('->', F, F)
    a, b = fz(a), fz(b)
    if h == '=':
        if a == b: return ('->', F, F)
        a, b = sorted((a, b), key=str)
    return (h, a, b)
# ---- theorems
_key = object()
class Thm:
    count = 0
    def __init__(s, k, H, c):
        need(k is _key, "only rules make theorems"); s.H = frozenset(H); s.c = c; Thm.count += 1
def T(H, c): return Thm(_key, H, c)
AXIOMS = {}
def axiom(n, A): need(not fv(A), "closed"); AXIOMS[n] = A; return T((), A)
def hyp(A): return T((A,), A)
def disch(A, t): return T(t.H - {A}, Imp(A, t.c))
def gen(x, t):
    need(all(x not in fv(h) for h in t.H), "variable in a hypothesis"); return T(t.H, All(x, t.c))
def inst(t, *ts):
    for u in ts:
        need(t.c[0] == 'all', "not general"); t = T(t.H, opn(t.c[1], u))
    return t
def exI(goal, u, t):
    need(goal[0] == 'ex' and opn(goal[1], u) == t.c, "witness"); return T(t.H, goal)
def exE(e, x, t):
    need(e.c[0] == 'ex', "not existential"); b = opn(e.c[1], x); r = t.H - {b}
    need(x not in fv(t.c) and x not in fv(e.c) and all(x not in fv(h) for h in r), "variable not free to choose")
    return T(e.H | r, t.c)
def induct(x, A, base, step):
    """base: A(0); step: A(Sx), perhaps from A(x)"""
    need(base.c == sub(A, x, Z), "base"); need(step.c == sub(A, x, S(x)), "step"); r = step.H - {A}
    need(all(x not in fv(h) for h in r), "variable in a hypothesis"); return T(base.H | r, All(x, A))
def taut(goal, *ths):
    """goal follows from the conclusions of ths by truth tables, equal normal forms being one atom"""
    fs = [norm(t.c) for t in ths] + [norm(goal)]; at = []
    def col(A):
        if A[0] in ('->', '&', '|'): col(A[1]); col(A[2])
        elif A != F and A not in at: at.append(A)
    for A in fs: col(A)
    n = len(at); need(n <= 18, "too many atoms"); full = (1 << (1 << n)) - 1; val = {}
    for i, A in enumerate(at):
        b = 1 << i; p = ((1 << b) - 1) << b; w = 2 * b
        while w < (1 << n): p |= p << w; w *= 2
        val[A] = p
    def ev(A):
        if A == F: return 0
        if A[0] == '->': return (full ^ ev(A[1])) | ev(A[2])
        if A[0] == '&': return ev(A[1]) & ev(A[2])
        if A[0] == '|': return ev(A[1]) | ev(A[2])
        return val[A]
    m = full
    for A in fs[:-1]: m &= ev(A)
    need(m & ~ev(fs[-1]) & full == 0, "not a consequence")
    return T(frozenset().union(*[t.H for t in ths]), goal)
def cc(goal, *ths):
    """goal (an equation) follows from the equations ths by the laws of equality (congruence closure)"""
    need(goal[0] == '=' and all(t.c[0] == '=' for t in ths), "equations"); par = {}
    def reg(t):
        if t not in par:
            par[t] = t
            if not isinstance(t, str): [reg(x) for x in t[1:] if t[0] != 'b']
    for A in [goal] + [t.c for t in ths]: reg(A[1]); reg(A[2])
    def f(t):
        while par[t] != t: t = par[t]
        return t
    for t in ths: par[f(t.c[1])] = f(t.c[2])
    ch = True
    while ch:
        ch = False; sig = {}
        for t in list(par):
            if isinstance(t, str) or t[0] == 'b': continue
            k = (t[0],) + tuple(f(x) for x in t[1:])
            if k in sig and f(sig[k]) != f(t): par[f(t)] = f(sig[k]); ch = True
            sig.setdefault(k, t)
    need(f(goal[1]) == f(goal[2]), "equation does not follow")
    return T(frozenset().union(*[t.H for t in ths]), goal)
def _have(ths, want):
    got = {t.c for t in ths if not t.H}; need(set(want) <= got, "law missing")
RING = [All('a', eq(add('a', Z), 'a')), All('a n', eq(add('a', S('n')), S(add('a', 'n')))),
        All('a', eq(mul('a', Z), Z)), All('a n', eq(mul('a', S('n')), add(mul('a', 'n'), 'a'))),
        All('a b', eq(add('a', 'b'), add('b', 'a'))), All('a b c', eq(add(add('a', 'b'), 'c'), add('a', add('b', 'c')))),
        All('a b', eq(mul('a', 'b'), mul('b', 'a'))), All('a b c', eq(mul(mul('a', 'b'), 'c'), mul('a', mul('b', 'c')))),
        All('a b c', eq(mul('a', add('b', 'c')), add(mul('a', 'b'), mul('a', 'c'))))]
CANCEL = [All('a b c', Iff(eq(add('a', 'c'), add('b', 'c')), eq('a', 'b'))),
          All('a b c', Iff(lt(add('a', 'c'), add('b', 'c')), lt('a', 'b'))),
          All('a', Not(eq(S('a'), Z))), All('a', lt(Z, S('a'))), All('a', Not(lt('a', Z)))]
def enable_ring(ths):
    global STAGE; _have(ths, RING); STAGE = max(STAGE, 1)
def enable_cancel(ths):
    global STAGE; need(STAGE >= 1, "ring first"); _have(ths, CANCEL); STAGE = 2
# ---- conveniences built from the rules
def ring(a, b): return taut(eq(a, b))
def show_all(vs, hs, fn):
    t = fn(*[hyp(h) for h in hs])
    for h in reversed(hs): t = disch(h, t)
    for v in reversed(vs.split()): t = gen(v, t)
    return t
def choose(e, vs, fn):
    vs = vs.split() if isinstance(vs, str) else vs
    h = hyp(opn(e.c[1], vs[0]))
    return exE(e, vs[0], fn(h) if len(vs) == 1 else choose(h, vs[1:], fn))
def wit(goal, us, *ths):
    if not us: return taut(goal, *ths)
    return exI(goal, us[0], wit(opn(goal[1], us[0]), us[1:], *ths))
def cases(goal, A, B, t, f1, f2):
    """t gives A or B"""
    return taut(goal, t, disch(A, f1(hyp(A))), disch(B, f2(hyp(B))))
