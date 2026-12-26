"""My own checker of the first reader's derivation.  His rule functions are only wrapped, to get a list of the steps;
every conclusion is then recomputed here in another representation (named bound letters, renamed at every copy).
Nothing of his kernel (inst, beta, close, lift, free, taut, LE) is used to decide."""
import sys, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'proof', 'checks')
sys.path.insert(0, os.path.abspath(P))
import kernel as K
RULES = 'hyp impI mp taut allI allE exI exE refl leib ax_succ0 ax_inj ax_eps ax_least ax_epsf ax_phi1 ax_phi2 ax_ind'.split()
LOG = []
def wrap(nm):
    fn = getattr(K, nm)
    def g(*a):
        r = fn(*a); LOG.append((nm, a, r)); return r
    return g
for nm in RULES: setattr(K, nm, wrap(nm))
import derivation as D
Q = {'alln':'n','allf':'f','exn':'n','exf':'f','eps':'n','epsf':'f'}
_n = [0]
def new(): _n[0] += 1; return '#B%d' % _n[0]
def conv(t, ctx=()):
    h = t[0]
    if h == 'b': return ('v', ctx[t[1]])
    if h == 'fb': return ('fv', ctx[t[1]])
    if h in ('v','fv'): return ('v' if h == 'v' else 'fv', t[1])
    if h in Q: x = new(); return (h, x, conv(t[1], (x,)+ctx))
    return (h,) + tuple(conv(s, ctx) for s in t[1:])
def sub(t, k, X, val, hole=None, ren=None):
    "k='n': term val for letter X; k='f': val with letter hole for the function letter X; bound letters get new names"
    ren = ren or {}; h = t[0]
    if h == 'v':
        if t[1] in ren: return ('v', ren[t[1]])
        return val if k == 'n' and t[1] == X else t
    if h == 'fv':
        assert not (k == 'f' and t[1] == X and X not in ren); return ('fv', ren.get(t[1], t[1]))
    if h == 'ap' and k == 'f' and t[1] == ('fv', X): return sub(val, 'n', hole, sub(t[2], k, X, val, hole, ren))
    if h in Q: y = new(); return (h, y, sub(t[2], k, X, val, hole, {**ren, t[1]: y}))
    return (h,) + tuple(sub(s, k, X, val, hole, ren) for s in t[1:])
def can(t, e=None, d=0):
    e = e or {}; h = t[0]
    if h in ('v','fv'): return h + (e[t[1]] if t[1] in e else ':' + str(t[1]))
    if h in Q: return h + '{' + can(t[2], {**e, t[1]: '!%d' % d}, d+1) + '}'
    return h + '(' + ','.join(can(s, e, d) for s in t[1:]) + ')'
def frees(t, bound=frozenset()):
    if t[0] in ('v','fv'): return set() if t[1] in bound else {(t[0], t[1])}
    if t[0] in Q: return frees(t[2], bound | {t[1]})
    return set().union(*[frees(s, bound) for s in t[1:]]) if len(t) > 1 else set()
CON = {'~','&','|','>','<>'}
def atoms(A, s):
    if A[0] in CON:
        for x in A[1:]: atoms(x, s)
    else: s.setdefault(can(A), len(s))
def tab(A, s, n, full):
    h = A[0]
    if h not in CON:
        i = s[can(A)]; w = 1 << i; block = ((1 << w) - 1) << w; r = 0
        for j in range(0, 1 << n, 2*w): r |= block << j
        return r
    x = tab(A[1], s, n, full)
    if h == '~': return full ^ x
    y = tab(A[2], s, n, full)
    return {'&': x & y, '|': x | y, '>': (full ^ x) | y, '<>': full ^ x ^ y}[h]
def follows(ps, g):
    s = {}
    for A in ps + [g]: atoms(A, s)
    n = len(s); full = (1 << (1 << n)) - 1; r = full
    for A in ps: r &= tab(A, s, n, full)
    return r & (full ^ tab(g, s, n, full)) == 0
Z = ('0',); S = lambda t: ('S', t); eq = lambda s, t: ('=', s, t); ap = lambda f, t: ('ap', ('fv', f), t); V = lambda x: ('v', x)
def LEQ(s, t):
    h, x = new(), new()
    return ('allf', h, ('>', ('&', eq(ap(h, s), Z), ('alln', x, ('>', eq(ap(h, V(x)), Z), eq(ap(h, S(V(x))), Z)))), eq(ap(h, t), Z)))
class Bad(Exception): pass
def ok(c, w):
    if not c: raise Bad(w)
