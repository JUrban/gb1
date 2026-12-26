"""Referee's own checks (J..), written without the first reader's code, except J12/J13, which probe his K23/K22."""
import itertools, random, sys, os

def table(n):
    return itertools.product((False, True), repeat=n)
I = lambda p, q: (not p) or q

# J01-J03: the three main identities, by truth tables
def id_E2(): return all(I(P, I(I(P, Q), I(I(Q, I(P, M)), M))) for P, Q, M in table(3))
def id_E3(): return all(I(I(D and not C, B), I(I(B and C, D), I(I(not D, I(not C, N)), I(I(not B, I(C, N)), I(I(B, I(D, N)), N))))) for D, B, C, N in table(4))
def G(F, E, a2, a3): return I(F, a2) and ((F and E) or not a3)
def e3(a1, a2, a3, F, E, Bp, Ba): return I(I(a1, Bp), I(I(E, I(Bp, Ba)), I(I(not F, Ba), I(G(F, E, a2, a3), Ba))))
def e7(a2, a3, a4, a5, F, E, N): return I(I(G(F, E, a2, a3), a4), I(I(F, N), I(I(a5, N), N)))
def j03(): return all(e3(a, a, a, F, E, Bp, Ba) for a, F, E, Bp, Ba in table(5)) and all(e7(a, a, a, a, F, E, N) for a, F, E, N in table(4))

# J04: E3, every split of the four D places and four B places into letters other than none breaks (6)
def parts(k):
    if k == 0: yield (); return
    for q in parts(k - 1):
        for c in range(max(q, default=-1) + 2): yield q + (c,)
def j04():
    def six(D, B, C, N):
        d1, d2, d3, d4 = D; b1, b2, b3, b4 = B
        return I(I(d1 and not C, b1), I(I(b2 and C, d2), I(I(not d3, I(not C, N)), I(I(not b3, I(C, N)), I(I(b4, I(d4, N)), N)))))
    good = []
    for p in parts(4):
        for q in parts(4):
            n, m = max(p) + 1, max(q) + 1
            if all(six([v[i] for i in p], [w[i] for i in q], C, N) for v in table(n) for w in table(m) for C, N in table(2)): good.append((p, q))
    return good == [((0,) * 4, (0,) * 4)]
# J05: E6, only the unsplit choice keeps (3) and (7)
def j05():
    good = []
    for p in parts(5):
        n = max(p) + 1
        if all(e3(*[v[p[i]] for i in range(3)], F, E, x, y) for v in table(n) for F, E, x, y in table(4)) and \
           all(e7(*[v[p[i]] for i in range(1, 5)], F, E, N) for v in table(n) for F, E, N in table(3)): good.append(p)
    return good == [(0,) * 5]

# J06: E2 evaluated from the statement: no finite X,Y inside 0..8 make all starting formulas right
def subsets(n):
    for k in range(1, n + 1):
        yield from (set(c) for c in itertools.combinations(range(n), k))
def j06():
    S = list(subsets(9))
    for X in S:
        for Y in S:
            A = all((x + 1) in Y for x in X)
            ok = all((x + 1) in Y for x in X)                                   # x'=x' -> (Ew)w=x'
            ok = ok and I(A, 1 in Y) and all(I(A, (y + 1) in Y) for y in Y)
            if ok: return False
    return True
# J07: E6 and E3, E1: least closed lists grow without bound
def grow(step, start, rounds=30):
    L = start
    for r in range(rounds):
        new = step(L)
        if new == L: return False
        L = new
    return True
def j07():
    z = lambda s: s or {0}
    e6 = grow(lambda A: A | {a + 1 for a in z(A)}, set())
    e3_ = grow(lambda L: (L[0] | {a + 1 for a in z(L[1])}, L[1] | {y + 1 for y in z(L[0])}), (set(), set()))
    return e6 and e3_

# ---- own model of Lemma 2.  terms: ('0',) ('s',t) ('c',B) ; B has the hole ('h',k), k = nesting level
# formulas: ('eq',t,u) ('not',F) ('imp',F,G) ('ex',k,F)
Z = ('0',)
def S(t): return ('s', t)
def sub(e, k, t):
    if e == ('h', k): return t
    if e[0] == 'c' or e == Z: return e                       # names are closed
    if e[0] == 'h': return e
    if e[0] == 'ex': return ('ex', e[1], sub(e[2], k, t))
    return (e[0],) + tuple(sub(x, k, t) for x in e[1:])
def put(e, c, t):
    if e == c: return t
    return tuple(put(x, c, t) if isinstance(x, tuple) else x for x in e)
def rank(F):
    if F[0] == 'ex': return 1 + rank(F[2])
    if F[0] in ('not', 'imp'): return max(rank(x) for x in F[1:])
    return 0
