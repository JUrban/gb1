"""Checks for R184, R186, R187 (page 113; page 093 for R187). Self-contained."""
import itertools, random

# formulas: ('R',name,s,t) ('P',name,t) ('p',name) ('not',f) ('and'|'or'|'imp'|'iff',f,g) ('all'|'ex',v,f)
BIN = ('and', 'or', 'imp', 'iff')
def R(n, s, t): return ('R', n, s, t)
def imp(f, g): return ('imp', f, g)
def iff(f, g): return ('iff', f, g)
def AND(f, g): return ('and', f, g)

def free(f):
    k = f[0]
    if k == 'R': return {f[2], f[3]}
    if k == 'P': return {f[2]}
    if k == 'p': return set()
    if k == 'not': return free(f[1])
    if k in BIN: return free(f[1]) | free(f[2])
    return free(f[2]) - {f[1]}

def sub(f, x, t):
    """put t for the free occurrences of x; refuse capture"""
    k = f[0]
    s = lambda u: t if u == x else u
    if k == 'R': return ('R', f[1], s(f[2]), s(f[3]))
    if k == 'P': return ('P', f[1], s(f[2]))
    if k == 'p': return f
    if k == 'not': return ('not', sub(f[1], x, t))
    if k in BIN: return (k, sub(f[1], x, t), sub(f[2], x, t))
    if f[1] == x or x not in free(f[2]): return f
    assert f[1] != t, 'capture'
    return (k, f[1], sub(f[2], x, t))

def units(f, out):
    if f[0] == 'not': units(f[1], out)
    elif f[0] in BIN: units(f[1], out); units(f[2], out)
    else: out.add(f)

def val(f, v):
    k = f[0]
    if k == 'not': return not val(f[1], v)
    if k == 'and': return val(f[1], v) and val(f[2], v)
    if k == 'or': return val(f[1], v) or val(f[2], v)
    if k == 'imp': return (not val(f[1], v)) or val(f[2], v)
    if k == 'iff': return val(f[1], v) == val(f[2], v)
    return v[f]

def simp(f, v):
    """value of f under a partial assignment: True, False or None"""
    k = f[0]
    if k not in BIN and k != 'not': return v.get(f)
    g = simp(f[1], v)
    if k == 'not': return None if g is None else not g
    h = simp(f[2], v)
    if k == 'and': return False if (g is False or h is False) else (True if g and h else None)
    if k == 'or': return True if (g or h) else (False if (g is False and h is False) else None)
    if k == 'imp': return True if (g is False or h) else (False if (g and h is False) else None)
    return None if g is None or h is None else g == h

def follows(prem, concl):
    """decide the propositional step by splitting on the units; no assignment makes premises true, conclusion false"""
    blocks = set()      # sides of equivalences in the premises are taken as single letters (a sound abstraction)
    for p in prem:
        q = p[2] if p[0] == 'imp' else p
        if q[0] == 'iff': blocks |= {q[1], q[2]}
    def ab(f):
        if f in blocks: return ('p', f)
        if f[0] == 'not': return ('not', ab(f[1]))
        if f[0] in BIN: return (f[0], ab(f[1]), ab(f[2]))
        return f
    prem, concl = [ab(p) for p in prem], ab(concl)
    u = set()
    for g in prem + [concl]: units(g, u)
    u = sorted(u, key=repr)
    left = [20000]
    def go(v, i):
        left[0] -= 1
        assert left[0] > 0
        c = simp(concl, v)
        if c is True: return True
        ps = [simp(p, v) for p in prem]
        if False in ps: return True
        if c is False and all(ps): return False
        while u[i] in v: i += 1
        for bit in (True, False):
            v[u[i]] = bit
            ok = go(v, i + 1)
            del v[u[i]]
            if not ok: return False
        return True
    return go({}, 0)

def check(proof, axioms):
    """proof: list of (formula, rule, data). Every line is verified from the rule alone."""
    done = []
    for f, rule, d in proof:
        if rule == 'prop':            # propositional calculus with detachment (decided by tables)
            ok = follows([done[i] for i in d], f)
        elif rule == 'ax':            # substitution into one of the given axioms
            name, m = d
            g = axioms[name]
            tmp = {v: '#%s' % v for v in m}
            for v in m: g = sub(g, v, tmp[v])
            for v in m: g = sub(g, tmp[v], m[v])
            ok = f == g
        elif rule == 'repl':          # a=b -> (A(a) -> A(b)) for the relation rel, A(z) := body
            rel, a, b, z, body = d
            ok = f == imp(R(rel, a, b), imp(sub(body, z, a), sub(body, z, b)))
        elif rule == 'all-ax':        # (y)F -> F(t)
            y, body, t = d
            ok = f == imp(('all', y, body), sub(body, y, t))
        elif rule == 'ex-ax':         # F(t) -> (Ey)F
            y, body, t = d
            ok = f == imp(sub(body, y, t), ('ex', y, body))
        elif rule == 'all-rule':      # S -> F(y)  gives  S -> (y)F, y not free in S
            i, y = d
            g = done[i]
            ok = g[0] == 'imp' and y not in free(g[1]) and f == imp(g[1], ('all', y, g[2]))
        elif rule == 'ex-rule':       # F(y) -> S  gives  (Ey)F -> S, y not free in S
            i, y = d
            g = done[i]
            ok = g[0] == 'imp' and y not in free(g[2]) and f == imp(('ex', y, g[1]), g[2])
        else:
            ok = False
        if not ok: return False
        done.append(f)
    return True