def replay(log):
    "returns {id(thm): (hyps {canon:formula}, conclusion, axiom names)}"
    G = {}
    for nm, a, r in log:
        g = lambda th: G[id(th)]
        same = lambda A, B: can(A) == can(B)
        hy, ax = {}, set()
        def add(*ths):
            for th in ths: hy.update(g(th)[0]); ax.update(g(th)[2])
        def opened(b, k='n'): x = new(); return x, conv(b, (x,))
        if nm == 'hyp': c = conv(a[0]); hy = {can(c): c}
        elif nm == 'impI': add(a[1]); A = conv(a[0]); hy.pop(can(A), None); c = ('>', A, g(a[1])[1])
        elif nm == 'mp':
            add(*a); i = g(a[0])[1]; ok(i[0] == '>' and same(i[1], g(a[1])[1]), 'mp'); c = i[2]
        elif nm == 'taut': c = conv(a[0]); add(*a[1:]); ok(follows([g(t)[1] for t in a[1:]], c), 'taut')
        elif nm == 'allI':
            k, X, th = a; add(th); ok(not any((('v' if k == 'n' else 'fv'), X) in frees(h) for h in hy.values()), 'letter in hypothesis')
            y = new(); c = g(th)[1]
            c = ('all'+k, y, sub(c, 'n', X, V(y)) if k == 'n' else sub(c, 'f', X, ap(y, V('#h')), '#h'))
        elif nm in ('allE', 'exI'):
            if nm == 'allE': add(a[0]); q = g(a[0])[1]; val = a[1]; ok(q[0] in ('alln','allf'), 'allE')
            else: q = conv(a[0]); val = a[1]; add(a[2]); ok(q[0] in ('exn','exf'), 'exI')
            if Q[q[0]] == 'n': r1 = sub(q[2], 'n', q[1], conv(val))
            else: x, b = opened(val); r1 = sub(q[2], 'f', q[1], b, x)
            if nm == 'allE': c = r1
            else: ok(same(r1, g(a[2])[1]), 'instance'); c = q
        elif nm == 'exE':
            ex, X, th = a; e = g(ex)[1]; k = Q[e[0]]; ok(e[0] in ('exn','exf'), 'exE')
            A = sub(e[2], 'n', e[1], V(X)) if k == 'n' else sub(e[2], 'f', e[1], ap(X, V('#h')), '#h')
            hh = dict(g(th)[0]); hh.pop(can(A), None); c = g(th)[1]
            ok(not any((('v' if k == 'n' else 'fv'), X) in frees(h) for h in list(hh.values()) + [c, e]), 'exE letter')
            add(ex); hy.update(hh); ax |= g(th)[2]
        elif nm == 'refl': t = conv(a[0]); c = eq(t, t)
        elif nm == 'leib':
            e, th = g(a[0])[1], g(a[2])[1]; add(a[0], a[2]); x, b = opened(a[1]); ok(e[0] == '=' and same(sub(b, 'n', x, e[1]), th), 'leib'); c = sub(b, 'n', x, e[2])
        else:
            ax = {nm}
            if nm == 'ax_succ0': c = ('~', eq(S(conv(a[0])), Z))
            elif nm == 'ax_inj': s, t = map(conv, a); c = ('>', eq(S(s), S(t)), eq(s, t))
            elif nm in ('ax_eps', 'ax_least'):
                x, b = opened(a[0]); t = conv(a[1]); e = ('eps', x, b); c = ('>', sub(b, 'n', x, t), sub(b, 'n', x, e) if nm == 'ax_eps' else LEQ(e, t))
            elif nm == 'ax_epsf':
                f = new(); b = conv(a[0], (f,)); x, l = opened(a[1]); c = ('>', sub(b, 'f', f, l, x), sub(b, 'f', f, ('ap', ('epsf', f, b), V('#h')), '#h'))
            elif nm in ('ax_phi1', 'ax_phi2'):
                p, q, u, v = map(conv, a); one = nm == 'ax_phi1'; c = ('>', eq(p, q) if one else ('~', eq(p, q)), eq(('phi', p, q, u, v), u if one else v))
            elif nm == 'ax_ind':
                x, b = opened(a[0]); y = new(); c = ('>', ('&', sub(b, 'n', x, Z), ('alln', y, ('>', sub(b, 'n', x, V(y)), sub(b, 'n', x, S(V(y)))))), sub(b, 'n', x, conv(a[1])))
        ok(same(c, conv(r.c)), 'conclusion differs at ' + nm); G[id(r)] = (hy, c, ax)
    return G
def goal():
    "102 r21 and r22, typed by me: (Ef){f(0)=a & (x)(f(x')=b(f(x),x))} and B(eps_f B f)"
    f, x = new(), new()
    B = ('&', eq(ap(f, Z), ('a',)), ('alln', x, eq(ap(f, S(V(x))), ('bb', ap(f, V(x)), V(x)))))
    return ('exf', f, B), sub(B, 'f', f, ('ap', ('epsf', f, B), V('#h')), '#h')
def run(mode):
    LOG.clear(); T = D.derive(mode); log = list(LOG); return T, log, replay(log)
