"""Checks for item 19 (R192). Own small checker and evaluator; nothing imported from elsewhere.

Formulas: ('P',letter,term) ('=',t,u) ('not',f) ('and'|'or'|'to'|'iff',f,g) ('all'|'ex',var,f)
Terms: variable name (str) or ('eps',var,f).
"""
import itertools

A = lambda t: ('P', 'A', t)
B = lambda t: ('P', 'B', t)
to = lambda f, g: ('to', f, g)
AND = lambda f, g: ('and', f, g)


# ---------------- syntactic checker for derivations ----------------
def fv(x, bound=frozenset()):
    if isinstance(x, str):
        return set() if x in bound else {x}
    k = x[0]
    if k in ('eps', 'all', 'ex'):
        return fv(x[2], bound | {x[1]})
    if k == 'P':
        return fv(x[2], bound)
    return set().union(*(fv(y, bound) for y in x[1:]))


def sub(x, v, t):
    """t for the free v; refuses capture."""
    if isinstance(x, str):
        return t if x == v else x
    k = x[0]
    if k in ('eps', 'all', 'ex'):
        if x[1] == v or v not in fv(x[2]):
            return x
        assert x[1] not in fv(t), 'capture'
        return (k, x[1], sub(x[2], v, t))
    if k == 'P':
        return (k, x[1], sub(x[2], v, t))
    return (k,) + tuple(sub(y, v, t) for y in x[1:])


def atoms(f, out):
    if f[0] in ('not', 'and', 'or', 'to', 'iff'):
        for g in f[1:]:
            atoms(g, out)
    elif f not in out:
        out.append(f)
    return out


def val(f, row):
    k = f[0]
    if k == 'not':
        return not val(f[1], row)
    if k == 'and':
        return val(f[1], row) and val(f[2], row)
    if k == 'or':
        return val(f[1], row) or val(f[2], row)
    if k == 'to':
        return (not val(f[1], row)) or val(f[2], row)
    if k == 'iff':
        return val(f[1], row) == val(f[2], row)
    return row[f]


def tautological(premises, goal):
    ats = []
    for f in premises + [goal]:
        atoms(f, ats)
    assert len(ats) <= 16
    for bits in itertools.product((False, True), repeat=len(ats)):
        row = dict(zip(ats, bits))
        if all(val(p, row) for p in premises) and not val(goal, row):
            return False
    return True


def check(hyps, steps, goal):
    """The hypotheses are axioms (they hold for every value of their free variables), so they do not restrict ex_rule."""
    done = []
    for formula, why in steps:
        rule = why[0]
        if rule == 'hyp':
            ok = formula in hyps
        elif rule == 'all_elim':            # (x)F -> F(t)
            q, t = why[1], why[2]
            ok = q[0] == 'all' and formula == to(q, sub(q[2], q[1], t))
        elif rule == 'ex_intro':            # F(t) -> (Ex)F
            q, t = why[1], why[2]
            ok = q[0] == 'ex' and formula == to(sub(q[2], q[1], t), q)
        elif rule == 'ex_rule':             # F(y) -> C  gives  (Ex)F(x) -> C, y not free in C, F, hyps
            line, y, x = done[why[1]], why[2], why[3]
            body = sub(line[1], y, x)
            ok = (line[0] == 'to' and formula == to(('ex', x, body), line[2])
                  and sub(body, x, y) == line[1] and y not in fv(line[2]) | fv(('ex', x, body)))
        elif rule == 'prop':
            ok = tautological([done[i] for i in why[1]], formula)
        else:
            ok = False
        if not ok:
            return False
        done.append(formula)
    return done[-1] == goal


eA = ('eps', 'a', A('a'))
eB = ('eps', 'a', B('a'))
exA = ('ex', 'a', A('a'))
form_ex = to(exA, A(eA))
form_free = to(A('b'), A(eA))


def k01():
    return check([form_ex], [
        (to(A('b'), exA), ('ex_intro', exA, 'b')),
        (form_ex, ('hyp',)),
        (form_free, ('prop', [0, 1]))], form_free)


