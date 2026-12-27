"""Checks for R067 (parallelism, equinumerosity). Each derivation is a list of ground instances of the
premises (witnesses named), and the program confirms by a full truth table that the instances entail the goal."""
import itertools

# formulas: atom = tuple whose head is a predicate name; compound = ('not',p), ('and',..), ('or',..), ('imp',p,q)
CON = {'not', 'and', 'or', 'imp'}
def N(p): return ('not', p)
def A(*p): return ('and',) + p
def O(*p): return ('or',) + p
def I(p, q): return ('imp', p, q)
def atoms(f, s):
    if f[0] in CON:
        for g in f[1:]: atoms(g, s)
    else: s.add(f)
    return s
def ev(f, v):
    h = f[0]
    if h == 'not': return not ev(f[1], v)
    if h == 'and': return all(ev(g, v) for g in f[1:])
    if h == 'or': return any(ev(g, v) for g in f[1:])
    if h == 'imp': return (not ev(f[1], v)) or ev(f[2], v)
    return v[f]
def follows(prem, goal):
    s = set()
    for f in prem + [goal]: atoms(f, s)
    s = sorted(s, key=repr)
    assert len(s) <= 20, len(s)
    for bits in itertools.product((False, True), repeat=len(s)):
        v = dict(zip(s, bits))
        if all(ev(p, v) for p in prem) and not ev(goal, v): return False
    return True

K = [0]
def report(ok, text):
    K[0] += 1
    print('K%02d %s %s' % (K[0], 'PASS' if ok else 'FAIL', text))

# ---------- parallel lines: Par(x,y) := x=y or x,y have no common point ----------
def eq(x, y): return ('eq', x, y)
def on(P, x): return ('on', P, x)
def dis(x, y): return ('dis', x, y)        # no common point
def par(x, y): return ('par', x, y)
def dpar(x, y): return I(par(x, y), O(eq(x, y), dis(x, y))), I(O(eq(x, y), dis(x, y)), par(x, y))
def dis_elim(P, x, y): return I(dis(x, y), N(A(on(P, x), on(P, y))))
def dis_intro(x, y, w): return I(N(A(on(w, x), on(w, y))), dis(x, y))   # w: Skolem witness for (x,y)

report(follows([*dpar('l', 'l'), eq('l', 'l')], par('l', 'l')), 'parallel is reflexive (with x=x)')

prem = [*dpar('l', 'm'), *dpar('m', 'l'), I(eq('l', 'm'), eq('m', 'l')),
        dis_intro('m', 'l', 'w'), dis_elim('w', 'l', 'm')]
report(follows(prem, I(par('l', 'm'), par('m', 'l'))), 'parallel is symmetric')

def playfair(P, g, a, b):   # through a point P not on g there is at most one line without common point with g
    return I(A(N(on(P, g)), on(P, a), dis(a, g), on(P, b), dis(b, g)), eq(a, b))
trans = [*dpar('l', 'm'), *dpar('m', 'n'), *dpar('l', 'n'),
         I(A(eq('l', 'm'), par('m', 'n')), par('l', 'n')),     # equals for equals
         I(A(eq('m', 'n'), par('l', 'm')), par('l', 'n')),
         dis_intro('l', 'n', 'P'),                            # P: common point of l, n if they are not disjoint
         dis_elim('P', 'l', 'm'),                             # so P is not on m
         dis_elim('Q', 'n', 'm'), dis_intro('n', 'm', 'Q'), dis_elim('Q', 'm', 'n'),  # dis(m,n) -> dis(n,m)
         playfair('P', 'm', 'l', 'n')]
goal = I(A(par('l', 'm'), par('m', 'n')), par('l', 'n'))
report(follows(trans, goal), 'parallel is transitive, from the parallel axiom')
report(not follows(trans[:-1], goal), 'without the parallel-axiom instance the derivation does not close')

# models: affine plane over Z/p
def plane(p):
    L = [frozenset((x, (m*x+b) % p) for x in range(p)) for m in range(p) for b in range(p)]
    L += [frozenset((c, y) for y in range(p)) for c in range(p)]
    return L
ok = True
for p in (2, 3, 5):
    L = plane(p); R = lambda a, b: a == b or not (a & b)
    ok &= all(R(a, c) for a in L for b in L for c in L if R(a, b) and R(b, c))
    ok &= all(sum(1 for a in L if P in a and not a & g) == 1 for g in L for P in set().union(*L) - g)
report(ok, 'planes over 2,3,5 satisfy the parallel axiom and transitivity (instances only)')
L = plane(3); S = lambda a, b: not (a & b)
report(any(S(a, b) and S(b, a) and not S(a, a) for a in L for b in L),
       'strict parallelism (no common point only) is not transitive: a||b, b||a, not a||a')
