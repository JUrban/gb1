r"""Small helper for the ledger of pages 82-85: first-order formulas WITH function terms (tools/logic.py has none).

Syntax:  terms  0  a  a'  d(a)  D(a,b)  k(..);  atoms  A[t]  A[t,s]  t = s  t != s  t < s ;
         ~  &  |  ->  <->  as in tools/logic.py;  all x. F   ex x. F  (scope as far to the right as possible).
t < s abbreviates D(s,t) != 0 when lt='D' (page 116), otherwise it is a free relation.

prove(premises, conclusion, terms): premises are closed universally, the conclusion's free variables are constants;
   negate, Skolemise, put `terms` (and Skolem terms built from them, `rounds` times) for the variables, and show that the ground
   instances are contradictory (DPLL + congruence closure for =).  True is a PROOF, False only means "not found".
holds(F, M, env): truth in a structure M = dict(dom=, f={name: function}, p={name: function})."""
import re, itertools
TOK = re.compile(r"\s*(<->|->|!=|[~&|(),.=<\[\]']|[A-Za-z][A-Za-z0-9_]*|0)")
LT = ['D']


def parse(s):
    t = []; i = 0; s = s.strip()
    while i < len(s):
        m = TOK.match(s, i)
        if not m: raise ValueError((s[i:i+10], s))
        t.append(m.group(1)); i = m.end()
    p = [0]
    pk = lambda: t[p[0]] if p[0] < len(t) else None
    def tk(x=None):
        c = pk()
        if c is None or (x and c != x): raise ValueError((x, p[0], s))
        p[0] += 1; return c
    def iff():
        a = imp()
        while pk() == '<->': tk(); a = ('<->', a, imp())
        return a
    def imp():
        a = dis()
        if pk() == '->': tk(); return ('->', a, imp())
        return a
    def dis():
        a = con()
        while pk() == '|': tk(); a = ('|', a, con())
        return a
    def con():
        a = una()
        while pk() == '&': tk(); a = ('&', a, una())
        return a
    def una():
        c = pk()
        if c == '~': tk(); return ('~', una())
        if c in ('all', 'ex'):
            tk(); v = tk(); tk('.'); return (c, v, iff())
        if c == '(':
            tk(); a = iff(); tk(')'); return a
        if p[0]+1 < len(t) and t[p[0]+1] == '[':
            n = tk(); tk('['); a = [term()]
            while pk() == ',': tk(); a.append(term())
            tk(']'); return ('P', n) + tuple(a)
        a = term(); o = tk(); b = term()
        if o == '=': return ('=', a, b)
        if o == '!=': return ('~', ('=', a, b))
        if o == '<': return ('~', ('=', ('D', b, a), ('0',))) if LT[0] == 'D' else ('P', '<', a, b)
        raise ValueError((o, s))
    def term():
        n = tk()
        if pk() == '(':
            tk(); a = [term()]
            while pk() == ',': tk(); a.append(term())
            tk(')'); r = (n,) + tuple(a)
        else: r = (n,)
        while pk() == "'": tk(); r = ("'", r)
        return r
    f = iff()
    if pk() is not None: raise ValueError(('rest', p[0], s))
    return f


F = lambda x: parse(x) if isinstance(x, str) else x


def tvars(t):
    if len(t) == 1: return set() if t[0] == '0' or t[0][0] == '$' else {t[0]}
    return set().union(*map(tvars, t[1:]))


def free(f):
    o = f[0]
    if o == 'P': return set().union(*map(tvars, f[2:]))
    if o == '=': return tvars(f[1]) | tvars(f[2])
    if o in ('all', 'ex'): return free(f[2]) - {f[1]}
    return set().union(*map(free, f[1:]))


def st(t, m):
    if len(t) == 1: return m.get(t[0], t)
    return (t[0],) + tuple(st(x, m) for x in t[1:])


def sf(f, m):
    o = f[0]
    if o == 'P': return f[:2] + tuple(st(x, m) for x in f[2:])
    if o == '=': return ('=', st(f[1], m), st(f[2], m))
    if o in ('all', 'ex'): return (o, f[1], sf(f[2], {k: v for k, v in m.items() if k != f[1]}))
    return (o,) + tuple(sf(x, m) for x in f[1:])


def nnf(f, s=True):
    o = f[0]
    if o in ('P', '='): return f if s else ('~', f)
    if o == '~': return nnf(f[1], not s)
    if o == '->': return nnf(('|', ('~', f[1]), f[2]), s)
    if o == '<->': return nnf(('&', ('->', f[1], f[2]), ('->', f[2], f[1])), s)
    if o in '&|': return ({'&': '|', '|': '&'}[o] if not s else o, nnf(f[1], s), nnf(f[2], s))
    return (o if s else {'all': 'ex', 'ex': 'all'}[o], f[1], nnf(f[2], s))


class Pr:
    def __init__(z): z.n = 0; z.sk = []
    def skol(z, f, uni=()):
        """-> (matrix without quantifiers, universal variables)"""
        o = f[0]
        if o in ('&', '|'):
            a, u = z.skol(f[1], uni); b, v = z.skol(f[2], uni)
            return (o, a, b), u + [x for x in v if x not in u]
        if o == 'all':
            z.n += 1; v = f"v_{z.n}"
            g, u = z.skol(sf(f[2], {f[1]: (v,)}), uni + (v,)); return g, [v] + u
        if o == 'ex':
            z.n += 1; k = f"$sk{z.n}"
            uni = tuple(x for x in uni if x in free(f)); z.sk.append((k, len(uni)))
            return z.skol(sf(f[2], {f[1]: (k,) + tuple((x,) for x in uni)}), uni)
        return f, []


