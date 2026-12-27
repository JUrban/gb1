"""Referee's own checks for R208.  Independent of the first reader's code.
Nodes: ('v',x) variable, ('k',n) basic sign, (op, child...) anything else, ('Q', x, body) binder of x
(quantifier over a formula).  A formula variable with arguments is ('A', t1, ...)."""
import itertools as it

V = lambda x: ('v', x)
a, b, c, d = map(V, 'abcd')
O, I = ('k', 0), ('k', 1)
S = lambda t: ('S', t)
f1 = lambda t: ('f', t)
g2 = lambda s, t: ('g', s, t)
E = lambda s, t: ('=', s, t)
Imp = lambda p, q: ('>', p, q)
Q = lambda x, p: ('Q', x, p)
TERMOPS = {'S': 1, 'f': 1, 'g': 2}
FORMOPS = {'>': 2, '~': 1}


def put(e, m):
    """all free occurrences at once"""
    if e[0] == 'v':
        return m.get(e[1], e)
    if e[0] == 'k':
        return e
    if e[0] == 'Q':
        return ('Q', e[1], put(e[2], {x: t for x, t in m.items() if x != e[1]}))
    return (e[0],) + tuple(put(x, m) for x in e[1:])


def occ(e):
    """every letter that occurs, free or bound"""
    if e[0] == 'v':
        return {e[1]}
    if e[0] == 'k':
        return set()
    if e[0] == 'Q':
        return {e[1]} | occ(e[2])
    return set().union(*map(occ, e[1:]))


def is_term(t):
    return t[0] in 'vk' or (t[0] in TERMOPS and len(t) == 1 + TERMOPS[t[0]] and all(map(is_term, t[1:])))


def is_form(p):
    if p[0] == '=':
        return len(p) == 3 and is_term(p[1]) and is_term(p[2])
    if p[0] == 'A':
        return len(p) > 1 and all(map(is_term, p[1:]))
    if p[0] == 'Q':
        return is_form(p[2])
    return p[0] in FORMOPS and len(p) == 1 + FORMOPS[p[0]] and all(map(is_form, p[1:]))


n_pass = n_all = 0


def check(name, ok, text):
    global n_pass, n_all
    n_all += 1
    n_pass += bool(ok)
    print(name, 'PASS' if ok else 'FAIL', text)


T0 = [a, b, c, O, I]
T1 = T0 + [h(t) for h in (S, f1) for t in T0] + [g2(s, t) for s in T0 for t in T0]
P0 = [E(s, t) for s in T0 for t in T0]
P1 = [E(s, t) for s in T1 for t in T0] + [('A', t) for t in T1] + [('A', s, t) for s in T0 for t in T0]
F0 = P1 + [('~', p) for p in P0] + [Imp(p, q) for p in P0 for q in P0]          # no binder
FQ = [Q(x, p) for x in 'abc' for p in P0] + [Imp(p, Q(x, q)) for x in 'abc' for p in P0[:12] for q in P0[:12]]

# --- section 1
check('J01', all(is_term(put(t, {'a': u})) for t in T1 for u in T1)
      and all(is_form(put(p, {'a': u})) for p in F0 + FQ for u in T1),
      'kind is kept (function sign with two places, formulas with binders included): %d pairs'
      % (len(T1) ** 2 + len(F0 + FQ) * len(T1)))

# --- section 3, all maps on a,b,c with values in a small set
vals = [a, b, c, O, S(a), g2(a, b)]
maps = [dict(zip('abc', v)) for v in it.product(vals, repeat=3)]
some = [E(g2(a, S(b)), c), Imp(E(a, f1(c)), ('A', b, a)), ('~', E(b, S(S(a))))]
ok, cnt = True, 0
for m in maps[::5]:
    for n in maps[::7]:
        k = {x: put(m[x], n) for x in 'abc'}
        for e in some:
            cnt += 1
            ok &= put(put(e, m), n) == put(e, k)
check('J02', ok, 'substitution lemma of section 3 (%d cases)' % cnt)

# --- section 3, the hypothesis is sharp
ok, cnt = True, 0
for m in maps[::11]:
    for n in maps[::13]:
        for k in maps[::17]:
            for e in some:
                cnt += 1
                hyp = all(put(m[x], n) == k[x] for x in occ(e))
                ok &= hyp == (put(put(e, m), n) == put(e, k))
check('J03', ok, 'its hypothesis is necessary as well as sufficient (%d cases)' % cnt)


# --- section 4, done on written strings, not on trees: insert the text of F, then exchange the letter a in it
def text(e):
    if e[0] == 'v':
        return e[1]
    if e[0] == 'k':
        return str(e[1])
    if e[0] == 'A':
        return 'A[' + ','.join(map(text, e[1:])) + ']'
    return e[0] + '(' + ','.join(map(text, e[1:])) + ')'


def by_text(H, F, arg):
    """H holds the marks <0>, <1>, ... at the places of A"""
    out = H
    for i, t in enumerate(arg):
        step1 = text(F)
        step2 = ''.join(text(t) if ch == 'a' else ch for ch in step1)
        out = out.replace('<%d>' % i, step2)
    return out


