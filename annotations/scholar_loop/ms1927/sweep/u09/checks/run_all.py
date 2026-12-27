import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import burali as b

n = [0]
def check(name, fn):
    n[0] += 1
    try: ok = bool(fn())
    except Exception as e: ok = False; name += ' [' + str(e)[:80] + ']'
    print('K%02d %s %s' % (n[0], 'PASS' if ok else 'FAIL', name))

def rejected(fn):
    try: fn()
    except ValueError: return True
    return False

# ---- R084: the derivation ----
m, a, x, bb = b.mem, 'a', 'x', 'b'
def lemma(fn, hyps, concl):
    c = fn()
    sound = concl == b.FALSE or not b.entails(c.facts, b.FALSE)
    return c.facts[:len(hyps)] == hyps and sound and b.entails(c.facts, concl)
check('R084 L1: no element of an ordinal is its own element',
      lambda: lemma(b.lemma1, [('Ord', a), m(x, a), m(x, x)], b.FALSE))
check('R084 L2: an element of an ordinal is an ordinal',
      lambda: lemma(b.lemma2, [('Ord', a), m(x, a)], ('Ord', x)))
check('R084 L3: an ordinal properly included in an ordinal is an element of it',
      lambda: lemma(b.lemma3, [('Ord', a), ('Ord', bb), ('Sub', a, bb), b.N(b.eq(a, bb))], m(a, bb)))
check('R084 L4: two ordinals are comparable',
      lambda: lemma(b.lemma4, [('Ord', a), ('Ord', bb)], b.V(m(a, bb), b.eq(a, bb), m(bb, a))))
check('R084 T: a set of all ordinals gives a contradiction',
      lambda: b.entails(b.lemma5().facts, b.FALSE))
check('control: the same proof without the assumption on O is rejected',
      lambda: rejected(lambda: b.lemma5(assume=False)))
check('control: irreflexivity does not follow without well-ordering',
      lambda: not b.entails([('Tr', a), ('Tri', a), m(x, a), m(x, x)], b.FALSE))
check('control: a step without its axiom is rejected',
      lambda: rejected(lambda: b.Ctx([('Sub', a, bb), m(x, a)]).step(m(x, bb))))
check('control: generalising over a constant already in use is rejected',
      lambda: rejected(lambda: b.Ctx([m('z', a)]).forall(['z'], ('and',), m('z', a), lambda s: None)))

def finite_ordinals():
    V = [frozenset()]
    for _ in range(3):
        V = [frozenset(c) for r in range(len(V) + 1) for c in itertools.combinations(V, r)]
    def subs(s):
        return [frozenset(c) for r in range(1, len(s) + 1) for c in itertools.combinations(s, r)]
    def ordinal(s):
        return (all(y <= s for y in s) and all(y in z or y == z or z in y for y in s for z in s)
                and all(any(not any(d in f for d in S) for f in S) for S in subs(s)))
    O = frozenset(s for s in V if ordinal(s))
    return (len(V) == 16 and len(O) == 4 and ordinal(O) and O not in O and O not in V
            and all(p in q or p == q or q in p for p in O for q in O))
check('small case: ordinals of rank < 4 are four, form an ordinal not among them', finite_ordinals)

# ---- R088 ----
def monadic(phi_psi, hyp=True):
    """all monadic models in E, E1, M: a model is the set of occupied types (complete)"""
    types = list(itertools.product((False, True), repeat=3))
    for mask in range(1, 256):
        D = [t for i, t in enumerate(types) if mask >> i & 1]
        if hyp and not all(t[0] == t[2] for t in D): continue
        if not phi_psi(D): return False
    return True
first = lambda D: all(t[2] == t[0] for t in D)
second = lambda D: all((not t[2]) or t[1] for t in D) == all((not t[0]) or t[1] for t in D)
check('R088 a in M iff E(a), given the definition of M (all monadic models)', lambda: monadic(first))
check('R088 all of M have E1 iff all that have E have E1 (all monadic models)', lambda: monadic(second))
check('control: both fail without the definition of M',
      lambda: not monadic(first, False) and not monadic(second, False))

def connective_cases():
    ops = [lambda p, q: not p, lambda p, q: p and q, lambda p, q: p or q,
           lambda p, q: (not p) or q, lambda p, q: p == q]
    B = (False, True)
    return all(f(p, q) == f(p2, q2) for f in ops for p in B for q in B for p2 in B for q2 in B
               if p == p2 and q == q2)
check('R088 induction, connective cases: equivalent parts give equivalent wholes', connective_cases)

# formulas: ('M',v) v in M; ('G',v); ('=',u,v); ('n',f); ('&',f,g); ('v',f,g); ('A',v,f); ('X',v,f)
def ev(f, D, env, E, G, M):
    k = f[0]
    if k == 'M': return env[f[1]] in M
    if k == 'E': return ev(E(f[1]), D, env, E, G, M)
    if k == 'G': return env[f[1]] in G
    if k == '=': return env[f[1]] == env[f[2]]
    if k == 'n': return not ev(f[1], D, env, E, G, M)
    if k == '&': return ev(f[1], D, env, E, G, M) and ev(f[2], D, env, E, G, M)
    if k == 'v': return ev(f[1], D, env, E, G, M) or ev(f[2], D, env, E, G, M)
    q = all if k == 'A' else any
    return q(ev(f[2], D, {**env, f[1]: d}, E, G, M) for d in D)

def star(f):
    if f[0] == 'M': return ('E', f[1])
    return (f[0],) + tuple(star(g) if isinstance(g, tuple) else g for g in f[1:])

def formulas():
    at = [('M', 'x'), ('M', 'y'), ('G', 'x'), ('G', 'y'), ('=', 'x', 'y')]
    def grow(F, G_):
        return ([('n', f) for f in F] + [(o, f, g) for o in '&v' for f in F for g in G_]
                + [(q, v, f) for q in 'AX' for v in 'xy' for f in F])
    d1 = at + grow(at, at)
    return d1 + grow(d1, at)

# E(t): there is something different from t; the bound variable is renamed to u
good = lambda t: ('X', 'u', ('n', ('=', t, 'u')))
naive = lambda t: ('X', 'y', ('n', ('=', t, 'y')))
def models():
    for size in (1, 2, 3):
        D = range(size)
        for r in range(size + 1):
            for G in itertools.combinations(D, r):
                for env in itertools.product(D, repeat=2):
                    yield D, dict(zip('xy', env)), set(G)

def sample():
    F = formulas()
    for D, env, G in models():
        M = {d for d in D if ev(good('t'), D, {'t': d}, good, G, set())}
        for f in F:
            if ev(f, D, env, good, G, M) != ev(star(f), D, env, good, G, M): return False
    return len(F) > 500
check('R088 small cases: all formulas of two levels, domains up to 3, E with a bound variable', sample)

def capture():
    D, f = range(2), ('X', 'y', ('M', 'y'))
    M = set(D)
    return ev(f, D, {}, naive, set(), M) and not ev(star(f), D, {}, naive, set(), M)
check('R088 proviso: substituting without renaming bound variables is wrong', capture)

def russell():
    for size in range(1, 5):
        cells = [(i, j) for i in range(size) for j in range(size)]
        for bits in range(1 << len(cells)):
            R = {c for k, c in enumerate(cells) if bits >> k & 1}
            if any(all(((t, s) in R) == ((t, t) not in R) for t in range(size)) for s in range(size)):
                return False
    return True
check('R088 proviso: no object M has (a in M iff not a in a) for all objects a (up to 4)', russell)
