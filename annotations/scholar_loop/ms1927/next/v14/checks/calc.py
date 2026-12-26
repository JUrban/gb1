"""The calculus of pages 76, 86-87, 91, 98-99 with bound variables, and the removal of free variables.
Terms   ('v',x) ('h',i) hole  ('0',) ('s',t) ('d',t) ('eps',x,F);  ('b',k) bound place in the nameless form.
Formulas ('=',t,u) ('P',A,args) ('~',F) ('>',F,G) ('&',F,G) ('|',F,G) ('all',x,F) ('ex',x,F).
A substitution is a triple (ind, frm, closed): ind x -> term, frm A -> formula with holes; closed: every variable not
named goes to 0, every formula variable not named to 0=0 (the "special replacement")."""
import random
BIND = ('all', 'ex', 'eps'); Z = ('0',); T0 = ('=', Z, Z)
class Capture(Exception): pass
def V(x): return ('v', x)
def P(A, *a): return ('P', A, tuple(a))
def imp(a, b): return ('>', a, b)

def free(F, bd=frozenset(), out=None):
    """free variables: (individual, formula variables)"""
    out = (set(), set()) if out is None else out
    k = F[0]
    if k == 'v':
        if F[1] not in bd: out[0].add(F[1])
    elif k in BIND: free(F[2], bd | {F[1]}, out)
    elif k == 'P':
        out[1].add(F[1])
        for t in F[2]: free(t, bd, out)
    elif k not in ('h', 'b', '0'):
        for t in F[1:]: free(t, bd, out)
    return out
def closed(F): a, b = free(F); return not a and not b
def size(F): return 1 + sum(size(x) for x in (F[2] if F[0] == 'P' else F[1:]) if isinstance(x, tuple))

def fill(phi, args, bd=frozenset()):
    """put args for the holes; a free variable of an argument must not be caught (written form)"""
    k = phi[0]
    if k == 'h':
        t = args[phi[1]]()                  # worked out only where it really stands: what is dropped cannot be caught
        if free(t)[0] & bd: raise Capture
        return t
    if k in ('v', '0', 'b'): return phi
    if k in BIND: return (k, phi[1], fill(phi[2], args, bd | {phi[1]}))
    if k == 'P': return ('P', phi[1], tuple(fill(t, args, bd) for t in phi[2]))
    return (k,) + tuple(fill(t, args, bd) for t in phi[1:])
def raw(F, S, bd=frozenset()):
    """substitution letter by letter, as on paper; Capture if a variable of an inserted piece is caught"""
    ind, frm, cl = S; k = F[0]
    if k == 'v':
        if F[1] in bd: return F
        t = ind.get(F[1], Z if cl else F)
        if free(t)[0] & bd and t != F: raise Capture
        return t
    if k in ('h', '0'): return F
    if k in BIND: return (k, F[1], raw(F[2], S, bd | {F[1]}))
    if k == 'P':
        if F[1] in frm:
            phi = frm[F[1]]
            if free(phi)[0] & bd: raise Capture
            return fill(phi, [lambda t=t: raw(t, S, bd) for t in F[2]])
        return T0 if cl else ('P', F[1], tuple(raw(t, S, bd) for t in F[2]))
    return (k,) + tuple(raw(t, S, bd) for t in F[1:])
def comp(r, s, f=raw):
    """first r, then s, as one substitution"""
    def g(t, s, d):          # a value in which a letter would be caught never stands in an admissible result: put d for it
        try: return f(t, s)
        except Capture: return d
    ind = {x: g(t, s, Z) for x, t in r[0].items()}; frm = {A: g(t, s, T0) for A, t in r[1].items()}
    for x, t in s[0].items(): ind.setdefault(x, t)
    for A, t in s[1].items(): frm.setdefault(A, t)
    return ind, frm, r[2] or s[2]

# --- second implementation: nameless, blind to the letters of bound variables, always possible
def nl(F, env=()):
    k = F[0]
    if k == 'v': return ('b', env.index(F[1])) if F[1] in env else F
    if k in ('h', '0', 'b'): return F
    if k in BIND: return (k, '', nl(F[2], (F[1],) + env))
    if k == 'P': return ('P', F[1], tuple(nl(t, env) for t in F[2]))
    return (k,) + tuple(nl(t, env) for t in F[1:])