LAWS = {'refl': R('E', 'u', 'u'),
        'sym': imp(R('E', 'u', 'v'), R('E', 'v', 'u')),
        'trans': imp(AND(R('E', 'u', 'v'), R('E', 'v', 'w')), R('E', 'u', 'w'))}

def derive(F, x, a='a', b='b'):
    """derivation of E(a,b) -> (F(a) <-> F(b)) from the three laws, by induction on F"""
    P = []
    H = R('E', a, b)
    def add(f, rule, d=()):
        P.append((f, rule, d)); return len(P) - 1
    def ax(name, **m):
        g = LAWS[name]
        for v in m: g = sub(g, v, m[v])
        return add(g, 'ax', (name, m))
    def go(G):
        Ga, Gb = sub(G, x, a), sub(G, x, b)
        goal = imp(H, iff(Ga, Gb))
        if x not in free(G):
            return add(goal, 'prop', [])
        k = G[0]
        if k == 'R':
            s, t = G[2], G[3]
            if s == x and t == x:
                return add(goal, 'prop', [ax('refl', u=a), ax('refl', u=b)])
            ab = ax('sym', u=a, v=b)
            if s == x:
                l = [ab, ax('trans', u=b, v=a, w=t), ax('trans', u=a, v=b, w=t)]
            else:
                l = [ab, ax('trans', u=s, v=a, w=b), ax('trans', u=s, v=b, w=a)]
            return add(goal, 'prop', l)
        if k == 'not': return add(goal, 'prop', [go(G[1])])
        if k in BIN:
            i = go(G[1]); j = go(G[2])
            return add(goal, 'prop', [i, j])
        y, body = G[1], G[2]
        assert y not in (a, b)
        ih = go(body)
        ba, bb = sub(body, x, a), sub(body, x, b)
        ends = []
        for one, two in ((ba, bb), (bb, ba)):
            if k == 'all':
                i = add(imp(('all', y, one), one), 'all-ax', (y, one, y))
                j = add(imp(AND(H, ('all', y, one)), two), 'prop', [ih, i])
                ends.append(add(imp(AND(H, ('all', y, one)), ('all', y, two)), 'all-rule', (j, y)))
            else:
                i = add(imp(two, ('ex', y, two)), 'ex-ax', (y, two, y))
                j = add(imp(one, imp(H, ('ex', y, two))), 'prop', [ih, i])
                ends.append(add(imp(('ex', y, one), imp(H, ('ex', y, two))), 'ex-rule', (j, y)))
        return add(goal, 'prop', ends)
    i = go(F)
    add(imp(H, imp(sub(F, x, a), sub(F, x, b))), 'prop', [i])
    return P

TERMS = ('x', 'y', 'c')
ATOMS = [R('E', s, t) for s in TERMS for t in TERMS] + [('p', 'S')]

def formulas(n):
    """all formulas with exactly n connectives/quantifiers"""
    if n == 0: yield from ATOMS; return
    for g in formulas(n - 1):
        yield ('not', g)
        for k in ('all', 'ex'):
            for v in ('x', 'y'): yield (k, v, g)
    for i in range(n):
        left = list(formulas(i))
        for h in formulas(n - 1 - i):
            for g in left:
                for k in BIN: yield (k, g, h)

def rand(d, rng):
    if d == 0 or rng.random() < .15:
        return R('E', rng.choice(('x', 'y', 'z', 'c')), rng.choice(('x', 'y', 'z', 'c')))
    k = rng.choice(('not', 'and', 'or', 'imp', 'iff', 'all', 'ex', 'all', 'ex'))
    if k == 'not': return (k, rand(d - 1, rng))
    if k in BIN: return (k, rand(d - 1, rng), rand(d - 1, rng))
    return (k, rng.choice(('x', 'y', 'z')), rand(d - 1, rng))

N = 0
def report(ok, text):
    global N
    N += 1
    print('K%02d %s %s' % (N, 'PASS' if ok else 'FAIL', text))

