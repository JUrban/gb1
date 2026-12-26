"""Terms, formulas, and the proof kernel.  A line is accepted only if it is
 (ax)  an instance of an axiom or of a recursion equation listed in AXIOMS / eps1 / eps2 / equality, or
 (sub) an earlier line with terms put for free variables, or
 (tau) a propositional consequence (decided completely) of earlier lines: tautology + detachment.
Terms: ('v',x) ('0',) ('S',t) ('p',t) ('D',s,t) ('c',s,t,u) ('t',s) ('f',s) ('eps',body), ('b',k) = bound variable
(de Bruijn).  Formulas: ('=',s,t) ('A',t) ('~',F) ('&',F,G) ('->',F,G)."""
CON = ('~', '&', '->')
O = ('0',)
def V(x): return ('v', x)
def S(t): return ('S', t)
def p(t): return ('p', t)
def D(a, b): return ('D', a, b)
def C(n, a, b): return ('c', n, a, b)
def t(a): return ('t', a)
def f(a): return ('f', a)
def eps(b): return ('eps', b)
def eq(a, b): return ('=', a, b)
def no(F): return F[1] if F[0] == '~' else ('~', F)
def imp(a, b): return ('->', a, b)
def an(*F):
    r = F[0]
    for g in F[1:]: r = ('&', r, g)
    return r
def ne(a, b): return ('~', ('=', a, b))
ONE = S(O)

def sub(x, m):                                   # terms for free variables
    if x[0] == 'v': return m.get(x[1], x)
    return (x[0],) + tuple(sub(y, m) if isinstance(y, tuple) else y for y in x[1:])
def inst(x, s, d=0):                             # body of eps applied to a term s without loose bound variables
    if x[0] == 'b': return s if x[1] == d else x
    k = d + 1 if x[0] == 'eps' else d
    return (x[0],) + tuple(inst(y, s, k) if isinstance(y, tuple) else y for y in x[1:])
def closed(x, d=0):
    if x[0] == 'b': return x[1] < d
    k = d + 1 if x[0] == 'eps' else d
    return all(closed(y, k) for y in x[1:] if isinstance(y, tuple))
def replaced(x, y, a, b):                        # y comes from x by putting b for some occurrences of a
    if x == y or (x == a and y == b): return True
    return x[0] == y[0] and len(x) == len(y) and x[0] not in ('v', 'b') and \
        all(replaced(u, w, a, b) for u, w in zip(x[1:], y[1:]))

a, b, n = V('a'), V('b'), V('n')
AXIOMS = {
 'refl': eq(a, a),
 'zero': ne(S(a), O),
 'added': imp(ne(a, O), eq(a, S(p(a)))),         # the axiom added on r19
 'p0': eq(p(O), O), 'pS': eq(p(S(a)), a),        # recursion of the predecessor
 'D0': eq(D(a, O), a), 'DS': eq(D(a, S(b)), p(D(a, b))),
 'c0': eq(C(O, a, b), b), 'cS': eq(C(S(n), a, b), a),       # case function, a recursion in n
 't0': eq(t(O), ONE), 'tS': eq(t(S(n)), C(t(n), C(D(S(S(n)), S(n)), ONE, O), O)),
 'f0': eq(f(O), O), 'fS': eq(f(S(n)), C(t(S(f(n))), S(f(n)), O)),
}

# --- propositional consequence, complete: clauses + DPLL ---
def atoms_of(F, acc):
    if F[0] in CON:
        for g in F[1:]: atoms_of(g, acc)
    else: acc[F] = 1
    return acc
def cnf(F, val):                                 # clauses (tuples of (atom, sign)) for F = val
    if F[0] not in CON: return [((F, val),)]
    if F[0] == '~': return cnf(F[1], not val)
    if F[0] == '&':
        if val: return cnf(F[1], True) + cnf(F[2], True)
        return [x + y for x in cnf(F[1], False) for y in cnf(F[2], False)]
    if val: return [x + y for x in cnf(F[1], False) for y in cnf(F[2], True)]
    return cnf(F[1], True) + cnf(F[2], False)
def sat(cl):                                     # clauses are tuples of non-zero integers; True if satisfiable
    while True:
        unit = {c[0] for c in cl if len(c) == 1}
        if not unit: break
        if any(-u in unit for u in unit): return False
        new = []
        for c in cl:
            if any(l in unit for l in c): continue
            c = tuple(l for l in c if -l not in unit)
            if not c: return False
            new.append(c)
        cl = new
    if not cl: return True
    cnt = {}
    for c in cl:
        for l in c: cnt[l] = cnt.get(l, 0) + 4.0 ** -len(c)
    l = max(sorted(cnt), key=lambda q: (cnt[q] + .01) * (cnt.get(-q, 0) + .01))
    return sat(cl + [(l,)]) or sat(cl + [(-l,)])
def follows(prem, F):
    num = {}; cl = []
    for c in [c for P in prem for c in cnf(P, True)] + cnf(F, False):
        k = tuple(dict.fromkeys((1 if s else -1) * num.setdefault(A, len(num) + 1) for A, s in c))
        if not any(-l in k for l in k): cl.append(k)
    return not all(cl) or not sat(list(dict.fromkeys(cl)))

def check(proof, axioms=AXIOMS, use_eps=(1, 2)):
    """proof: list of (formula, reason).  Returns the index of the first bad line, or None."""
    for i, (F, r) in enumerate(proof):
        ok = closed(F)
        if r[0] == 'ax': ok &= r[1] in axioms and F == sub(axioms[r[1]], dict(r[2]))
        elif r[0] == 'eps':                      # (I) P(s) -> P(eps P)    (II) P(s) -> D(eps P, s) = 0
            _, k, body, s = r; e = eps(body)
            ok &= k in use_eps and closed(e) and closed(s) and \
                F == imp(inst(body, s), inst(body, e) if k == 1 else eq(D(e, s), O))
        elif r[0] == 'eq':                       # a = b -> (C(a) -> C(b))
            ok &= F[0] == '->' and F[1][0] == '=' and F[2][0] == '->' and \
                replaced(F[2][1], F[2][2], F[1][1], F[1][2])
        elif r[0] == 'sub': ok &= 0 <= r[1] < i and F == sub(proof[r[1]][0], dict(r[2]))
        elif r[0] == 'tau': ok &= all(0 <= j < i for j in r[1]) and follows([proof[j][0] for j in r[1]], F)
        else: ok = False
        if not ok: return i
    return None