def shift(F, d, c=0):
    k = F[0]
    if k == 'b': return ('b', F[1] + d) if F[1] >= c else F
    if k in ('v', 'h', '0'): return F
    if k in BIND: return (k, '', shift(F[2], d, c + 1))
    if k == 'P': return ('P', F[1], tuple(shift(t, d, c) for t in F[2]))
    return (k,) + tuple(shift(t, d, c) for t in F[1:])
def nfill(phi, args, d=0):
    k = phi[0]
    if k == 'h': return shift(args[phi[1]], d)
    if k in ('v', '0', 'b'): return phi
    if k in BIND: return (k, '', nfill(phi[2], args, d + 1))
    if k == 'P': return ('P', phi[1], tuple(nfill(t, args, d) for t in phi[2]))
    return (k,) + tuple(nfill(t, args, d) for t in phi[1:])
def nsub(F, S):
    ind, frm, cl = S; k = F[0]
    if k == 'v': return ind.get(F[1], Z if cl else F)
    if k in ('h', '0', 'b'): return F
    if k in BIND: return (k, '', nsub(F[2], S))
    if k == 'P':
        a = tuple(nsub(t, S) for t in F[2])
        return nfill(frm[F[1]], a) if F[1] in frm else (T0 if cl else ('P', F[1], a))
    return (k,) + tuple(nsub(t, S) for t in F[1:])
def nS(S): return {x: nl(t) for x, t in S[0].items()}, {A: nl(t) for A, t in S[1].items()}, S[2]
def bindv(F, a, d=0):
    """nameless body in which the free variable a becomes the bound place"""
    k = F[0]
    if k == 'v': return ('b', d) if F[1] == a else F
    if k in ('h', '0', 'b'): return F
    if k in BIND: return (k, '', bindv(F[2], a, d + 1))
    if k == 'P': return ('P', F[1], tuple(bindv(t, a, d) for t in F[2]))
    return (k,) + tuple(bindv(t, a, d) for t in F[1:])

# --- axioms (formulas, not schemata) and proof trees
a, b = V('a'), V('b'); A, B, C = P('A'), P('B'), P('C'); H = lambda t: P('F', t)
e = ('eps', 'a', H(a)); ne = ('eps', 'a', ('~', H(a)))
AX = {'K': imp(A, imp(B, A)), 'S': imp(imp(A, imp(B, C)), imp(imp(A, B), imp(A, C))),
      '&1': imp(('&', A, B), A), '&2': imp(('&', A, B), B), '&': imp(A, imp(B, ('&', A, B))),
      '|1': imp(A, ('|', A, B)), '~': imp(('~', A), imp(A, B)),
      'all': imp(('all', 'a', H(a)), H(b)), 'ex': imp(H(b), ('ex', 'a', H(a))),
      'refl': ('=', a, a), 'eq': imp(('=', a, b), imp(H(a), H(b))),
      'succ': ('~', ('=', ('s', a), Z)), 'delta': ('=', ('d', ('s', a)), a),
      'eps1': imp(H(b), H(e)), 'eps3': imp(('~', ('=', e, Z)), H(e)),
      'epsE': imp(H(e), ('ex', 'a', H(a))), 'epsA': imp(H(ne), ('all', 'a', H(a)))}
class N:
    __slots__ = ('kind', 'f', 'up', 'x')
    def __init__(s, kind, f, up=(), x=None): s.kind, s.f, s.up, s.x = kind, f, tuple(up), x
def ax(n): return N('ax', AX[n], (), n)
def sub(p, ind=None, frm=None):
    S = (ind or {}, frm or {}, False); return N('sub', raw(p.f, S), [p], S)
def mp(p, q):
    assert q.f[0] == '>' and q.f[1] == p.f; return N('mp', q.f[2], [p, q])
def gen(p, x, q='all'):
    F, G = p.f[1:]
    if q == 'all': assert x not in free(F)[0]; return N('gen', imp(F, ('all', x, G)), [p], (x, q))
    assert x not in free(G)[0]; return N('gen', imp(('ex', x, F), G), [p], (x, q))