def cnf(f):
    if f[0] == '&': return cnf(f[1]) + cnf(f[2])
    if f[0] == '|': return [a | b for a in cnf(f[1]) for b in cnf(f[2])]
    return [frozenset([(f[1], False)] if f[0] == '~' else [(f, True)])]


def subterms(t, acc):
    if t not in acc:
        for x in t[1:]: subterms(x, acc)
        acc.add(t)


def cc_ok(lits):
    """Is a set of ground literals consistent with equality?"""
    T = set()
    for a, _ in lits:
        for t in (a[1:] if a[0] == '=' else a[2:]): subterms(t, T)
    par = {t: t for t in T}
    def fd(x):
        while par[x] != x: x = par[x]
        return x
    for a, s in lits:
        if a[0] == '=' and s: par[fd(a[1])] = fd(a[2])
    ch = True
    while ch:
        ch = False; sig = {}
        for t in T:
            if len(t) > 1:
                k = (t[0],) + tuple(fd(x) for x in t[1:]); r = fd(t)
                if k in sig and fd(sig[k]) != r: par[r] = fd(sig[k]); ch = True
                sig[k] = t
    seen = {}
    for a, s in lits:
        if a[0] == '=':
            if not s and fd(a[1]) == fd(a[2]): return False
        else:
            k = a[:2] + tuple(fd(x) for x in a[2:])
            if seen.setdefault(k, s) != s: return False
    return True


def sat(cl, lits, budget):
    budget[0] -= 1
    if budget[0] < 0: raise TimeoutError
    cl = list(cl); lits = dict(lits)
    while True:
        new = []; unit = None
        for c in cl:
            if any(lits.get(a) == s for a, s in c): continue
            r = [(a, s) for a, s in c if a not in lits]
            if not r: return False
            if len(r) == 1 and unit is None: unit = r[0]
            new.append(frozenset(r))
        cl = new
        if unit is None: break
        lits[unit[0]] = unit[1]
    if not cc_ok(list(lits.items())): return False
    if not cl: return True
    m = min(map(len, cl)); ct = {}
    for c in cl:
        if len(c) == m:
            for x in c: ct[x] = ct.get(x, 0) + 1
    a, s = max(sorted(ct, key=repr), key=ct.get)
    return sat(cl, {**lits, a: s}, budget) or sat(cl, {**lits, a: not s}, budget)


def prove(prem, concl, terms, budget=3000, rounds=1):
    P = Pr(); fs = []
    for q in prem:
        q = F(q)
        for v in sorted(free(q)): q = ('all', v, q)
        fs.append(nnf(q))
    c = F(concl); cs = {v: ('$' + v,) for v in free(c)}
    fs.append(nnf(sf(c, cs), False))
    ms = [P.skol(f) for f in fs]
    tm = lambda s: st(F(s + ' = 0')[1], cs | {v: ('$' + v,) for v in tvars(F(s + ' = 0')[1])})
    pool = [tm(s) for s in terms] + [(k,) for k, n in P.sk if n == 0]
    for _ in range(rounds):
        old = list(dict.fromkeys(pool)); pool = old + [(k, x) for k, n in P.sk if n == 1 for x in old]
        if len(pool) > 60: return False
    pool = list(dict.fromkeys(pool)) or [('0',)]
    cl = set()
    for m, vs in ms:
        cc = cnf(m)
        for x in itertools.product(pool, repeat=len(vs)):
            d = dict(zip(vs, x))
            for c in cc: 
                k = frozenset((sf(a, d), s) for a, s in c)
                if not any((a, not s) in k or (s and a[0] == '=' and a[1] == a[2]) for a, s in k): cl.add(k)
    cl = sorted(cl, key=lambda c: (len(c), sorted(map(repr, c))))      # fixed order: same result in every run
    try: return not sat(cl, {}, [budget])
    except TimeoutError: return False


def ev(t, M, e):
    if len(t) == 1: return e[t[0]] if t[0] in e else M['f'][t[0]]()
    return M['f'][t[0]](*[ev(x, M, e) for x in t[1:]])


def holds(f, M, e=None):
    f = F(f); e = e or {}; o = f[0]
    if o == '=': return ev(f[1], M, e) == ev(f[2], M, e)
    if o == 'P': return bool(M['p'][f[1]](*[ev(x, M, e) for x in f[2:]]))
    if o == '~': return not holds(f[1], M, e)
    if o == '&': return holds(f[1], M, e) and holds(f[2], M, e)
    if o == '|': return holds(f[1], M, e) or holds(f[2], M, e)
    if o == '->': return not holds(f[1], M, e) or holds(f[2], M, e)
    if o == '<->': return holds(f[1], M, e) == holds(f[2], M, e)
    return (all if o == 'all' else any)(holds(f[2], M, {**e, f[1]: d}) for d in M['dom'])


def valid(f, M):
    """free variables taken universally"""
    f = F(f)
    for v in sorted(free(f)): f = ('all', v, f)
    return holds(f, M)
