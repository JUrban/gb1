"""Checks for R208. Terms and formulas are tuples; bounded exhaustive enumeration."""
import itertools as it

VARS = 'abcd'
a, b, c, d = [('v', x) for x in VARS]
Z0, Z1, Z2 = ('k', '0'), ('k', '1'), ('k', '2')
def s(t): return ('s', t)          # stroke
def phi(t): return ('phi', t)      # function sign
def dl(t): return ('delta', t)
def eq(x, y): return ('=', x, y)
def A(*t): return ('A',) + t
def Zf(t): return ('Z', t)
def imp(p, q): return ('->', p, q)

def terms(depth):
    T = [a, b, c, d, Z0, Z1, Z2]
    for _ in range(depth):
        T = list(dict.fromkeys(T + [f(t) for f in (s, phi, dl) for t in T]))
    return T

def sub(e, m):
    """simultaneous replacement of variables"""
    if e[0] == 'v': return m.get(e[1], e)
    if e[0] == 'k': return e
    return (e[0],) + tuple(sub(x, m) for x in e[1:])

def fv(e):
    if e[0] == 'v': return {e[1]}
    if e[0] == 'k': return set()
    if e[0] == 'eps': return fv(e[2]) - {e[1]}
    return set().union(*map(fv, e[1:]))

def wide(t):
    return t[0] in ('v', 'k') or (t[0] in ('s', 'phi', 'delta') and wide(t[1]))

def narrow(t):
    """strokes on basic signs and their stroked forms only; function places filled by functionals"""
    if t[0] in ('v', 'k'): return True
    if t[0] == 's':
        u = t[1]
        while u[0] == 's': u = u[1]
        return u[0] in ('v', 'k')
    return t[0] in ('phi', 'delta') and narrow(t[1])

def formula(F, term=wide):
    if F[0] in ('=', 'A', 'Z'): return all(term(x) for x in F[1:])
    return F[0] in ('not', '->', 'and', 'or') and all(formula(x, term) for x in F[1:])

T1, T2 = terms(1), terms(2)
P = [eq(x, y) for x in T1 for y in T1] + [A(x) for x in T2] + [Zf(x) for x in T2]
SM = [eq(a, a), eq(a, b), eq(s(a), Z0), Zf(a), A(phi(a))]
FS = P + [('not', p) for p in SM] + [(o, p, q) for o in ('->', 'and', 'or') for p in SM for q in SM]

out = []
def check(name, ok, txt):
    out.append(ok)
    print(name, 'PASS' if ok else 'FAIL', txt)

check('K01', all(wide(sub(t, {'a': u})) for t in T2 for u in T2),
      'wider functionals closed under a := functional (%d pairs)' % (len(T2) ** 2))
check('K02', all(formula(sub(F, {'a': u})) for F in FS for u in T1),
      'formulas stay formulas under a := functional (%d pairs)' % (len(FS) * len(T1)))
w = sub(s(a), {'a': phi(b)})
check('K03', narrow(s(a)) and narrow(phi(b)) and not narrow(w) and wide(w) and all(wide(t) for t in T2 if narrow(t)),
      "narrow concept not closed: a' with a := phi(b); narrow is included in wider")
ex = ('eps', 'a', eq(a, Z0))
check('K04', fv(ex) == set() and fv(eq(a, Z0)) == {'a'}, 'a not free in eps_a(a=0), free in a=0')
NF = [F for F in FS if 'c' not in fv(F)]
check('K05', all(sub(sub(F, {'a': c}), {'c': u}) == sub(F, {'a': u}) for F in NF for u in T1),
      'other nominal variable c not in F gives the same result (%d pairs)' % (len(NF) * len(T1)))
F = eq(a, c)
check('K06', sub(sub(F, {'a': c}), {'c': Z0}) != sub(F, {'a': Z0}), 'the proviso is needed: F is a=c')

def fill(H, G, x='a'):
    """put G (nominal variable x) for every A t of H; the rest of H is untouched"""
    if H[0] == 'A': return sub(G, {x: H[1]})
    if H[0] in ('=', 'Z'): return H
    return (H[0],) + tuple(fill(y, G, x) for y in H[1:])

def two_step(H, G):
    if H[0] == 'A':
        first = sub(G, {'a': a})            # G put for Aa
        return sub(first, {'a': H[1]})      # then a := the functional, inside the inserted formula
    if H[0] in ('=', 'Z'): return H
    return (H[0],) + tuple(two_step(y, G) for y in H[1:])

hosts = [imp(A(x), imp(A(y), eq(a, b))) for x in T1[:14] for y in T1[:14]]
gs = [G for G in SM + [eq(a, Z0), imp(eq(a, b), Zf(a))] if G[0] != 'A']
check('K07', all(two_step(H, G) == fill(H, G) and formula(fill(H, G)) for H in hosts for G in gs),
      'two steps at each place = direct insertion (%d cases)' % (len(hosts) * len(gs)))
H = imp(A(Z0), eq(a, Z0))
G = eq(a, a)
check('K08', fill(H, G) == imp(eq(Z0, Z0), eq(a, Z0)) and sub(fill(imp(A(a), eq(a, Z0)), G), {'a': Z0}) != fill(H, G),
      'second step applied to the whole formula gives another result')
F = eq(a, b)
u, v = b, Z0
seq = sub(sub(F, {'a': u}), {'b': v})
direct = sub(F, {'a': u, 'b': v})
check('K09', seq == eq(Z0, Z0) and direct == eq(b, Z0),
      'two places A(a,b): one after the other differs from at once')
two = [eq(a, b), eq(s(a), b), imp(Zf(b), eq(a, a))]
check('K10', all(sub(sub(G, {'a': c, 'b': d}), {'c': x, 'd': y}) == sub(G, {'a': x, 'b': y})
                 for G in two for x in T1 for y in T1),
      'two places through fresh c,d = direct (%d cases)' % (len(two) * len(T1) ** 2))

def true(F):
    if F[0] == '=':
        def val(t): return int(t[1]) if t[0] == 'k' else val(t[1]) + 1
        return val(F[1]) == val(F[2])
    return (not true(F[1])) or true(F[2])
good, bad = eq(Z0, Z0), eq(Z0, Z1)
check('K11', all(true(imp(G, G)) for G in (good, bad)) and not true(imp(good, bad)),
      'A0->A0: one formula for both places stays correct, two different ones need not')
print(sum(out), 'of', len(out), 'pass')