def k02():
    exb = ('ex', 'b', A('b'))
    return check([form_free], [
        (form_free, ('hyp',)),
        (to(exb, A(eA)), ('ex_rule', 0, 'b', 'b')),
        (to(A('a'), exb), ('ex_intro', exb, 'a')),
        (to(exA, exb), ('ex_rule', 2, 'a', 'a')),
        (form_ex, ('prop', [3, 1]))], form_ex)


def k03():
    """With Sol(A) the second axiom already follows from the first (page 80, formula (1))."""
    exB = ('ex', 'a', B('a'))
    uni_c = ('all', 'c', to(AND(A('b'), A('c')), ('=', 'b', 'c')))
    uni = ('all', 'b', uni_c)
    same = ('all', 'a', ('iff', A('a'), B('a')))
    solA = AND(exA, uni)
    hA, hB = form_ex, to(exB, B(eB))
    goal = to(AND(same, solA), ('=', eA, eB))
    at = lambda t: ('iff', A(t), B(t))
    u1 = sub(uni_c, 'b', eA)
    u2 = sub(u1[2], 'c', eB)
    return check([hA, hB], [
        (hA, ('hyp',)),                                   # 0
        (hB, ('hyp',)),                                   # 1
        (to(same, at(eA)), ('all_elim', same, eA)),       # 2
        (to(same, at(eB)), ('all_elim', same, eB)),       # 3
        (to(uni, u1), ('all_elim', uni, eA)),             # 4
        (to(u1, u2), ('all_elim', u1, eB)),               # 5
        (to(B(eA), exB), ('ex_intro', exB, eA)),          # 6
        (goal, ('prop', [0, 1, 2, 3, 4, 5, 6]))], goal)


# ---------------- evaluator ----------------
def ev(x, env, pred, M, eps):
    if isinstance(x, str):
        return env[x]
    k = x[0]
    if k == 'eps':
        ext = frozenset(m for m in M if ev(x[2], {**env, x[1]: m}, pred, M, eps))
        return eps(x, ext)
    if k == 'P':
        return ev(x[2], env, pred, M, eps) in pred[x[1]]
    if k == '=':
        return ev(x[1], env, pred, M, eps) == ev(x[2], env, pred, M, eps)
    if k == 'not':
        return not ev(x[1], env, pred, M, eps)
    if k in ('and', 'or', 'to', 'iff'):
        a = ev(x[1], env, pred, M, eps)
        b = ev(x[2], env, pred, M, eps)
        return {'and': a and b, 'or': a or b, 'to': (not a) or b, 'iff': a == b}[k]
    g = (ev(x[2], {**env, x[1]: m}, pred, M, eps) for m in M)
    return all(g) if k == 'all' else any(g)


def subsets(M):
    return [frozenset(c) for r in range(len(M) + 1) for c in itertools.combinations(M, r)]


def k04():
    """Every choice function on 1..4 things makes both axioms true of every predicate(s)."""
    for n in range(1, 5):
        M = range(n)
        S = subsets(M)
        for pick in itertools.product(*[sorted(s) if s else list(M) for s in S]):
            c = dict(zip(S, pick))
            if any(s and c[s] not in s for s in S):
                return False
    for n in range(1, 4):
        M = range(n)
        S = subsets(M)
        for pick in itertools.product(*[sorted(s) if s else list(M) for s in S]):
            c = dict(zip(S, pick))
            eps = lambda term, ext: c[ext]
            same = ('all', 'a', ('iff', A('a'), B('a')))
            for X in S:
                for Y in S:
                    p = {'A': X, 'B': Y}
                    if not ev(to(same, ('=', eA, eB)), {}, p, M, eps):
                        return False
                    if not all(ev(form_free, {'b': m}, p, M, eps) for m in M):
                        return False
    return True


