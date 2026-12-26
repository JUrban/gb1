"""Small prover-checker for two-sorted first-order logic with equality.  prove(hyps, goal) returns statistics if finitely many
GROUND INSTANCES of the Skolemised hypotheses, of the negated goal are contradictory by truth
functions, equality and one-to-one pairing (Herbrand), else None.  Sound whatever instances are tried.  Sorts: t = things, c = classes.
Formulas: ('all',[(v,sort)..],F) ('ex',..) ('&',F..) ('|',F..) ('~',F) ('->',F,G) ('<->',F,G) or an atom
('H',x,m) x eta m, ('E',x,y) x eps y, ('A',x), ('=',x,y) for things.  Terms: names or (function, args..)."""
from itertools import product, count
import sys
sys.setrecursionlimit(20000)
ATOM = {'H', 'E', 'A', '='}
CLASSF = {'sg', 'un', 'cut', 'rest', 'dom', 'conv', 'prod', 'al'}      # functions with classes as values
def subt(t, s):
    if isinstance(t, str): return s.get(t, t)
    return (t[0],) + tuple(subt(x, s) for x in t[1:])
def sko(f, pos, s, uni, k):
    """negation normal form; universals become fresh variables '?n', existentials Skolem terms"""
    op = f[0]
    if op in ATOM: return ('lit', pos, (op,) + tuple(subt(x, s) for x in f[1:]))
    if op == '~': return sko(f[1], not pos, s, uni, k)
    if op == '->': return sko(('|', ('~', f[1]), f[2]), pos, s, uni, k)
    if op == '<->': return sko(('&', ('->', f[1], f[2]), ('->', f[2], f[1])), pos, s, uni, k)
    if op in '&|': return ('and' if (op == '&') == pos else 'or', [sko(g, pos, s, uni, k) for g in f[1:]])
    s = dict(s); uni = list(uni)
    for v, sort in f[1]:
        if (op == 'all') == pos:
            n = f'?{sort}{next(k)}'; s[v] = n; uni.append(n)
        else:
            assert sort == 't'
            n = f'sk{next(k)}'; s[v] = (n,) + tuple(uni) if uni else n
    return sko(f[2], pos, s, uni, k)
def cnf(g):
    if g[0] == 'lit': return [frozenset([(g[1], g[2])])]
    parts = [cnf(x) for x in g[1]]
    if g[0] == 'and': return [c for p in parts for c in p]
    out = [frozenset()]
    for p in parts: out = [a | b for a in out for b in p]
    return out
def tvars(t, acc):
    if isinstance(t, str):
        if t[0] == '?': acc.add(t)
    else:
        for x in t[1:]: tvars(x, acc)
def tvars2(t, s):
    if isinstance(t, str): s.add(t)
    else:
        for x in t[1:]: tvars2(x, s)
def parts(t): return {t} if isinstance(t, str) else {t}.union(*[parts(x) for x in t[1:]])
def norm(l):
    p, a = l
    if a[0] == '=':
        if a[1] == a[2]: return p
        if repr(a[1]) > repr(a[2]): return p, ('=', a[2], a[1])
    return p, a
def closure(eqs, terms):
    """congruence closure of the equations over the terms; pairs are one-to-one: pr(x,y) = pr(v,w) gives x = v, y = w"""
    par = {}
    def find(t):
        while par.setdefault(t, t) != t: t = par[t]
        return t
    todo = list(eqs)
    while True:
        while todo:
            x, y = todo.pop(); x, y = find(x), find(y)
            if x != y: par[max(x, y, key=lambda t: (len(repr(t)), repr(t)))] = min(x, y, key=lambda t: (len(repr(t)), repr(t)))
        sig = {}; prs = {}
        for t in terms:
            if isinstance(t, str): continue
            r = find(t); key = (t[0],) + tuple(find(x) for x in t[1:])
            if key in sig:
                if sig[key] != r: todo.append((sig[key], r))
            else: sig[key] = r
            if t[0] == 'pr':
                if r in prs:
                    for x, y in zip(prs[r][1:], t[1:]):
                        if find(x) != find(y): todo.append((x, y))
                else: prs[r] = t
        if not todo: return find
