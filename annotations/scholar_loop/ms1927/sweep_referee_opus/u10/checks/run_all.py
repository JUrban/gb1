"""Referee's own checks; no code of the first reader is imported."""
from itertools import product
no = [0, 0]


def check(text, fn):
    no[0] += 1
    try:
        ok = bool(fn())
    except Exception as e:
        ok, text = False, text + " [%s %s]" % (type(e).__name__, e)
    no[1] += ok
    print("J%02d %s %s" % (no[0], "PASS" if ok else "FAIL", text))


# ---- a small sequent checker with terms: a sequent is (frozenset of hypotheses, formula)
# terms: 'x' or ('f', t, ...); formulas ('=',s,t) ('->',A,B) ('&',A,B) ('E',v,A) ('A',v,A)
def fv(e):
    if isinstance(e, str): return set() if e == '1' else {e}
    if e[0] in 'EA': return fv(e[2]) - {e[1]}
    return set().union(*[fv(x) for x in e[1:]])


def sb(e, v, t):
    if isinstance(e, str): return t if e == v else e
    if e[0] in 'EA':
        if e[1] == v: return e
        assert e[1] not in fv(t) or v not in fv(e[2]), "capture"
        return (e[0], e[1], sb(e[2], v, t))
    return (e[0],) + tuple(sb(x, v, t) for x in e[1:])


def plus(a, b): return ('+', a, b)
def suc(a): return ('s', a)
def eq(a, b): return ('=', a, b)
def al(vs, f):
    for v in reversed(vs): f = ('A', v, f)
    return f


AX = {'r1': al('p', eq(plus('p', '1'), suc('p'))),
      'r2': al('pq', eq(plus('p', suc('q')), suc(plus('p', 'q'))))}
def ax(n): return (frozenset(), AX[n])
def hyp(f): return (frozenset([f]), f)
def inst(p, *ts):
    for t in ts:
        assert p[1][0] == 'A'
        p = (p[0], sb(p[1][2], p[1][1], t))
    return p


def gen(p, v):
    assert all(v not in fv(h) for h in p[0])
    return (p[0], ('A', v, p[1]))


def dis(p, f): return (p[0] - {f}, ('->', f, p[1]))
def le(p): assert p[1][0] == '&'; return (p[0], p[1][1])
def ri(p): assert p[1][0] == '&'; return (p[0], p[1][2])
def refl(t): return (frozenset(), eq(t, t))


def leib(e, p, v, tm):
    """from s=t and tm[s] infer tm[t]"""
    assert e[1][0] == '=' and p[1] == sb(tm, v, e[1][1])
    return (e[0] | p[0], sb(tm, v, e[1][2]))


def sym(e): return leib(e, refl(e[1][1]), 'w', eq('w', e[1][1]))
def tr(p, *qs):
    for q in qs: p = leib(q, p, 'w', eq(p[1][1], 'w'))
    return p


def cong(e, v, term):
    return leib(e, refl(sb(term, v, e[1][1])), 'w', eq(sb(term, v, e[1][1]), sb(term, v, 'w')))


def exi(p, goal, t):
    assert goal[0] == 'E' and sb(goal[2], goal[1], t) == p[1]
    return (p[0], goal)


def exe(d, v, q):
    assert d[1][0] == 'E'
    h = sb(d[1][2], d[1][1], v)
    rest = q[0] - {h}
    assert v not in fv(q[1]) | fv(d[1]) and all(v not in fv(r) for r in rest)
    return (d[0] | rest, q[1])


def ind(v, F, base, step):
    assert base[1] == sb(F, v, '1') and step[1] == sb(F, v, suc(v))
    rest = base[0] | (step[0] - {F})
    assert all(v not in fv(r) for r in rest)
    return (rest, ('A', v, F))


