"""R216: a small natural-deduction kernel, the derivation, and finite models.
Terms: ('v',x), ('t',s) = eps_b B(s,b), ('e',) = eps_a A(a, eps_b B(a,b)).
A theorem is (hypotheses, conclusion); only the functions of class K make one."""
import itertools

V = lambda x: ('v', x)
T = lambda s: ('t', s)
E = ('e',)
B = lambda s, u: ('B', s, u)
A = lambda s, u: ('A', s, u)
Eq = lambda s, u: ('=', s, u)
And = lambda p, q: ('&', p, q)
Imp = lambda p, q: ('->', p, q)
All = lambda x, p: ('all', x, p)
Ex = lambda x, p: ('ex', x, p)

def fv(o):
    if o[0] == 'v': return {o[1]}
    if o[0] in ('all', 'ex'): return fv(o[2]) - {o[1]}
    return set().union(set(), *[fv(c) for c in o[1:]])

def sub(o, x, s):
    if o[0] == 'v': return s if o[1] == x else o
    if o[0] in ('all', 'ex'):
        if o[1] == x or x not in fv(o[2]): return o
        assert o[1] not in fv(s), 'capture'
        return (o[0], o[1], sub(o[2], x, s))
    return (o[0],) + tuple(sub(c, x, s) for c in o[1:])

def has(o, tag):
    return o[0] == tag or any(isinstance(c, tuple) and has(c, tag) for c in o[1:])

class K:
    def __init__(self, premises):
        self.premises = frozenset(premises); self.t = False; self.e = False
        self.made = set()
    def mk(self, h, c):
        for f in set(h) | {c}:
            assert self.t or not has(f, 't'), 'inner eps not yet introduced'
            assert self.e or not has(f, 'e'), 'outer eps not yet introduced'
        th = (frozenset(h), c); self.made.add(th); return th
    def use(self, *ths):
        for th in ths: assert th in self.made, 'not a theorem'
    def assume(s, p): return s.mk({p}, p)
    def andI(s, a, b): s.use(a, b); return s.mk(a[0] | b[0], And(a[1], b[1]))
    def andE(s, a, i): s.use(a); assert a[1][0] == '&'; return s.mk(a[0], a[1][i])
    def impI(s, p, a): s.use(a); return s.mk(a[0] - {p}, Imp(p, a[1]))
    def impE(s, a, b):
        s.use(a, b); assert a[1][0] == '->' and a[1][1] == b[1]
        return s.mk(a[0] | b[0], a[1][2])
    def allI(s, x, a):
        s.use(a); assert all(x not in fv(h) for h in a[0]); return s.mk(a[0], All(x, a[1]))
    def allE(s, a, u):
        s.use(a); assert a[1][0] == 'all'; return s.mk(a[0], sub(a[1][2], a[1][1], u))
    def exI(s, f, u, a):
        s.use(a); assert f[0] == 'ex' and sub(f[2], f[1], u) == a[1]; return s.mk(a[0], f)
    def exE(s, ex, y, a):
        s.use(ex, a); f = ex[1]; assert f[0] == 'ex' and (y == f[1] or y not in fv(f[2]))
        inst = sub(f[2], f[1], V(y)); rest = a[0] - {inst}
        assert y not in fv(a[1]) and y not in fv(f)
        assert all(y not in fv(h) for h in rest | ex[0])
        return s.mk(ex[0] | rest, a[1])
    def refl(s, u): return s.mk(set(), Eq(u, u))
    def subst(s, eq, z, p, a):
        """from s=u and p[s/z] to p[u/z]"""
        s.use(eq, a); assert eq[1][0] == '=' and sub(p, z, eq[1][1]) == a[1]
        return s.mk(eq[0] | a[0], sub(p, z, eq[1][2]))
    # the rule of rows r02-r06
    def introduce_t(s, sol):
        s.use(sol); x = V('p')
        assert sol[1] == solB(x) and sol[0] <= s.premises and all('p' not in fv(h) for h in sol[0])
        s.t = True
    def start_t(s, u): assert s.t; return s.mk(set(), B(u, T(u)))
    def introduce_e(s, sol):
        s.use(sol); assert s.t and sol[1] == SolC and sol[0] <= s.premises
        s.e = True
    def start_e(s): assert s.e; return s.mk(set(), A(E, T(E)))

def solB(a):
    return And(Ex('b', B(a, V('b'))),
               All('b', All('c', Imp(And(B(a, V('b')), B(a, V('c'))), Eq(V('b'), V('c'))))))
C = lambda a: A(a, T(a))
SolC = And(Ex('a', C(V('a'))),
           All('a', All('c', Imp(And(C(V('a')), C(V('c'))), Eq(V('a'), V('c'))))))
P1 = All('a', Ex('b', B(V('a'), V('b'))))
P2 = All('a', All('b', All('c', Imp(And(B(V('a'), V('b')), B(V('a'), V('c'))), Eq(V('b'), V('c'))))))
P3, P4 = SolC[1], SolC[2]