# ---------------- intensional model: first axiom for every formula, second false ----------------
def frame(term):
    """The formula under eps with every largest subterm free of the locally bound variables blanked."""
    def go(x, bound, depth):
        if isinstance(x, str) or x[0] == 'eps':
            if not (fv(x) & set(bound)):
                return '*'
            if isinstance(x, str):
                return ('v', bound[x])
            return ('eps', go(x[2], {**bound, x[1]: depth}, depth + 1))
        k = x[0]
        if k in ('all', 'ex'):
            return (k, go(x[2], {**bound, x[1]: depth}, depth + 1))
        if k == 'P':
            return (k, x[1], go(x[2], bound, depth))
        return (k,) + tuple(go(y, bound, depth) for y in x[1:])
    return go(term[2], {term[1]: 0}, 1)


M2 = (0, 1)
PRED = {'A': frozenset(M2), 'B': frozenset(M2)}
FRAME_A, FRAME_B = ('P', 'A', ('v', 0)), ('P', 'B', ('v', 0))


def inten(term, ext):
    f = frame(term)
    if f == FRAME_A:
        return 0
    if f == FRAME_B:
        return 1
    return min(ext) if ext else 0


def formulas():
    """A bounded stock of formulas in x and the parameter p, with nested terms."""
    base_t = ['x', 'p']
    atom = [A(t) for t in base_t] + [B(t) for t in base_t] + [('=', 'x', 'p')]
    terms = [('eps', 'y', g) for g in (A('y'), B('y'), ('=', 'y', 'x'), ('not', ('=', 'y', 'p')))]
    atom += [A(t) for t in terms] + [B(t) for t in terms] + [('=', 'x', t) for t in terms]
    out = list(atom) + [('not', f) for f in atom]
    out += [(k, f, g) for k in ('and', 'or', 'to') for f in atom for g in atom]
    out += [('ex', 'x2', AND(f, ('=', 'x2', 'x'))) for f in atom]
    return out


def k05():
    stock = formulas()
    closed_terms = ['q', ('eps', 'y', A('y')), ('eps', 'y', B('y'))]
    for F in stock:
        term = ('eps', 'x', F)
        for p in M2:
            e = inten(term, frozenset(m for m in M2 if ev(F, {'x': m, 'p': p}, PRED, M2, inten)))
            if ev(term, {'p': p}, PRED, M2, inten) != e:
                return False
            # first axiom: F(b) -> F(eps_x F x)
            for b in M2:
                if ev(F, {'x': b, 'p': p}, PRED, M2, inten) and not ev(F, {'x': e, 'p': p}, PRED, M2, inten):
                    return False
        # a term put for the parameter does not move the value (needed for the equality axiom)
        for t in closed_terms:
            Ft = sub(F, 'p', t)
            for q in M2:
                tv = ev(t, {'q': q}, PRED, M2, inten)
                if ev(('eps', 'x', Ft), {'q': q}, PRED, M2, inten) != ev(term, {'p': tv}, PRED, M2, inten):
                    return False
    second = to(('all', 'a', ('iff', A('a'), B('a'))), ('=', eA, eB))
    return ev(second, {}, PRED, M2, inten) is False


def k06():
    """The other direction: a constant value satisfies the second axiom, not the first."""
    zero = lambda term, ext: 0
    same = ('all', 'a', ('iff', A('a'), B('a')))
    S = subsets(M2)
    second = all(ev(to(same, ('=', eA, eB)), {}, {'A': X, 'B': Y}, M2, zero) for X in S for Y in S)
    first = ev(form_free, {'b': 1}, {'A': frozenset({1}), 'B': frozenset()}, M2, zero)
    return second and not first


if __name__ == '__main__':
    for name, fn, what in [
        ('K01', k01, 'Ab -> A(eps) derived from (Ea)Aa -> A(eps)'),
        ('K02', k02, '(Ea)Aa -> A(eps) derived from Ab -> A(eps)'),
        ('K03', k03, 'under Sol(A) the equality of choice is derived from the first axiom alone'),
        ('K04', k04, 'both axioms true under choice functions (first: up to 4 things, both: up to 3)'),
        ('K05', k05, 'two-thing model: first axiom true on the stock of %d formulas, second false' % len(formulas())),
        ('K06', k06, 'constant value: second axiom true, first false'),
    ]:
        print(name, 'PASS' if fn() else 'FAIL', what)