def associativity():
    F = eq(plus(plus('a', 'b'), 'c'), plus('a', plus('b', 'c')))
    base = tr(inst(ax('r1'), plus('a', 'b')), sym(inst(ax('r2'), 'a', 'b')),
              cong(sym(inst(ax('r1'), 'b')), 'u', plus('a', 'u')))
    step = tr(inst(ax('r2'), plus('a', 'b'), 'c'), cong(hyp(F), 'u', suc('u')),
              sym(inst(ax('r2'), 'a', plus('b', 'c'))),
              cong(sym(inst(ax('r2'), 'b', 'c')), 'u', plus('a', 'u')))
    return gen(gen(ind('c', F, base, step), 'b'), 'a')


def less(s, t): return ('E', 'k', eq(plus(s, 'k'), t))      # page 7: a+c=b for some c
H = ('&', less('x', 'y'), less('y', 'z'))
GOAL = al('xyz', ('->', H, less('x', 'z')))


def transitivity():
    h = hyp(H)
    e1, e2 = hyp(eq(plus('x', 'm'), 'y')), hyp(eq(plus('y', 'n'), 'z'))
    line = tr(sym(inst(associativity(), 'x', 'm', 'n')), cong(e1, 'u', plus('u', 'n')), e2)
    out = exi(line, less('x', 'z'), plus('m', 'n'))
    out = dis(exe(le(h), 'm', exe(ri(h), 'n', out)), H)
    return gen(gen(gen(out, 'z'), 'y'), 'x')


check("closed formula (x)(y)(z)(x<y & y<z -> x<z), with the (Ek) steps, derived from the two recursion equations and induction",
      lambda: transitivity() == (frozenset(), GOAL))


def need_assoc():
    good = bad = 0
    for n in (1, 2, 3):
        D = range(n)
        for t in product(D, repeat=n * n):
            p = lambda a, b: t[a * n + b]
            L = {(a, p(a, k)) for a in D for k in D}
            trans = all((a, d) in L for a, b in L for c, d in L if b == c)
            if all(p(p(a, b), c) == p(a, p(b, c)) for a in D for b in D for c in D):
                good += 1
                if not trans: return False
            elif not trans: bad += 1
    return good and bad


check("step 4: in every operation table on 1-3 things associativity gives transitivity of (Ek)(x+k=y); without it some tables fail", need_assoc)


def ind_step():
    n, D = 3, range(3)
    seen = 0
    for s in product(D, repeat=n):
        for rest in product(D, repeat=6):
            t = {(a, 0): s[a] for a in D}                    # 0 plays the first number
            t.update({(a, 1 + j): rest[2 * a + j] for a in D for j in (0, 1)})
            if any(t[a, s[b]] != s[t[a, b]] for a in D for b in D): continue
            seen += 1
            for a, b in product(D, D):
                if t[t[a, b], 0] != t[a, t[b, 0]]: return False
                for c in D:
                    if t[t[a, b], c] == t[a, t[b, c]] and t[t[a, b], s[c]] != t[a, t[b, s[c]]]: return False
    return seen


check("steps 1 and 2 follow from the two equations alone: every structure on 3 things with them", ind_step)


# ---- R096: formulas as data, one evaluator; sizes suffice by counting (rank 3, one predicate: 3+3 things)
def ev(f, D, I, g):
    k = f[0]
    if k == 'P' or k == 'Q': return g[f[1]] in I[k]
    if k == 'is': return g[f[1]] == g[f[2]]
    if k == 'no': return not ev(f[1], D, I, g)
    if k == 'and': return all(ev(h, D, I, g) for h in f[1:])
    if k == 'or': return any(ev(h, D, I, g) for h in f[1:])
    if k == 'imp': return not ev(f[1], D, I, g) or ev(f[2], D, I, g)
    if k == 'iff': return ev(f[1], D, I, g) == ev(f[2], D, I, g)
    return (any if k == 'ex' else all)(ev(f[2], D, I, {**g, f[1]: d}) for d in D)