def ren(p, F): assert nl(F) == nl(p.f); return N('ren', F, [p])
def ind(p0, p1, x):
    """K0, Kx -> Kx' / Kx"""
    F = p1.f[1]; assert p0.f == raw(F, ({x: Z}, {}, False)) and p1.f[2] == raw(F, ({x: ('s', V(x))}, {}, False))
    return N('ind', F, [p0, p1], x)
def rep(p): return N('rep', p.f, [p])
def walk(p):
    yield p
    for q in p.up: yield from walk(q)
def check(p):
    """every step again, by the rules alone"""
    for n in walk(p):
        k = n.kind; u = [q.f for q in n.up]
        if k == 'ax': ok = n.f == AX[n.x]
        elif k == 'sub': ok = n.f == raw(u[0], n.x)
        elif k == 'mp': ok = u[1] == ('>', u[0], n.f)
        elif k == 'rep': ok = n.f == u[0]
        elif k == 'ren': ok = nl(n.f) == nl(u[0])
        elif k == 'ind': ok = u == [raw(n.f, ({n.x: Z}, {}, False)), imp(n.f, raw(n.f, ({n.x: ('s', V(n.x))}, {}, False)))]
        else:
            x, q = n.x; F, G = u[0][1:]; ok = u[0][0] == '>'
            ok &= (n.f == imp(F, ('all', x, G)) and x not in free(F)[0]) if q == 'all' else \
                  (n.f == imp(('ex', x, F), G) and x not in free(G)[0])
        if not ok: return False
    return True

# --- page 88 r03-r08 for the end piece: a rule for the quantifiers is an obstacle, there we stop
def close(p, S, f=raw):
    """end piece without free variables. f=raw: as on paper; f=nsub: nameless (S and formulas nameless)."""
    F = p.f if f is raw else nl(p.f)
    if p.kind == 'ax': return N('inst', f(F, S), (), (p.x, S))
    if p.kind == 'sub': return close(p.up[0], comp(p.x if f is raw else nS(p.x), S, f), f)
    if p.kind in ('rep', 'ren'):
        assert p.kind == 'rep' or f is nsub
        return close(p.up[0], S, f)
    if p.kind == 'mp': return N('mp', f(F, S), [close(q, S, f) for q in p.up])
    if p.kind == 'ind':
        x, up = p.x, p.up[1]; Sx = ({**S[0], x: V(x)}, S[1], True)
        return N('indo', f(F, S), [close(p.up[0], S, f)], (x, S[0].get(x, Z), f(up.f if f is raw else nl(up.f), Sx), up, S))
    x, q = p.x; Sx = ({**S[0], x: V(x)}, S[1], True)
    return N('obst', f(F, S), (), (x, q, f(p.up[0].f if f is raw else nl(p.up[0].f), Sx), p.up[0], S))
def good(E, f=raw):
    """the end piece: closed, detachments in order, leaves instances of axioms, obstacles still the rule"""
    o = (lambda F: F) if f is raw else nl
    for n in walk(E):
        if not closed(n.f): return 'open'
        if n.kind == 'mp' and n.up[1].f != ('>', n.up[0].f, n.f): return 'mp'
        if n.kind == 'inst':
            m, S = n.x; Sn = nS(S)
            if not all(closed(t) for t in [*S[0].values(), *S[1].values()]): return 'S'
            if nl(n.f) != nsub(nl(AX[m]), Sn): return 'axiom'
            if m in ('all', 'ex'):          # the form of page 91 r22: (a)Ka -> Kb, Kb -> (Ea)Ka, b closed
                qf, inst = n.f[1:] if m == 'all' else n.f[:0:-1]
                t = S[0].get('b', Z); K = nl(qf)[2]
                if nl(inst) != inst_b(K, nl(t)) or not closed(t): return 'form'
        if n.kind == 'indo':
            x, t, pr = n.x[:3]; i, v = free(pr); K = bindv(nl(pr)[1], x)
            if v or not i <= {x}: return 'premise'
            if nl(pr) != imp(inst_b(K, V(x)), inst_b(K, ('s', V(x)))): return 'induction'
            if nl(n.f) != inst_b(K, nl(t)) or nl(n.up[0].f) != inst_b(K, Z): return 'induction'
        if n.kind == 'obst':
            x, q, pr = n.x[:3]; i, v = free(pr)
            if v or not i <= {x}: return 'premise'
            F, G = nl(pr)[1:]
            want = imp(F, ('all', '', bindv(G, x))) if q == 'all' else imp(('ex', '', bindv(F, x)), G)
            if nl(n.f) != want or x in free(G if q == 'ex' else F)[0]: return 'rule'
    return None