# ---- R184 -------------------------------------------------------------
def r184():
    ax = {'r1': R('=', 'u', 'u'), 'r2': R('~', 'u', 'u')}
    proofs = []
    for one, two, n1, n2 in (('=', '~', 'r1', 'r2'), ('~', '=', 'r2', 'r1')):
        body = R(two, 'a', 'z')
        proofs.append([
            (imp(R(one, 'a', 'b'), imp(R(two, 'a', 'a'), R(two, 'a', 'b'))), 'repl', (one, 'a', 'b', 'z', body)),
            (R(two, 'a', 'a'), 'ax', (n2, {'u': 'a'})),
            (imp(R(one, 'a', 'b'), R(two, 'a', 'b')), 'prop', [0, 1])])
    report(all(check(p, ax) for p in proofs),
           'R184 derivation: two relations that both obey the two axioms imply each other (substitution, detachment)')
    bad = [proofs[0][0], (imp(R('=', 'a', 'b'), R('~', 'a', 'b')), 'prop', [0])]
    report(not check(bad, ax), 'R184 the checker rejects the same derivation without reflexivity of the second relation')
    ok = True; only_second = True; empty_ok = False
    for n in (1, 2, 3, 4):
        D = range(n)
        pairs = [(i, j) for i in D for j in D]
        preds = [{i for i in D if m >> i & 1} for m in range(2 ** n)]
        for m in range(2 ** len(pairs)):
            E = {p for k, p in enumerate(pairs) if m >> k & 1}
            second = all(j in A for (i, j) in E for A in preds if i in A)
            first = all((i, i) in E for i in D)
            ident = E == {(i, i) for i in D}
            ok &= (first and second) == ident
            if second: only_second &= all(i == j for i, j in E)
            if second and not E: empty_ok = True
    report(ok, 'R184 all relations on 1..4 things, all predicates: both axioms hold exactly of identity')
    report(only_second and empty_ok, 'R184 second axiom alone gives only sub-relations of identity (the empty one too): both are needed')
    E = {(i, j) for i in (0, 1) for j in (0, 1)}
    A_all = [set(), {0, 1}]
    report(all((i, i) in E for i in (0, 1)) and all(j in A for i, j in E for A in A_all if i in A) and (0, 1) in E,
           'R184 with the predicates restricted to empty and universal, another relation passes: all A is needed')

# ---- R186 -------------------------------------------------------------
def r186():
    cnt = 0; ok = True
    for n in (0, 1, 2):
        for F in formulas(n):
            P = derive(F, 'x')
            ok &= check(P, LAWS) and P[-1][0] == imp(R('E', 'a', 'b'), imp(sub(F, 'x', 'a'), sub(F, 'x', 'b')))
            cnt += 1
            if not ok: break
    report(ok, 'R186 derivation of E(a,b)->(F(a)->F(b)) built and checked for all %d formulas with up to 2 operators' % cnt)
    rng = random.Random(1); ok = True
    for _ in range(1500):
        F = rand(5, rng)
        ok &= check(derive(F, 'x'), LAWS)
    report(ok, 'R186 the same for 1500 random formulas of depth up to 5')
    F = ('all', 'y', R('E', 'x', 'y'))
    P = derive(F, 'x')
    weak = {k: v for k, v in LAWS.items() if k != 'sym'}; weak['sym'] = R('E', 'u', 'u')
    report(check(P, LAWS) and not check(P, weak), 'R186 the checker rejects the derivation when symmetry is taken away')
    D = (0, 1); E = {(i, j) for i in D for j in D}; Pr = {0}
    equiv = (all((i, i) in E for i in D) and all((j, i) in E for i, j in E)
             and all((i, l) in E for i, j in E for k, l in E if j == k))
    report(equiv and (0, 1) in E and 0 in Pr and 1 not in Pr,
           'R186 a further predicate: two things, E total, P only of the first; the three laws hold, P(a)->P(b) fails')
    D = (0, 1, 2); E = {(i, i) for i in D} | {(1, 2), (2, 1)}; succ = {0: 0, 1: 0, 2: 1}
    equiv = all((j, i) in E for i, j in E) and all((i, l) in E for i, j in E for k, l in E if j == k)
    report(equiv and (1, 2) in E and (succ[1], succ[2]) not in E,
           'R186 an operation sign and no other relation: E(a,b) without E(a\',b\'), so operations must be excluded')

# ---- R187 -------------------------------------------------------------
def r187():
    ok = True; none = True; two = True
    for n in range(1, 7):
        D = range(n)
        for m in range(2 ** n):
            A = {i for i in D if m >> i & 1}
            sol = any(i in A for i in D) and all(i == j for i in A for j in A)
            good = [v for v in D if v in A]     # values of the new term that make A(term) true
            if sol: ok &= len(good) == 1
            if not A: none &= good == []
            if len(A) > 1: two &= len(good) > 1
    report(ok, 'R187 domains 1..6: under Sol(A) exactly one value of the new term satisfies A(term)')
    report(none and two, 'R187 without Sol(A): no value if A is empty, several if A holds of two things')

r184(); r186(); r187()