def derive():
    k = K([P1, P2, P3, P4]); R = {}
    p, x, y = V('p'), V('x'), V('y')
    solb = k.andI(k.allE(k.assume(P1), p), k.allE(k.assume(P2), p))
    k.introduce_t(solb); R['solb'] = solb
    solc = k.andI(k.assume(P3), k.assume(P4)); k.introduce_e(solc); R['solc'] = solc
    R['t1'] = k.andI(k.start_t(E), k.start_e())
    pair = Ex('a', Ex('b', And(B(V('a'), V('b')), A(V('a'), V('b')))))
    inner = k.exI(Ex('b', And(B(E, V('b')), A(E, V('b')))), T(E), R['t1'])
    R['t2'] = k.exI(pair, E, inner)
    H = And(B(x, y), A(x, y)); h = k.assume(H)
    def y_is_tx(h):
        u = k.allE(k.allE(k.allE(k.assume(P2), x), y), T(x))
        return k.impE(u, k.andI(k.andE(h, 1), k.start_t(x)))
    yt = y_is_tx(h)
    atx = k.subst(yt, 'z', A(x, V('z')), k.andE(h, 2))
    xe = k.impE(k.allE(k.allE(k.assume(P4), x), E), k.andI(atx, k.start_e()))
    yte = k.subst(xe, 'z', Eq(y, T(V('z'))), yt)
    R['t3'] = k.allI('x', k.allI('y', k.impI(H, k.andI(xe, yte))))
    Q = Ex('b', And(B(x, V('b')), A(x, V('b'))))
    R['t4'] = k.allI('x', k.impI(C(x), k.exI(Q, T(x), k.andI(k.start_t(x), k.assume(C(x))))))
    q = k.assume(Q)
    body = k.subst(y_is_tx(h), 'z', A(x, V('z')), k.andE(h, 2))
    R['t5'] = k.allI('x', k.impI(Q, k.exE(q, 'y', body)))
    return k, R

def rejected(f):
    try: f()
    except AssertionError: return True
    return False

def models(n):
    D = range(n); pairs = [(i, j) for i in D for j in D]
    rels = [frozenset(p for k, p in enumerate(pairs) if m >> k & 1) for m in range(2 ** len(pairs))]
    return D, rels

def finite():
    count = 0
    for n in (1, 2, 3):
        D, rels = models(n)
        for Br in rels:
            succ = [[b for b in D if (a, b) in Br] for a in D]
            if any(len(s) != 1 for s in succ): continue
            t = [s[0] for s in succ]
            for Ar in rels:
                sat = [a for a in D if (a, t[a]) in Ar]
                if len(sat) != 1: continue
                e = sat[0]; count += 1
                assert (e, t[e]) in Br and (e, t[e]) in Ar
                assert [q for q in Br if q in Ar] == [(e, t[e])]
    return count

def report(i, ok, text):
    print(f'K{i:02d} {"PASS" if ok else "FAIL"} {text}')

k, R = derive()
prem = k.premises
p = V('p')
report(1, R['solb'][1] == solB(p) and R['solb'][0] == {P1, P2},
       'Sol_b B(p,b), p free, derived from its premises; inner eps introduced by the rule')
report(2, R['solc'][1] == SolC and R['solc'][0] == {P3, P4},
       'Sol_a A(a,eps_b B(a,b)) derived from its premises; outer eps introduced by the rule')
report(3, R['t1'][1] == And(B(E, T(E)), A(E, T(E))) and R['t1'][0] <= prem and R['t2'][0] <= prem and R['t2'][1][0] == 'ex',
       'both starting formulas of the nested term; hence some pair a,b has B and A')
report(4, R['t3'][0] <= prem and not fv(R['t3'][1]), 'every pair with B(x,y), A(x,y) is (e, eps_b B(e,b))')
report(5, R['t4'][0] <= prem and R['t5'][0] <= prem and not has(R['t5'][1][2][1], 't'),
       'A(x,eps_b B(x,b)) is equivalent to the eps-free (Eb)(B(x,b) & A(x,b))')
def early():
    j = K([P1, P2, P3, P4]); j.introduce_e(j.andI(j.assume(P3), j.assume(P4)))
def bad_gen():
    j = K([]); j.allI('x', j.assume(B(V('x'), V('x'))))
report(6, rejected(early) and rejected(bad_gen),
       'kernel refuses the outer eps before the inner one, and generalisation over a free hypothesis')
c = finite()
report(7, c > 0, f'all A,B on 1-3 things: {c} models of the premises, starting formulas hold, the pair is unique')

# countermodels on two things
D = (0, 1)
def uniq(f): return sum(1 for a in D if f(a)) == 1
def sol_b(Bf): return all(uniq(lambda b: Bf(a, b)) for a in D)
def t_of(Bf, a): return [b for b in D if Bf(a, b)][0]
Bf = lambda a, b: a == b
Af = lambda a, c: a == c and a == 0
report(8, sol_b(Bf) and uniq(lambda a: Af(a, t_of(Bf, a))) and not all(uniq(lambda a: Af(a, c)) for c in D),
       'Sol_a A(a,c) for all c is not needed: both premises true, it fails at c=1')
Af2 = lambda a, c: a == c
report(9, sol_b(Bf) and all(uniq(lambda a: Af2(a, c)) for c in D) and not uniq(lambda a: Af2(a, t_of(Bf, a))),
       'Sol_a A(a,c) for all c would not even be enough: it holds, Sol_a A(a,eps_b B(a,b)) fails')