def inside(c, e): return any(isinstance(x, tuple) and (x == c or inside(c, x)) for x in e[1:])
# a line: ('S', E) or ('K', E, t) or ('N', F),  E = ('ex',k,B)
def body(E, t): return sub(E[2], E[1], t)
def form(l):
    if l[0] == 'N': return l[1]
    E = l[1]
    return ('imp', E, body(E, ('c', E))) if l[0] == 'S' else ('imp', body(E, l[2]), E)
def atoms(F, out):
    if F[0] == 'not': atoms(F[1], out)
    elif F[0] == 'imp': atoms(F[1], out); atoms(F[2], out)
    else: out.add(F)
def ev(F, v):
    if F[0] == 'not': return not ev(F[1], v)
    if F[0] == 'imp': return (not ev(F[1], v)) or ev(F[2], v)
    return v[F]
def follows(P, N):
    fs = list(P) + [('not', N)]
    def peval(F, v):
        if F[0] == 'not':
            x = peval(F[1], v); return None if x is None else not x
        if F[0] == 'imp':
            x, y = peval(F[1], v), peval(F[2], v)
            if x is False or y is True: return True
            if x is True and y is False: return False
            return None
        return v.get(F)
    def sat(v):
        und = None
        for f in fs:
            r = peval(f, v)
            if r is False: return False
            if r is None: und = f
        if und is None: return True
        A = set(); atoms(und, A)
        a = next(x for x in A if x not in v)
        return sat({**v, a: True}) or sat({**v, a: False})
    return not sat({})
def put_line(l, c, t):
    if l[0] == 'N': return ('N', put(l[1], c, t))
    if l[0] == 'S': return ('S', put(l[1], c, t))
    return ('K', put(l[1], c, t), put(l[2], c, t))
END = ('eq', Z, S(Z))
STATS = {'sets': 0, 'rounds': 0, 'rank3': 0, 'selfterm': 0}
def make(r):
    D, q = set(), []
    def term(cs):
        return r.choice([Z, S(Z)] + cs + [S(c) for c in cs])
    def qf(h, cs):
        t = term(cs); x = ('h', h)
        return r.choice([('eq', x, t), ('not', ('eq', x, t)), ('imp', ('eq', x, t), ('eq', t, Z))])
    cs = []
    for _ in range(r.randint(1, 3)):
        depth = r.choice([1, 2, 3, 3, 3]); F = qf(1, cs)
        for k in range(2, depth + 1):
            X = ('ex', k - 1, F)
            F = r.choice([X, ('not', X), ('imp', X, ('eq', ('h', k), Z)), ('imp', ('eq', ('h', k), term(cs)), X)])
        E = ('ex', depth, F)
        todo = [E]
        while todo:
            E = todo.pop(); c = ('c', E); D.add(('S', E))
            for t in [term(cs)] + ([S(c)] if r.random() < .6 else []):
                D.add(('K', E, t))
            for t in [c] + sorted((l[2] for l in D if l[0] == 'K' and l[1] == E), key=repr):
                G_ = body(E, t)
                while G_[0] in ('not', 'imp'): G_ = G_[1]
                if G_[0] == 'ex': todo.append(G_)
                else: q.append(G_)
            cs.append(c)
    for _ in range(6):
        a, b = r.choice(q), r.choice(q)
        D.add(('N', r.choice([a, ('not', a), ('imp', a, b), ('imp', a, ('not', b))])))
    return D
def lemma2():
    r = random.Random(7); bad = 0
    for _ in range(6000):
        if STATS['sets'] >= 120: break
        D = make(r)
        if len(D) > 40 or not follows([form(l) for l in D], END): continue
        for l in sorted(D, key=repr):
            if follows([form(m) for m in D - {l}], END): D = D - {l}
        if not any(l[0] != 'N' for l in D): continue
        STATS['sets'] += 1
        for _round in range(12):
            have = {l[1] for l in D if l[0] != 'N'}
            if not have: break
            n = max(map(rank, have)); top = [E for E in have if rank(E) == n]
            E = sorted([E for E in top if not any(inside(('c', E), F) for F in top)], key=repr)[0]
            c = ('c', E); ts = sorted((l[2] for l in D if l[0] == 'K' and l[1] == E), key=repr)
            D0 = {l for l in D if l[0] == 'N' or l[1] != E}
            f0 = [form(l) for l in D0]
            B = lambda t: body(E, t)
            if not follows(f0 + [('imp', B(t), B(c)) for t in ts], END): return 'step1'
            if not follows(f0 + [('not', B(t)) for t in ts], END): return 'step2'
            new = set(D0)
            for t in ts:
                Dt = {put_line(l, c, t) for l in D0}
                if not follows([form(l) for l in Dt] + [B(t)], END): return 'step3'
                new |= Dt
                STATS['selfterm'] += t == c or inside(c, t)
            if not follows([form(l) for l in new], END): return 'step4'
            after = {l[1] for l in new if l[0] != 'N'}
            if {F for F in after if rank(F) >= n} != set(top) - {E}: return 'step5'
            STATS['rounds'] += 1; STATS['rank3'] += n >= 3
            D = new
            if len(D) > 120: break
    return 'ok'

