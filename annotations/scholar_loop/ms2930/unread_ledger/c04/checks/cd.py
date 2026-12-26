"""Condensed detachment for formulas as tuples: ('i',a,b) implication, ('n',a) negation, ('o',a,b) or, strings = variables.
Every use of D(major, minor) is one detachment after the most general substitution; the results are principal."""
import itertools
_c = itertools.count()
def ren(t, m=None):
    m = {} if m is None else m
    if isinstance(t, str):
        return m.setdefault(t, f"v{next(_c)}")
    return (t[0],) + tuple(ren(x, m) for x in t[1:])
def walk(t, s):
    while isinstance(t, str) and t in s: t = s[t]
    return t
def occ(v, t, s):
    t = walk(t, s)
    return t == v if isinstance(t, str) else any(occ(v, x, s) for x in t[1:])
def unify(a, b, s):
    a, b = walk(a, s), walk(b, s)
    if a == b: return True
    if isinstance(a, str):
        if occ(a, b, s): return False
        s[a] = b; return True
    if isinstance(b, str): return unify(b, a, s)
    return a[0] == b[0] and len(a) == len(b) and all(unify(x, y, s) for x, y in zip(a[1:], b[1:]))
def app(t, s):
    t = walk(t, s)
    return t if isinstance(t, str) else (t[0],) + tuple(app(x, s) for x in t[1:])
def canon(t):
    m = {}
    def g(t):
        return m.setdefault(t, f"x{len(m)}") if isinstance(t, str) else (t[0],) + tuple(g(x) for x in t[1:])
    return g(t)
def D(maj, mino):
    maj, mino = ren(maj), ren(mino)
    if isinstance(maj, str): return None
    if maj[0] == 'i': p, q = maj[1], maj[2]
    elif maj[0] == 'o' and not isinstance(maj[1], str) and maj[1][0] == 'n': p, q = maj[1][1], maj[2]
    else: return None
    s = {}
    return canon(app(q, s)) if unify(p, mino, s) else None
def covers(general, t):
    """t is a substitution instance of general"""
    m = {}
    def g(a, b):
        if isinstance(a, str): return m.setdefault(a, b) == b
        return not isinstance(b, str) and a[0] == b[0] and all(g(x, y) for x, y in zip(a[1:], b[1:]))
    return general is not None and g(general, t)
I = lambda a, b: ('i', a, b)
N = lambda a: ('n', a)
O = lambda a, b: ('o', a, b)
A, B, C, P, Q, R, T, U = "ABCPQRTU"
AX_K = I(A, I(B, A))
AX_S = I(I(A, I(B, C)), I(I(A, B), I(A, C)))
AX_C = I(I(A, I(B, C)), I(B, I(A, C)))
CON = I(I(A, B), I(N(B), N(A)))
DNI, DNE = I(A, N(N(A))), I(N(N(A)), A)
REV = I(I(N(B), N(A)), I(A, B))
SYL = I(I(A, B), I(I(B, C), I(A, C)))
L2, L3 = I(A, I(N(A), B)), I(I(N(A), A), A)
# lambda terms: strings are variables, ('L', x, body), ('@', f, a), ('c', formula) a proved formula
def ap(f, *xs):
    for x in xs: f = ('@', f, x)
    return f
def lam(x, b): return ('L', x, b)
def prove(term, k=AX_K, s=AX_S):
    """eliminate the lambdas with k and s only, then detach: returns the principal formula"""
    K, S = ('c', k), ('c', s)
    def free(x, t):
        return t == x if isinstance(t, str) else t[0] == '@' and (free(x, t[1]) or free(x, t[2]))
    def absr(x, t):
        if not free(x, t): return ap(K, t)
        if t == x: return ap(S, K, K)
        if t[2] == x and not free(x, t[1]): return t[1]
        return ap(S, absr(x, t[1]), absr(x, t[2]))
    def comp(t):
        if isinstance(t, str) or t[0] == 'c': return t
        return absr(t[1], comp(t[2])) if t[0] == 'L' else ('@', comp(t[1]), comp(t[2]))
    n = [0]
    def ev(t):
        if t[0] == 'c': return t[1]
        a, b = ev(t[1]), ev(t[2]); n[0] += 1
        r = D(a, b)
        if r is None: raise ValueError("detachment fails")
        return r
    r = ev(comp(term)); prove.steps = n[0]
    return r
