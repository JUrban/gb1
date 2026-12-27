"""Checks for item R002.  Validity is shown by Herbrand's method: the denial is put into
clauses (Skolem functions for the existentials), instances over terms of bounded depth are
added together with equality axioms, and a DPLL search shows them unsatisfiable.  An
unsatisfiable set of instances proves validity in every non-empty domain."""
import itertools

# formulas: ('F',a,b) ('=',a,b) ('not',p) ('and',p,q) ('or',p,q) ('imp',p,q) ('iff',p,q) ('all',v,p) ('ex',v,p)
# terms: variable name (str) or tuple (function, args...)
def nnf(f, pos):
    op = f[0]
    if op in ('F', '='):
        return ('lit', pos, f)
    if op == 'not':
        return nnf(f[1], not pos)
    if op == 'imp':
        return nnf(('or', ('not', f[1]), f[2]), pos)
    if op == 'iff':
        return nnf(('and', ('imp', f[1], f[2]), ('imp', f[2], f[1])), pos)
    if op in ('and', 'or'):
        o = op if pos else ('or' if op == 'and' else 'and')
        return (o, nnf(f[1], pos), nnf(f[2], pos))
    q = op if pos else ('ex' if op == 'all' else 'all')
    return (q, f[1], nnf(f[2], pos))

def subst(t, env):
    if isinstance(t, str):
        return env.get(t, t)
    return (t[0],) + tuple(subst(a, env) for a in t[1:])

class Cl:
    def __init__(self):
        self.n = 0
        self.funs = {'c0': 0}
    def fresh(self, p):
        self.n += 1
        return p + str(self.n)
    def go(self, f, env, univ):
        """returns clauses (lists of literals) with variables"""
        if f[0] == 'lit':
            a = f[2]
            return [[(f[1], a[0], subst(a[1], env), subst(a[2], env))]]
        if f[0] == 'and':
            return self.go(f[1], env, univ) + self.go(f[2], env, univ)
        if f[0] == 'or':
            return [a + b for a in self.go(f[1], env, univ) for b in self.go(f[2], env, univ)]
        if f[0] == 'all':
            v = self.fresh('?v')
            return self.go(f[2], {**env, f[1]: v}, univ + [v])
        k = self.fresh('sk')
        self.funs[k] = len(univ)
        return self.go(f[2], {**env, f[1]: (k,) + tuple(univ)}, univ)

def variables(t, out):
    if isinstance(t, str):
        if t.startswith('?'):
            out.add(t)
    else:
        for a in t[1:]:
            variables(a, out)

def dpll(clauses):
    """True if satisfiable"""
    while True:
        units = {c[0] for c in map(tuple, clauses) if len(c) == 1}
        if any(len(c) == 0 for c in clauses) or any(-u in units for u in units):
            return False
        if not units:
            break
        clauses = [[l for l in c if -l not in units] for c in clauses
                   if not any(l in units for l in c)]
    if not clauses:
        return True
    l = min(clauses, key=len)[0]
    return dpll(clauses + [[l]]) or dpll(clauses + [[-l]])

def valid(goal, depth, funs=None):
    cl = Cl()
    cl.funs.update(funs or {})
    clauses = cl.go(nnf(goal, False), {}, [])
    terms = [('c0',)] + [(k,) for k, a in cl.funs.items() if a == 0 and k != 'c0']
    for _ in range(depth):
        new = [(k,) + args for k, a in cl.funs.items() if a
               for args in itertools.product(terms, repeat=a)]
        terms += [t for t in new if t not in terms]
    assert len(terms) <= 20, len(terms)
    x, y, z, w = '?x', '?y', '?z', '?w'
    E = lambda s, a, b: (s, '=', a, b)
    R = lambda s, a, b: (s, 'F', a, b)
    eq = [[E(True, x, x)], [E(False, x, y), E(True, y, x)],
          [E(False, x, y), E(False, y, z), E(True, x, z)],
          [E(False, x, y), R(False, x, z), R(True, y, z)],
          [E(False, x, y), R(False, z, x), R(True, z, y)]]
    for k, a in cl.funs.items():
        if a == 1:
            eq.append([E(False, x, y), E(True, (k, x), (k, y))])
    ids, ground = {}, []
    for c in clauses + eq:
        vs = set()
        for lit in c:
            variables(lit[2], vs); variables(lit[3], vs)
        vs = sorted(vs)
        for args in itertools.product(terms, repeat=len(vs)):
            env = dict(zip(vs, args))
            g = set()
            for s, p, a, b in c:
                key = (p, subst(a, env), subst(b, env))
                i = ids.setdefault(key, len(ids) + 1)
                g.add(i if s else -i)
            if not any(-l in g for l in g):
                ground.append(list(g))
    return not dpll(ground)