# J09: equality axiom with a quantified formula: equivalence induction (both directions) by S, K, N
def j09():
    r = random.Random(3)
    def fm(k):
        if k == 0: return ('eq', ('h', 9), r.choice([Z, S(Z), ('h', 1), ('h', 2)]))
        X = ('ex', k, fm(k - 1))
        return r.choice([X, ('not', X), ('imp', X, fm(k - 1)), ('imp', fm(k - 1), X)])
    t, u = ('c', ('ex', 1, ('eq', ('h', 1), Z))), S(Z)
    def close(F, bound):                       # holes not bound become 0
        for k in (1, 2):
            if k not in bound:
                if F == ('h', k): return Z
        if F[0] == 'ex': return ('ex', F[1], close(F[2], bound | {F[1]}))
        if F[0] in ('c', '0', 'h'): return F
        return (F[0],) + tuple(close(x, bound) for x in F[1:])
    def build(K, D):
        if K[0] in ('not', 'imp'):
            for x in K[1:]: build(x, D)
        elif K[0] == 'eq':
            a, b = sub(K, 9, t), sub(K, 9, u); e = ('eq', t, u)
            D |= {('N', ('imp', e, ('imp', a, b))), ('N', ('imp', e, ('imp', b, a)))}
        else:
            for a, b in ((t, u), (u, t)):
                E, E2 = sub(K, 9, a), sub(K, 9, b); c = ('c', E)
                D |= {('S', E), ('K', E2, c)}
                build(sub(K[2], K[1], c), D)
    for _ in range(150):
        K = close(fm(2), set()); D = set(); build(K, D)
        for x, y in ((t, u), (u, t)):
            goal = ('imp', ('eq', t, u), ('imp', sub(K, 9, x), sub(K, 9, y)))
            if not follows([form(l) for l in D], goal): return False
    return True

# J12/J13: probes of the first reader's K23 and K22
def first_reader():
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(here, '..', 'proof', 'checks'))
    import importlib.util
    sp = importlib.util.spec_from_file_location('first', os.path.join(here, '..', 'proof', 'checks', 'run_all.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
def j12():
    """are there quantifiers in one starting identity that the figure joins but that carry different raw marks (K23 looks at raw marks only)?"""
    m = first_reader(); found = 0
    for tree in (m.E1, m.E2, m.E3):
        p = m.Proof(tree)
        for F, _, q in p.starts:
            if q: continue
            ids = [i for i in m.marks(F)]
            found += len({i for i in ids}) - len({p.find(i) for i in ids})
    return found

if __name__ == "__main__":
    def out(n, ok, w): print(n, 'PASS' if ok else 'FAIL', w)
    out('J01', id_E2(), 'main identity of E2 by truth table')
    out('J02', id_E3(), '(6) of E3 is an identity')
    out('J03', j03(), '(3) and (7) of E6 are identities')
    out('J04', j04(), 'E3: of all splittings of the D places and B places of (6) only the unsplit one is an identity')
    out('J05', j05(), 'E6: of all 52 splittings of A1..A5 only the unsplit one keeps (3) and (7)')
    out('J06', j06(), 'E2: no X, Y inside {0..8} make the starting formulas right')
    out('J07', j07(), 'E6 and E3: closing the lists still grows after 30 rounds')
    res = lemma2()
    out('J08', res == 'ok' and STATS['rank3'] > 0 and STATS['selfterm'] > 0, 'Lemma 2, steps 1-5, own model, ranks up to 3: %s %s' % (res, STATS))
    out('J09', j09(), 'equality axiom with nested quantifiers follows from S, K, N (150 random formulas, both directions)')
    def remark(F, p):
        if F[0] in ('all', 'ex'): return (F[0], F[1], remark(F[2], p), p.find(F[3]))
        return (F[0],) + tuple(remark(z, p) if isinstance(z, tuple) else z for z in F[1:])
    m = first_reader(); ok = all(m.forced(remark(F, p)) for t in (m.E1, m.E2, m.E3) for p in [m.Proof(t)] for F, _, q in p.starts if not q)
    out('J11', ok, 'K23 repeated with the marks as the figure joins them (%d places K23 did not join): still no splitting' % j12())