m, l, n = frozenset({1, 2}), frozenset({0, 3}), frozenset({0, 4})
R = lambda a, b: a == b or not (a & b)
report(R(l, m) and R(m, n) and not R(l, n), 'two lines through one point both missing m: transitivity fails')

# ---------- equinumerosity: R pairs the things of F with those of G one to one ----------
def F(x): return ('F', x)
def G(x): return ('G', x)
def H(x): return ('H', x)
def r(x, y): return ('R', x, y)
def s(x, y): return ('S', x, y)
def t(x, y): return ('T', x, y)

# identity on F: R(x,y) := x=y
report(follows([eq('a', 'a'), I(eq('a', 'a'), r('a', 'a'))], I(F('a'), A(F('a'), r('a', 'a'))))
       and follows([I(r('a', 'b'), eq('a', 'b')), I(r('a', 'c'), eq('a', 'c')),
                    I(A(eq('a', 'b'), eq('a', 'c')), eq('b', 'c'))], I(A(r('a', 'b'), r('a', 'c')), eq('b', 'c')))
       and follows([I(r('a', 'c'), eq('a', 'c')), I(r('b', 'c'), eq('b', 'c')),
                    I(A(eq('a', 'c'), eq('b', 'c')), eq('a', 'b'))], I(A(r('a', 'c'), r('b', 'c')), eq('a', 'b'))),
       'identity pairs F with F (total, single-valued both ways)')

# inverse: S(y,x) := R(x,y). The four clauses for S are the four for R read the other way round.
def clauses(rel, X, Y):
    return {'total': lambda x, y: I(X(x), A(Y(y), rel(x, y))),      # y: witness for x
            'onto':  lambda y, x: I(Y(y), A(X(x), rel(x, y))),      # x: witness for y
            'fun':   lambda x, y, z: I(A(X(x), Y(y), Y(z), rel(x, y), rel(x, z)), eq(y, z)),
            'inj':   lambda x, z, y: I(A(X(x), X(z), Y(y), rel(x, y), rel(z, y)), eq(x, z))}
C = clauses(r, F, G)
def inv(a, b): return I(s(a, b), r(b, a)), I(r(b, a), s(a, b))
D = clauses(s, G, F)
ok = follows([C['onto']('b', 'a'), *inv('b', 'a')], D['total']('b', 'a'))
ok &= follows([C['total']('a', 'b'), *inv('b', 'a')], D['onto']('a', 'b'))
ok &= follows([C['inj']('a', 'c', 'b'), *inv('b', 'a'), *inv('b', 'c')], D['fun']('b', 'a', 'c'))
ok &= follows([C['fun']('a', 'b', 'c'), *inv('b', 'a'), *inv('c', 'a')], D['inj']('b', 'c', 'a'))
report(ok, 'the inverse pairs G with F (symmetry)')

# composite: T(x,z) := some y in G with R(x,y) and S(y,z)
P, Q, W = clauses(r, F, G), clauses(s, G, H), clauses(t, F, H)
def tin(x, y, z): return I(A(G(y), r(x, y), s(y, z)), t(x, z))
def tel(x, y, z): return I(t(x, z), A(G(y), r(x, y), s(y, z)))      # y: witness for T(x,z)
report(follows([P['total']('a', 'b'), Q['total']('b', 'c'), tin('a', 'b', 'c')], W['total']('a', 'c')),
       'composite: every thing of F has a partner in H')
report(follows([Q['onto']('c', 'b'), P['onto']('b', 'a'), tin('a', 'b', 'c')], W['onto']('c', 'a')),
       'composite: every thing of H has a partner in F')
report(follows([tel('a', 'b', 'c'), tel('a', 'd', 'e'), P['fun']('a', 'b', 'd'),
                I(A(eq('b', 'd'), s('d', 'e')), s('b', 'e')), Q['fun']('b', 'c', 'e')], W['fun']('a', 'c', 'e')),
       'composite is single-valued')
report(follows([tel('a', 'b', 'c'), tel('e', 'd', 'c'), Q['inj']('b', 'd', 'c'),
                I(A(eq('b', 'd'), r('e', 'd')), r('e', 'b')), P['inj']('a', 'e', 'b')], W['inj']('a', 'e', 'c')),
       'composite is one-one, so equinumerosity is transitive')

# the pair of properties of page 29 follows from symmetry and transitivity
report(follows([I(r('y', 'z'), r('z', 'y')), I(A(r('x', 'z'), r('z', 'y')), r('x', 'y'))],
               I(A(r('x', 'z'), r('y', 'z')), r('x', 'y'))), 'R(x,z) and R(y,z) give R(x,y)')

# aside to R070/R071 (not claims of the page): small cases only
def maps(n): return itertools.product(range(n), repeat=n)
report(not any(len(set(f)) == n and set(f) != set(range(n)) for n in range(7) for f in maps(n)),
       'aside, samples n<=6: no one-one map of n things onto a proper part')