def Pr(v): return ('P', v)
ONE = [('ex', 'x', ('and', Pr('x'), ('all', 'y', ('imp', Pr('y'), ('is', 'x', 'y'))))),
       ('and', ('ex', 'x', Pr('x')), ('all', 'x', ('all', 'y', ('imp', ('and', Pr('x'), Pr('y')), ('is', 'x', 'y'))))),
       ('ex', 'x', ('all', 'y', ('iff', Pr('y'), ('is', 'y', 'x'))))]
TWO = [('ex', 'x', ('ex', 'y', ('and', ('no', ('is', 'x', 'y')), Pr('x'), Pr('y'),
                                ('all', 'z', ('imp', Pr('z'), ('or', ('is', 'x', 'z'), ('is', 'y', 'z'))))))),
       ('ex', 'x', ('ex', 'y', ('and', ('no', ('is', 'x', 'y')),
                                ('all', 'z', ('iff', Pr('z'), ('or', ('is', 'z', 'x'), ('is', 'z', 'y')))))))]


def counts(fs, m):
    return all(ev(f, range(n), {'P': set(range(k))}, {}) == (k == m)
               for f in fs for n in range(1, 8) for k in range(n + 1))


check("one-ness: page formula and both other forms true exactly when one thing has P, all cases up to 7 things", lambda: counts(ONE, 1))
check("two-ness: both forms true exactly when two things have P, all cases up to 7 things", lambda: counts(TWO, 2))
SAME = ('all', 'x', ('and', ('imp', Pr('x'), ('Q', 'x')), ('imp', ('Q', 'x'), Pr('x'))))


def same():
    for n in range(1, 5):
        for a, b in product(product((0, 1), repeat=n), repeat=2):
            I = {'P': {i for i in range(n) if a[i]}, 'Q': {i for i in range(n) if b[i]}}
            if ev(SAME, range(n), I, {}) != (I['P'] == I['Q']): return False
    return True


check("page formula of same extension true exactly when the extensions are equal, all pairs on 1-4 things", same)


# ---- R093: front (x)(y) with any quantifier-free matrix in A(x), A(y), x=y
def needs_ex():
    M = [(n, a) for n in (1, 2) for a in product((0, 1), repeat=n)]
    for tab in product((0, 1), repeat=8):
        if all(all(tab[4 * a[x] + 2 * a[y] + (x == y)] for x in range(n) for y in range(n)) == any(a) for n, a in M):
            return False
    return True


check("none of the 256 matrices in A(x), A(y), x=y with (x)(y) in front says (Ex)A(x), already on 1-2 things", needs_ex)


# ---- R095
def rels(n):
    for m in product(range(1 << n), repeat=n): yield m       # m[x] = set of successors as bits


def facts(n, m):
    total = all(m)
    first = [y for y in range(n) if not any(m[x] >> y & 1 for x in range(n))]
    inj = all(not m[x] & m[y] for x in range(n) for y in range(x))
    return total, first, inj


check("no relation on 1-4 things is total, leaves a thing without predecessor and is injective, uniqueness of successor not even assumed",
      lambda: not any(all(facts(n, m)) for n in range(1, 5) for m in rels(n)))


def two():
    m, n = (2, 2), 2                                         # 0 -> 1, 1 -> 1
    t, first, inj = facts(n, m)
    induct = all(P == 3 for P in range(4) if P & 1 and all(not (P >> x & 1 and m[x] >> y & 1) or P >> y & 1
                                                         for x in range(n) for y in range(n)))
    return t and first == [0] and not inj and induct


check("the 2-thing model satisfies r21 and also the induction axiom with 1 as its first thing; only injectivity fails", two)
check("R097 example: a total relation with two successors of one thing exists, so uniqueness of the successor is needed",
      lambda: any(facts(2, m)[0] and any(bin(s).count('1') > 1 for s in m) for m in rels(2)))
print("%d of %d pass" % (no[1], no[0]))