def fill(H, F):
    if H[0] == 'A':
        return put(F, {'a': H[1]})
    if H[0] == '=':
        return H
    return (H[0],) + tuple(fill(x, F) for x in H[1:])


ok, cnt = True, 0
for F in F0[::3]:                                   # F may itself contain A, and t may contain a
    for t, u in it.product(T1[:15], repeat=2):
        cnt += 1
        tree = fill(Imp(('A', t), Imp(E(a, O), ('~', ('A', u)))), F)
        ok &= is_form(tree) and text(tree) == by_text('>(<0>,>(=(a,0),~(<1>)))', F, [t, u])
check('J04', ok, 'two steps on written text = direct insertion on trees, F with A in it too (%d cases)' % cnt)

ok = True
for F in P0:
    if 'a' in occ(F):
        want = Imp(put(F, {'a': O}), put(F, {'a': S(O)}))
        ok &= all(put(Imp(F, F), {'a': t}) != want for t in T1)
check('J05', ok, 'places A0 and A0\': no one later replacement of a serves both, for each small F containing a')

# --- section 5, exact range of the proviso, binders included (occurrence = free or bound)
ok, cnt = True, 0
for F in F0:
    if 'a' in occ(F):
        cnt += 1
        same = all(put(put(F, {'a': c}), {'c': t}) == put(F, {'a': t}) for t in (O, b, S(O)))
        ok &= same == ('c' not in occ(F))
check('J06', ok, 'binder-free F containing a: c serves for a exactly if c is not in F (%d F)' % cnt)
FQc = [F for F in FQ if 'c' not in occ(F)]
check('J07', all(put(put(F, {'a': c}), {'c': t}) == put(F, {'a': t}) for F in FQc for t in T1),
      'closing the gap: the same with binders, c not occurring free or bound (%d F)' % len(FQc))
F = Q('c', E(c, a))
check('J08', put(put(F, {'a': c}), {'c': O}) != put(F, {'a': O}), 'a bound c spoils it')
reach = {tuple(put(F, {'a': t}) for t in (O, I)) for F in P0}
check('J09', tuple(put(E(c, a), {'c': t}) for t in (O, I)) not in reach
      and all(tuple(put(G, {'c': t}) for t in (O, I)) in reach for G in P0 if 'a' not in occ(G)),
      'converse: G written with c comes from an F written with a if a is not in G, and need not otherwise')


# --- section 6, with formulas in which a does occur, as the page asks
def val(p):
    return p[1][1] == p[2][1] if p[0] == '=' else (not val(p[1])) or val(p[2])


num = [F for F in P0 if occ(F) == {'a'}]
check('J10', all(val(Imp(put(F, {'a': O}), put(F, {'a': O}))) for F in num)
      and not val(Imp(put(E(a, O), {'a': O}), put(E(a, I), {'a': O}))),
      'one formula at both places is correct; a=0 and a=1 at the place 0 are not')

# --- remark, two argument places
two = [F for F in P0 if occ(F) <= {'a', 'b'}] + [Imp(E(a, b), E(g2(b, a), a))]
T = [a, b, O, S(b), g2(a, b)]


def seq(F, s, t, x, y):
    return put(put(put(put(F, {'a': V(x)}), {'b': V(y)}), {x: s}), {y: t})


check('J11', all(seq(F, s, t, 'c', 'd') == put(F, {'a': s, 'b': t}) for F in two for s in T for t in T)
      and put(put(E(a, b), {'a': b}), {'b': O}) == E(O, O)
      and seq(E(a, b), d, O, 'c', 'd') != E(d, O),
      'one after the other works through c,d new to F and to the arguments; d in the first argument spoils it')


# --- with binders: well formed is not yet correct (capture)
def holds(p, env):
    if p[0] == '=':
        x, y = (env[t[1]] if t[0] == 'v' else t[1] for t in p[1:])
        return x == y
    if p[0] == 'Q':
        return all(holds(p[2], {**env, p[1]: i}) for i in (0, 1))
    return (not holds(p[1], env)) or holds(p[2], env)


def fillq(H, F):
    if H[0] == 'Q':
        return ('Q', H[1], fillq(H[2], F))
    if H[0] == 'A':
        return put(F, {'a': H[1]})
    return (H[0],) + tuple(fillq(x, F) for x in H[1:])


H = Imp(Q('b', ('A', b)), ('A', c))
valid = lambda p: all(holds(p, dict(zip('abc', v))) for v in it.product((0, 1), repeat=3))
bad = [F for F in P0 if not valid(fillq(H, F))]
check('J12', bad and all('b' in occ(F) for F in bad) and all(is_form(fillq(H, F)) for F in P0),
      '(b)Ab -> Ac: every result is a formula; incorrect ones arise only when F contains the bound b (%d of %d)'
      % (len(bad), len(P0)))
print(n_pass, 'of', n_all, 'pass')