def A(vs, p):
    for v in reversed(vs.split()):
        p = ('all', v, p)
    return p
def Ex(v, p): return ('ex', v, p)
def And(*p): return p[0] if len(p) == 1 else ('and', p[0], And(*p[1:]))
def Imp(p, q): return ('imp', p, q)
def Iff(p, q): return ('iff', p, q)
def Not(p): return ('not', p)
def F(a, b): return ('F', a, b)
def Eq(a, b): return ('=', a, b)
# "m follows none" is one property of m; the equivalence holds for every property, written Q(m)
def Q(m): return F(('c0',), m)

res = []
def check(name, ok, text):
    res.append(ok)
    print(name, 'PASS' if ok else 'FAIL', text)

# K01, K02: axiom 1) = existence and uniqueness, each direction
one = A('n', Ex('m', And(F('n', 'm'), A('k', Imp(F('n', 'k'), Eq('k', 'm'))))))
ex1 = A('n', Ex('m', F('n', 'm')))
un1 = A('n m k', Imp(And(F('n', 'm'), F('n', 'k')), Eq('m', 'k')))
check('K01', valid(Imp(one, And(ex1, un1)), 2), 'axiom 1) gives existence and uniqueness, all domains')
check('K02', valid(Imp(And(ex1, un1), one), 2), 'existence and uniqueness give axiom 1), all domains')
# K03, K04: axiom 2)
two = Ex('m', And(Q('m'), A('k', Imp(Q('k'), Eq('k', 'm')))))
ex2 = Ex('m', Q('m'))
un2 = A('m k', Imp(And(Q('m'), Q('k')), Eq('m', 'k')))
check('K03', valid(Imp(two, And(ex2, un2)), 2), 'axiom 2) gives existence and uniqueness (property Q = follows none)')
check('K04', valid(Imp(And(ex2, un2), two), 2), 'existence and uniqueness give axiom 2) (property Q = follows none)')
# K05: axiom 3) as worded = one-to-one
three = A('n k m l', Imp(And(Not(Eq('n', 'k')), F('n', 'm'), F('k', 'l')), Not(Eq('m', 'l'))))
inj = A('n k m', Imp(And(F('n', 'm'), F('k', 'm')), Eq('n', 'k')))
check('K05', valid(Imp(three, inj), 1) and valid(Imp(inj, three), 1), "axiom 3) as worded <-> one-to-one, all domains")
# K06: basic operation s instead of the relation: F(n,m) read as s(n)=m
x, y, z = '?x', '?y', '?z'
sn = ('s', 'n')
# existence and uniqueness of the value; s is given as a function symbol
goal6 = A('n', And(Ex('m', Eq(sn, 'm')), A('m k', Imp(And(Eq(sn, 'm'), Eq(sn, 'k')), Eq('m', 'k')))))
check('K06', valid(goal6, 1, {'s': 1}), 'with a basic function both halves of 1) are logical truths')
# K07: the uniqueness in 2) is not automatic for a function
dom = (1, 2, 3); s = {1: 1, 2: 1, 3: 1}
free = [m for m in dom if all(s[n] != m for n in dom)]
check('K07', free == [2, 3], 'constant function on {1,2,3}: two things follow none, so 2) keeps its content')
# K08: the prover is not vacuous
check('K08', not valid(Imp(ex1, one), 2) and not valid(un1, 2), 'the method does not prove two false formulas at the same depth')
print(sum(res), 'of', len(res), 'pass')
