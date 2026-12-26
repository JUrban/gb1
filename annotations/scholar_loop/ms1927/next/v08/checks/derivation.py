"""Builds the derivation.  The search for equality instances here is not trusted; kernel.check replays every line.
Run once; it writes proof.txt, which run_all.py replays.  """
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel import *
import time
P = []; NAME = {}; T0 = time.time(); VERB = '-v' in sys.argv
def add(F, r):
    for i, (G, _) in enumerate(P):
        if G == F: return i
    P.append((F, r)); return len(P) - 1
def ax(k, **m): return add(sub(AXIOMS[k], m), ('ax', k, tuple(m.items())))
def ep(k, body, s):
    e = eps(body)
    return add(imp(inst(body, s), inst(body, e) if k == 1 else eq(D(e, s), O)), ('eps', k, body, s))
def use(nm, **m): return add(sub(P[NAME[nm]][0], m), ('sub', NAME[nm], tuple(m.items())))
def full(x, a, b):
    if x == a: return b
    return (x[0],) + tuple(full(y, a, b) if isinstance(y, tuple) else y for y in x[1:])
def size(x): return 1 + sum(size(y) for y in x[1:] if isinstance(y, tuple))
def step(nm, F, *cites, rounds=2):
    prem = [P[j][0] for j in cites]; eqs = []
    pool = {}
    for G in prem + [F]: atoms_of(G, pool)
    for r in range(rounds + 1):
        if follows(prem + [E for E, _ in eqs], F): break
        if r == rounds: raise SystemExit(f'step {nm} not found ({len(eqs)} equality instances)')
        E0 = [q for q in pool if q[0] == '=' and q[1] != q[2]]; big = max(map(size, pool)) + 3
        for q in E0:
            _, x, y = q
            for E in [(eq(x, x), ('ax', 'refl', (('a', x),))), (imp(q, imp(eq(x, x), eq(y, x))), ('eq',))]: eqs.append(E)
            pool[eq(y, x)] = pool[eq(x, x)] = 1
        for q in E0:
            for x, y in ((q[1], q[2]), (q[2], q[1])):
                for A in list(pool):
                    B = full(A, x, y)
                    if B != A and size(B) <= big:
                        eqs.append((imp(eq(x, y), imp(A, B)), ('eq',)))
                        eqs.append((imp(eq(y, x), imp(B, A)), ('eq',))); pool[B] = 1
        eqs = list(dict.fromkeys(eqs))
    k = max(1, len(eqs) // 2)                    # keep only the instances that are needed
    while eqs:
        i = 0
        while i < len(eqs):
            rest = eqs[:i] + eqs[i + k:]
            if follows(prem + [E for E, _ in rest], F): eqs = rest
            else: i += k
        if k == 1: break
        k //= 2
    js = list(cites) + [add(E, r) for E, r in eqs]
    if VERB: print(nm, len(js), round(time.time() - T0, 1), flush=True)
    NAME[nm] = add(F, ('tau', tuple(js))); return NAME[nm]

x, y, z, m = V('x'), V('y'), V('z'), V('m')
def build():
    # cases
    step('C1', imp(ne(n, O), eq(C(n, a, b), a)), ax('added', a=n), ax('cS', n=p(n)))
    step('C0', imp(eq(n, O), eq(C(n, a, b), b)), ax('c0'))
    # t
    inner = C(D(S(S(n)), S(n)), ONE, O)
    step('T1', imp(ne(t(S(n)), O), ne(t(n), O)), ax('tS'), use('C0', n=t(n), a=inner, b=O))
    step('T2', imp(ne(t(S(n)), O), ne(D(S(S(n)), S(n)), O)), ax('tS'), use('T1', n=n), use('C1', n=t(n), a=inner, b=O),
         use('C0', n=D(S(S(n)), S(n)), a=ONE, b=O))
    step('T3', imp(an(ne(t(n), O), ne(D(S(S(n)), S(n)), O)), ne(t(S(n)), O)), ax('tS'), ax('zero', a=O),
         use('C1', n=t(n), a=inner, b=O), use('C1', n=D(S(S(n)), S(n)), a=ONE, b=O))
    step('T4', ne(D(ONE, O), O), ax('D0', a=ONE), ax('zero', a=O))
    step('T5', ne(t(O), O), ax('t0'), ax('zero', a=O))
    step('T6', imp(ne(t(n), O), ne(D(S(n), n), O)), use('T4'), use('T2', n=p(n)), ax('added', a=n))
    # Lemma 1: t(x) /= 0 -> t(x') /= 0
    u = S(x); w = S(u); B = ('b', 0)
    body = an(ne(D(u, B), O), ne(D(w, B), S(D(u, B))), ne(t(B), O)); e = eps(body); k = p(e)
    bad = an(ne(t(x), O), eq(D(w, u), O))
    step('A1', imp(bad, inst(body, x)), use('T6', n=x), ax('DS', a=w, b=x), ax('pS', a=D(u, x)))
    step('A2', imp(bad, inst(body, e)), use('A1'), ep(1, body, x))
    step('E1', imp(eq(b, O), eq(D(a, b), a)), ax('D0'))
    step('E2', imp(an(eq(x, y), eq(z, S(y))), eq(z, S(x))))
    step('A3', imp(inst(body, e), ne(e, O)), use('E1', a=w, b=e), use('E1', a=u, b=e), use('E2', x=D(u, e), y=u, z=D(w, e)), rounds=0)
    step('A4', imp(inst(body, e), eq(e, S(k))), use('A3'), ax('added', a=e))
    step('A5', imp(inst(body, e), inst(body, S(k))), use('A4'))
    step('A6', imp(ne(D(u, S(k)), O), ne(D(u, k), O)), ax('DS', a=u, b=k), ax('p0'))
    step('A7', imp(an(ne(D(u, k), O), eq(D(w, k), S(D(u, k)))), eq(D(w, S(k)), D(u, k))), ax('DS', a=w, b=k), ax('pS', a=D(u, k)))
    step('A8', imp(ne(D(u, k), O), eq(D(u, k), S(D(u, S(k))))), ax('DS', a=u, b=k), ax('added', a=D(u, k)))
    step('A9', imp(inst(body, S(k)), inst(body, k)), use('A6'), use('A7'), use('A8'), use('T1', n=k))
    step('A10', imp(inst(body, e), eq(D(S(k), k), O)), use('A4'), use('A5'), use('A9'), ep(2, body, k))
    step('A11', no(bad), use('A2'), use('A5'), use('A9'), use('A10'), use('T6', n=k))
    step('LEMMA1', imp(ne(t(x), O), ne(t(S(x)), O)), use('A11'), use('T3', n=x))
    # f counts with b and never leaves the good numbers
    step('F1', ne(t(f(O)), O), ax('f0'), use('T5'))
    step('F2', ne(t(f(S(n))), O), ax('fS'), use('T5'), use('C1', n=t(S(f(n))), a=S(f(n)), b=O),
         use('C0', n=t(S(f(n))), a=S(f(n)), b=O))
    step('F3', ne(t(f(n)), O), use('F1'), use('F2', n=p(n)), ax('added', a=n))
    step('F4', eq(f(S(n)), S(f(n))), ax('fS'), use('F3'), use('LEMMA1', x=f(n)), use('C1', n=t(S(f(n))), a=S(f(n)), b=O))
    # Lemma 2: t(b) /= 0 for every b
    def Q(y, c): return an(eq(y, f(c)), eq(t(c), O))
    inn = lambda y: eps(Q(y, B))
    body2 = Q(B, eps(Q(('b', 1), B)))            # "y is f(c) for some c with t(c) = 0"
    mm = eps(body2); c = inn(mm); q = p(c)
    assert inst(body2, mm) == Q(mm, c)
    step('B0', imp(eq(t(b), O), Q(f(b), b)), ax('refl', a=f(b)))
    step('B1', imp(eq(t(b), O), inst(body2, f(b))), use('B0'), ep(1, Q(f(b), B), b))
    step('B2', imp(eq(t(b), O), inst(body2, mm)), use('B1'), ep(1, body2, f(b)))
    step('B3', imp(inst(body2, mm), eq(c, S(q))), ax('added', a=c), use('T5'))
    step('B4', imp(inst(body2, mm), eq(t(q), O)), use('B3'), use('LEMMA1', x=q))
    step('B5', imp(inst(body2, mm), eq(D(mm, f(q)), O)), use('B4'), use('B1', b=q), ep(2, body2, f(q)))
    step('B6', imp(inst(body2, mm), eq(mm, S(f(q)))), use('B3'), use('F4', n=q))
    step('B7', no(inst(body2, mm)), use('B5'), use('B6'), use('T6', n=f(q)), use('F3', n=q))
    step('LEMMA2', ne(t(b), O), use('B2'), use('B7'))
    step('R27', ne(D(S(b), b), O), use('LEMMA2'), use('T6', n=b))
    step('R27a', imp(ne(a, O), ne(D(a, p(a)), O)), use('R27', b=p(a)), ax('added'))
    # r20-r30
    bA = ('~', ('A', B)); g = eps(bA); h = p(g)
    hyp = an(('A', O), imp(('A', h), ('A', S(h))))
    step('I1', imp(('~', ('A', b)), ('~', ('A', g))), ep(1, bA, b))
    step('I2', imp(an(('A', O), ('~', ('A', g))), eq(g, S(h))), ax('added', a=g))
    step('I3', imp(an(hyp, ('~', ('A', g))), ('~', ('A', h))), use('I2'))
    step('I4', imp(an(hyp, ('~', ('A', g))), eq(D(g, h), O)), use('I3'), ep(2, bA, h))
    step('I5', imp(an(hyp, ('~', ('A', g))), ne(g, O)))
    step('INDUCTION', imp(hyp, ('A', b)), use('I1'), use('I4'), use('I5'), use('R27a', a=g))
    return P, NAME
if __name__ == '__main__':
    import os
    build(); print(len(P), 'lines,', len(NAME), 'named; first bad line:', check(P))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'proof.txt'), 'w') as o: o.write(repr((P, NAME)))