def sat(clauses, limit):
    """DPLL with unit propagation and congruence closure; a model (dict) or None; TimeoutError after `limit` branchings"""
    occ = {}; terms = {}
    for i, c in enumerate(clauses):
        for l in c: occ.setdefault(l, []).append(i)
    atoms = dict.fromkeys(l[1] for c in clauses for l in c)
    def coll(t):
        if t in terms: return
        terms[t] = 1
        if not isinstance(t, str): [coll(x) for x in t[1:]]
    for a in atoms: [coll(t) for t in a[1:]]
    val = {}; dep = {}; n = [0]; none = frozenset()
    # dep[a]: the branchings on which the value of a rests; a contradiction is returned as the set of branchings it rests on
    def prop(q, trail):
        while True:
            while q:
                (p, a), d = q.pop()
                if a in val:
                    if val[a] != p: return d | dep[a]
                    continue
                val[a] = p; dep[a] = d; trail.append(a)
                for i in occ.get((not p, a), ()):
                    free = None; go = True; ds = none
                    for l in clauses[i]:
                        v = val.get(l[1])
                        if v is None:
                            if free is not None: go = False; break
                            free = l
                        elif v == l[0]: go = False; break
                        else: ds |= dep[l[1]]
                    if not go: continue
                    if free is None: return ds
                    q.append((free, ds))
            tr = [a for a, v in val.items() if v and a[0] == '=']
            find = closure([a[1:] for a in tr], terms); by = {}
            de = none.union(*[dep[a] for a in tr])
            for a in atoms:
                nk = tuple(find(t) for t in a[1:]); key = (a[0],) + nk; same = nk == a[1:]
                if a[0] == '=':
                    if key[1] == key[2]: key = True
                    elif repr(key[1]) > repr(key[2]): key = ('=', key[2], key[1])
                v = val.get(a)
                if key is True:
                    if v is False: return de | dep[a]
                    if v is None: q.append(((True, a), de))
                    continue
                e = by.setdefault(key, [None, [], none])
                if v is None: e[1].append(a)
                elif e[0] is None: e[0] = v; e[2] = dep[a]
                elif e[0] != v: return de | dep[a] | e[2]
            for v, l, d in by.values():
                if v is not None: q += [((v, a), de | d) for a in l]
            if not q: return None
    def solve(q, level):
        """None: a model is in val; else the branchings on which the contradiction rests"""
        trail = []; bad = prop(q, trail)
        if bad is None:
            best = None
            for c in clauses:
                fr = []; ok = False
                for l in c:
                    v = val.get(l[1])
                    if v is None: fr.append(l)
                    elif v == l[0]: ok = True; break
                if not ok and (best is None or len(fr) < len(best)):
                    best = fr; bc = c
                    if len(fr) <= 2: break
            if best is None: return None
            n[0] += 1
            if n[0] > limit: raise TimeoutError
            bad = none.union(*[dep[l[1]] for l in bc if l not in best]); negs = []
            for l in best:
                c = solve([(l, frozenset([level]))] + negs, level + 1)
                if c is None: return None
                if level not in c: bad = c; break
                c = c - {level}; bad |= c; negs = negs + [((not l[0], l[1]), c)]
        for a in trail: del val[a], dep[a]
        return bad
    if () in clauses: return None
    return dict(val) if solve([(l, none) for c in clauses if len(c) == 1 for l in c], 0) is None else None
def der(c):
    """a clause  x != t or F(x), x a variable not in t, becomes its instance F(t)"""
    for p, a in sorted(c, key=repr):
        if not p and a[0] == '=':
            for x, t in ((a[1], a[2]), (a[2], a[1])):
                v = set(); tvars(t, v)
                if isinstance(x, str) and x[0] == '?' and x not in v:
                    return der(frozenset((q, (b[0],) + tuple(subt(y, {x: t}) for y in b[1:])) for q, b in c if (q, b) != (p, a)))
    return c
def short(f, tab, bound=frozenset()):
    """each closed class term becomes one short name (sound: only identities between classes are forgotten)"""
    if f[0] in ('all', 'ex'): return (f[0], f[1], short(f[2], tab, bound | {v for v, _ in f[1]}))
    if f[0] == 'H':
        v = set(); tvars2(f[2], v); assert not v & bound, f
        return ('H', f[1], f[2] if isinstance(f[2], str) else tab.setdefault(f[2], f'C{len(tab)}'))
    return f if f[0] in ATOM else (f[0],) + tuple(short(g, tab, bound) for g in f[1:])
def prove(hyps, goal, classes=(), things=(), rounds=9, cap=18, deep=False, limit=4000):
    k = count(1); cl = []; T = set(things); tab = {}
    hyps = [short(f, tab) for f in hyps]; goal = short(goal, tab)
    for f in list(hyps) + [('~', goal)]:
        g = sko(f, True, {}, [], k); cl += [der(c) for c in cnf(g)]
    for c in cl:
        for _, a in c:
            for i, t in enumerate(a[1:]):
                v = set(); tvars(t, v)
                if not v and not (a[0] == 'H' and i == 1): T |= parts(t) if deep else {t}
    seen = set(); st = {}
    for r in range(rounds + 1):
        tl = sorted(T, key=repr); ground = {}
        def add(c):
            out = set()
            for l in c:
                l = norm(l)
                if l is True: return
                if l is not False: out.add(l)
            if any((not p, a) in out for p, a in out): return
            ground[tuple(sorted(out, key=repr))] = 1
        for c in cl:
            v = set(); [tvars(t, v) for _, a in c for t in a[1:]]; v = sorted(v)
            for val in product(*[tl if x[1] == 't' else classes for x in v]):
                s = dict(zip(v, val)); add([(p, (a[0],) + tuple(subt(t, s) for t in a[1:])) for p, a in c])
        m = sat(list(ground), limit)
        st = dict(instances=len(ground), terms=len(tl), round=r)
        if m is None: return st
        new = set()
        def subs(t):
            new.add(t)
            if not isinstance(t, str): [subs(x) for x in t[1:]]
        for a, v in m.items():
            if v: [subs(t) for i, t in enumerate(a[1:]) if not (a[0] == 'H' and i == 1)]
        new = sorted(new - T, key=lambda t: (len(repr(t)), repr(t)))
        find = closure([a[1:] for a, v in m.items() if v and a[0] == '='], new + tl)
        have = {find(t) for t in tl}; T0 = len(T)       # a term equal (in the model found) to one we have is not needed
        for t in new:
            if find(t) not in have and len(T) < min(cap, T0 + 4): T.add(t); have.add(find(t))
        if len(T) == T0:
            if not new or T0 >= cap: return None
            T |= set(new[:2])
    return None