def inst_b(K, t, d=0):
    k = K[0]
    if k == 'b': return shift(t, d) if K[1] == d else K
    if k in ('v', 'h', '0'): return K
    if k in BIND: return (k, '', inst_b(K[2], t, d + 1))
    if k == 'P': return ('P', K[1], tuple(inst_b(u, t, d) for u in K[2]))
    return (k,) + tuple(inst_b(u, t, d) for u in K[1:])
def num(n): return Z if n == 0 else ('s', num(n - 1))
CL = ({}, {}, True)
def rounds(p, S, f, zs=(0, 1), cnt=None):
    """go on above each obstacle with numerals for its variable, up to the axioms"""
    cnt = cnt if cnt is not None else [0, 0, 0]
    E = close(p, S, f); r = good(E, f); assert r is None, r
    for n in walk(E):
        cnt[0] += 1
        if n.kind in ('obst', 'indo'):
            cnt[1] += 1; x, q, pr, up, S1 = n.x
            for z in zs:
                S2 = ({**S1[0], x: num(z)}, S1[1], True)
                E2 = rounds(up, S2, f, zs, cnt)[0]
                P1 = pr if f is raw else nl(pr)
                assert E2.f == (raw if f is raw else nsub)(P1, ({x: num(z)}, {}, False))
    cnt[2] = max(cnt[2], 1); return E, cnt

# --- random proofs
VN = 'abcx'
def rterm(R, d=2, eps=True):
    r = R.random()
    if d == 0 or r < .55: return R.choice([V(R.choice(VN)), V(R.choice(VN)), Z])
    if r < .8: return (R.choice('sd'), rterm(R, d - 1, eps))
    if not eps: return Z
    return ('eps', R.choice(VN), rform(R, 1, eps=eps))
def rform(R, d=2, holes=0, eps=True):
    def t():
        return ('h', R.randrange(holes)) if holes and R.random() < .6 else rterm(R, 1, eps)
    r = R.random()
    if d == 0 or r < .35:
        r = R.random()
        if r < .5: return ('=', t(), t())
        return P('F', t()) if r < .8 else P(R.choice('ABC'))
    if r < .5: return ('~', rform(R, d - 1, holes, eps))
    if r < .7: return (R.choice('>&|'), rform(R, d - 1, holes, eps), rform(R, d - 1, holes, eps))
    return (R.choice(['all', 'ex']), R.choice(VN), rform(R, d - 1, holes, eps))
def rsub(R, p, eps=True):
    i, v = free(p.f); ind = {x: rterm(R, 2, eps) for x in sorted(i) if R.random() < .6}
    frm = {X: rform(R, 1 + (R.random() < .5), 1 if X == 'F' else 0, eps) for X in sorted(v) if R.random() < .6}
    return sub(p, ind, frm)
def abstract(F, x, bd=False):
    """F as a formula with a hole at the free x"""
    k = F[0]
    if k == 'v': return ('h', 0) if F[1] == x else F
    if k in ('h', '0'): return F
    if k in BIND: return F if F[1] == x else (k, F[1], abstract(F[2], x))
    if k == 'P': return ('P', F[1], tuple(abstract(t, x) for t in F[2]))
    return (k,) + tuple(abstract(t, x) for t in F[1:])
def rrename(R, F):
    k = F[0]
    if k in ('v', 'h', '0'): return F
    if k in BIND:
        y = R.choice(VN); G = rrename(R, F[2])
        if y not in free(F)[0]:
            try: return (k, y, raw(G, ({F[1]: V(y)}, {}, False)))
            except Capture: pass
        return (k, F[1], G)
    if k == 'P': return ('P', F[1], tuple(rrename(R, t) for t in F[2]))
    return (k,) + tuple(rrename(R, t) for t in F[1:])
def rproof(R, steps=7, eps=True, renaming=False, lim=130):
    names = [n for n in AX if eps or 'eps' not in n]
    if not eps: names += ['all', 'ex'] * 3
    pool = [ax(R.choice(names)) for _ in range(3)]
    def weaken(p, G): return mp(p, sub(ax('K'), {}, {'A': p.f, 'B': G}))
    n = 0; t = 0
    while n < steps and t < 60:
        t += 1; p = pool[-1] if R.random() < .6 else R.choice(pool); r = R.random()
        try:
            if r < .35: q = rsub(R, p, eps)
            elif r < .45: q = weaken(p, rform(R, 1, 0, eps))
            elif r < .55:
                p2 = R.choice(pool); q = mp(p2, mp(p, sub(ax('&'), {}, {'A': p.f, 'B': p2.f})))
            elif r < .75:                   # a proved, hence (x) proved, then a special case of it
                fv = sorted(free(p.f)[0])
                if not fv: continue
                x = R.choice(fv); g = R.choice(pool)
                if x in free(g.f)[0]: continue
                q = mp(g, gen(weaken(p, g.f), x)); body = abstract(p.f, x)
                if R.random() < .7:
                    ins = sub(sub(ax('all'), {}, {'F': body}), {'b': rterm(R, 2, eps)} if 'b' not in free(body)[0] else {})
                    if ins.f[1] != q.f: ins = ren(ins, imp(q.f, ins.f[2])) if renaming else None
                    if ins: q = mp(q, ins)
            elif r < .8:
                fv = sorted(free(p.f)[0])
                if not fv: continue
                x = R.choice(fv)
                q = ind(sub(p, {x: Z}), weaken(sub(p, {x: ('s', V(x))}), p.f), x)
            elif r < .85:
                x = R.choice(VN)
                if x in free(p.f)[0]: continue
                q = gen(weaken(p, rform(R, 1, 0, eps)), x, 'ex')
            elif r < .9: q = ax(R.choice(names)); q = rsub(R, q, eps)
            elif renaming: q = ren(p, rrename(R, p.f))
            else: q = rep(p)
        except (Capture, AssertionError): continue
        if size(q.f) > lim: continue
        pool.append(q); n += 1
    return pool[-1]

# --- page 91 r25: "all" and "there is" as conjunction and disjunction over a list of closed terms (nameless formulas)
def expand(F, L):
    k = F[0]
    if k in ('all', 'ex'):
        G = [expand(inst_b(F[2], t), L) for t in L]; r = G[0]
        for g in G[1:]: r = ('&' if k == 'all' else '|', r, g)
        return r
    return (k,) + tuple(expand(t, L) for t in F[1:]) if k in '~>&|' else F
def atoms(F): return set().union(*(atoms(t) for t in F[1:])) if F[0] in '~>&|' else {F}
def val(F, v):
    k = F[0]
    if k == '~': return not val(F[1], v)
    if k == '>': return not val(F[1], v) or val(F[2], v)
    if k == '&': return val(F[1], v) and val(F[2], v)
    if k == '|': return val(F[1], v) or val(F[2], v)
    return v[F]
def taut(F, most=11):
    import itertools
    A = sorted(atoms(F), key=repr)
    if len(A) > most: return None
    return all(val(F, dict(zip(A, c))) for c in itertools.product((False, True), repeat=len(A)))

# --- a way of writing the nameless formula again with letters: the letter of a bound variable is the depth of the
# quantifiers and eps inside its scope; an inner one never has the letter of an outer one, and parts keep their writing
def deep(F):
    k = F[0]; m = max([deep(t) for t in (F[2] if k == 'P' else F[1:]) if isinstance(t, tuple)] or [0])
    return m + (k in BIND)
def write(F, env=()):
    k = F[0]
    if k == 'b': return V(env[F[1]])
    if k in ('v', 'h', '0'): return F
    if k in BIND: y = f"x{deep(F[2])}"; return (k, y, write(F[2], (y,) + env))
    if k == 'P': return ('P', F[1], tuple(write(t, env) for t in F[2]))
    return (k,) + tuple(write(t, env) for t in F[1:])
