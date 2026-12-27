"""R084: a checked derivation of the contradiction of the set of all ordinals.

A step passes only if it follows from (facts already in the context) plus (the cited ground
instances of axioms, definitions and earlier lemmas) by propositional logic with equality.
Universal introduction is allowed only for constants that occur in no fact of the context.
Atoms: ('in',a,b) ('eq',a,b) ('Ord'|'Tr'|'Tri'|'WF',a) ('Sub',a,b) ('Min',m,S) ('HasMin',S).
"""
import itertools

def N(f): return ('not', f)
def A(*f): return ('and',) + f
def V(*f): return ('or',) + f
def I(a, b): return ('imp', a, b)
def E(a, b): return ('iff', a, b)
def mem(a, b): return ('in', a, b)
def eq(a, b): return ('eq', a, b)
FALSE = ('or',)
CONN = ('not', 'and', 'or', 'imp', 'iff')

def atoms(f, out):
    if f[0] in CONN:
        for g in f[1:]: atoms(g, out)
    else: out.add(f)

def subterms(t, out):
    out.add(t)
    if isinstance(t, tuple):
        for u in t[1:]: subterms(u, out)

def terms(fs):
    ats, out = set(), set()
    for f in fs: atoms(f, ats)
    for a in ats:
        for t in a[1:]: subterms(t, out)
    return out

def val(f, m):
    """three-valued evaluation"""
    k = f[0]
    if k == 'not':
        v = val(f[1], m); return None if v is None else not v
    if k in ('and', 'or'):
        stop = (k == 'or'); unk = False
        for g in f[1:]:
            v = val(g, m)
            if v is stop: return stop
            if v is None: unk = True
        return None if unk else not stop
    if k == 'imp': return val(('or', N(f[1]), f[2]), m)
    if k == 'iff':
        a, b = val(f[1], m), val(f[2], m)
        return None if a is None or b is None else a == b
    if k == 'eq':
        if f[1] == f[2]: return True
        f = ('eq',) + tuple(sorted(f[1:], key=repr))
    return m.get(f)

def key(a):
    return ('eq',) + tuple(sorted(a[1:], key=repr)) if a[0] == 'eq' else a

def sat(fs, m):
    pending = []
    for f in fs:
        v = val(f, m)
        if v is False: return False
        if v is None: pending.append(f)
    if not pending: return True
    ats = set(); atoms(pending[0], ats)
    for a in sorted(ats, key=repr):
        if a[0] == 'eq' and a[1] == a[2]: continue
        if key(a) not in m:
            for b in (True, False):
                m2 = dict(m); m2[key(a)] = b
                if sat(pending, m2): return True
            return False
    return False

def equality_axioms(fs):
    ts = sorted(terms(fs), key=repr)
    ats = set()
    for f in fs: atoms(f, ats)
    eqs = [a for a in ats if a[0] == 'eq' and a[1] != a[2]]
    if not eqs: return []
    out = []
    for a, b, c in itertools.permutations(ts, 3):
        out.append(I(A(eq(a, b), eq(b, c)), eq(a, c)))
    preds = {a for a in ats if a[0] != 'eq'}
    for a, b in itertools.permutations(ts, 2):
        for p in preds:
            for i in range(1, len(p)):
                if p[i] == a:
                    q = p[:i] + (b,) + p[i + 1:]
                    out.append(I(eq(a, b), E(p, q)))
    return out

def entails(premises, goal):
    fs = list(premises) + [N(goal)]
    return not sat(fs + equality_axioms(fs), {})

class Ctx:
    def __init__(self, facts=()):
        self.facts = list(facts); self.log = []
    def step(self, goal, *cites, label=''):
        prem = self.facts + list(cites)
        if not entails(prem, goal):
            raise ValueError('step does not follow: %s %r' % (label, goal))
        self.facts.append(goal); self.log.append(goal)
    def fresh(self, names):
        used = terms(self.facts)
        for n in names:
            if n in used: raise ValueError('constant not fresh: %s' % n)
    def sub(self, assume):
        c = Ctx(self.facts + [assume]); c.log = self.log
        return c
    def forall(self, names, assume, goal, body, label=''):
        """prove assume -> goal for fresh constants"""
        self.fresh(names)
        c = self.sub(assume)
        body(c)
        if not entails(c.facts, goal):
            raise ValueError('subproof does not reach goal: %s' % label)

def refute(c, assume, body):
    """assume, reach a contradiction, conclude the negation"""
    s = c.sub(assume); body(s)
    if not entails(s.facts, FALSE): raise ValueError('no contradiction from %r' % (assume,))
    c.facts.append(N(assume)); c.log.append(N(assume))

def not_sub(c, b, a, e):
    """from not Sub(b,a): an element e of b that is not in a"""
    if ('not', ('Sub', b, a)) not in c.facts: raise ValueError('not_sub without premise')
    c.fresh([e])
    for f in (('in', e, b), ('not', ('in', e, a))):
        c.facts.append(f); c.log.append(f)

def cases_empty(c, k, goal, some, none, e='e'):
    """either k has an element e (fresh), or no d is in k (instances given on demand)"""
    c.fresh([e])
    if e in terms([goal]): raise ValueError('witness occurs in goal')
    s = c.sub(('in', e, k)); some(s, e)
    if not entails(s.facts, goal): raise ValueError('case some')
    t = c.sub(('and',))
    def inst(d): return ('not', ('in', d, k))
    none(t, inst)
    if not entails(t.facts, goal): raise ValueError('case none')
    c.facts.append(goal); c.log.append(goal)

# ---- axioms and definitions, as ground instances ----
def ext(a, b): return I(A(('Sub', a, b), ('Sub', b, a)), eq(a, b))
def sub_e(a, b, z): return I(A(('Sub', a, b), mem(z, a)), mem(z, b))
def ord_def(a): return E(('Ord', a), A(('Tr', a), ('Tri', a), ('WF', a)))
def tr_e(a, y, z): return I(A(('Tr', a), mem(y, a), mem(z, y)), mem(z, a))
def tri_e(a, y, z): return I(A(('Tri', a), mem(y, a), mem(z, a)), V(mem(y, z), eq(y, z), mem(z, y)))
def mn(a, S): return ('min', a, S)
def wf_e(a, S, w): return I(A(('WF', a), ('Sub', S, a), mem(w, S)), mem(mn(a, S), S))
def wf_m(a, S, w, d): return I(A(('WF', a), ('Sub', S, a), mem(w, S)), N(A(mem(d, mn(a, S)), mem(d, S))))
def hasmin_i(m, S): return I(('Min', m, S), ('HasMin', S))
def cap(a, b): return ('cap', a, b)
def diff(a, b): return ('diff', a, b)
def cap_d(a, b, z): return E(mem(z, cap(a, b)), A(mem(z, a), mem(z, b)))
def diff_d(a, b, z): return E(mem(z, diff(a, b)), A(mem(z, a), N(mem(z, b))))
def pair(a, b): return ('pair', a, b)
def pair_d(a, b, z): return E(mem(z, pair(a, b)), V(eq(z, a), eq(z, b)))
def trip(a, b, c): return ('trip', a, b, c)
def trip_d(a, b, c, z): return E(mem(z, trip(a, b, c)), V(eq(z, a), eq(z, b), eq(z, c)))
def all_ord(z): return E(mem(z, 'O'), ('Ord', z))      # the assumption to be refuted

# ---- introduction rules (generalisation over fresh constants) ----
def sub_i(c, a, b, body=None, z='z0'):
    def run(s):
        if body: body(s, z)
    c.forall([z], mem(z, a), mem(z, b), run, 'Sub')
    c.facts.append(('Sub', a, b)); c.log.append(('Sub', a, b))

def min_i(c, m, S, body, d='d0'):
    c.fresh([d])
    s = c.sub(('eq', m, m)); body(s, d)
    if not entails(s.facts, A(mem(m, S), N(A(mem(d, m), mem(d, S))))):
        raise ValueError('not a minimum')
    c.facts.append(('Min', m, S)); c.log.append(('Min', m, S))

def _add(c, f): c.facts.append(f); c.log.append(f)

def tri_i(c, a, y, z, body):
    c.forall([y, z], A(mem(y, a), mem(z, a)), V(mem(y, z), eq(y, z), mem(z, y)), body, 'Tri')
    _add(c, ('Tri', a))

def tr_i(c, a, u, v, body):
    c.forall([u, v], A(mem(u, a), mem(v, u)), mem(v, a), body, 'Tr')
    _add(c, ('Tr', a))

def wf_i(c, a, S, w, body):
    c.forall([S, w], A(('Sub', S, a), mem(w, S)), ('HasMin', S), body, 'WF')
    _add(c, ('WF', a))

def implies(c, p, goal, body):
    s = c.sub(p); body(s)
    if not entails(s.facts, goal): raise ValueError('implication not reached')
    _add(c, I(p, goal))

# ---- lemmas: (hypotheses) -> (conclusion) ----
# L1  Ord(a), x in a            ->  not x in x
# L2  Ord(a), x in a            ->  Ord(x)
# L3  Ord(a), Ord(b), Sub(a,b), a!=b, Tr(a)  ->  a in b
# L4  Ord(a), Ord(b)            ->  a in b or a=b or b in a
# L5  every x: x in O <-> Ord(x) ->  contradiction
def L1i(a, x): return I(A(('Ord', a), mem(x, a)), N(mem(x, x)))
def L2i(a, x): return I(A(('Ord', a), mem(x, a)), ('Ord', x))
def L3i(a, b): return I(A(('Ord', a), ('Ord', b), ('Sub', a, b), N(eq(a, b))), mem(a, b))
def L4i(a, b): return I(A(('Ord', a), ('Ord', b)), V(mem(a, b), eq(a, b), mem(b, a)))

def lemma1():
    a, x = 'a', 'x'
    c = Ctx([('Ord', a), mem(x, a), mem(x, x)])
    S = pair(x, x)
    sub_i(c, S, a, lambda s, z: s.step(mem(z, a), pair_d(x, x, z)))
    c.step(mem(x, S), pair_d(x, x, x))
    m = mn(a, S)
    c.step(mem(m, S), ord_def(a), wf_e(a, S, x))
    c.step(eq(m, x), pair_d(x, x, m))
    c.step(FALSE, ord_def(a), wf_m(a, S, x, x))
    return c

def lemma2():
    a, x = 'a', 'x'
    c = Ctx([('Ord', a), mem(x, a)])
    c.step(A(('Tr', a), ('Tri', a), ('WF', a)), ord_def(a))
    sub_i(c, x, a, lambda s, z: s.step(mem(z, a), tr_e(a, x, z)))
    # Tri(x)
    y, z = 'y1', 'z1'
    def tri(s):
        s.step(A(mem(y, a), mem(z, a)), sub_e(x, a, y), sub_e(x, a, z))
        s.step(V(mem(y, z), eq(y, z), mem(z, y)), tri_e(a, y, z))
    tri_i(c, x, y, z, tri)
    # Tr(x): u in x, v in u -> v in x
    u, v = 'u2', 'v2'
    def tr(s):
        s.step(mem(u, a), sub_e(x, a, u))
        s.step(mem(v, a), tr_e(a, u, v))
        s.step(V(mem(v, x), eq(v, x), mem(x, v)), tri_e(a, v, x))
        # no two-cycle: x = v
        T = pair(x, u)
        def two(t):
            sub_i(t, T, a, lambda q, w: q.step(mem(w, a), pair_d(x, u, w)), z='z3')
            t.step(A(mem(x, T), mem(u, T)), pair_d(x, u, x), pair_d(x, u, u))
            m = mn(a, T)
            t.step(mem(m, T), wf_e(a, T, x))
            t.step(V(eq(m, x), eq(m, u)), pair_d(x, u, m))
            t.step(FALSE, wf_m(a, T, x, u), wf_m(a, T, x, x))
        refute(s, eq(v, x), two)
        # no three-cycle: x in v
        R = trip(x, u, v)
        def three(r):
            sub_i(r, R, a, lambda q, w: q.step(mem(w, a), trip_d(x, u, v, w)), z='z4')
            r.step(A(mem(x, R), mem(u, R), mem(v, R)),
                   trip_d(x, u, v, x), trip_d(x, u, v, u), trip_d(x, u, v, v))
            m = mn(a, R)
            r.step(mem(m, R), wf_e(a, R, x))
            r.step(V(eq(m, x), eq(m, u), eq(m, v)), trip_d(x, u, v, m))
            r.step(FALSE, wf_m(a, R, x, u), wf_m(a, R, x, v), wf_m(a, R, x, x))
        refute(s, mem(x, v), three)
        s.step(mem(v, x))
    tr_i(c, x, u, v, tr)
    # WF(x)
    S, w = 'S5', 'w5'
    def wf(s):
        sub_i(s, S, a, lambda q, z: q.step(mem(z, a), sub_e(S, x, z), sub_e(x, a, z)), z='z5')
        m = mn(a, S)
        s.step(mem(m, S), wf_e(a, S, w))
        min_i(s, m, S, lambda q, d: q.step(N(A(mem(d, m), mem(d, S))), wf_m(a, S, w, d)), d='d5')
        s.step(('HasMin', S), hasmin_i(m, S))
    wf_i(c, x, S, w, wf)
    c.step(('Ord', x), ord_def(x))
    return c

def lemma3():
    a, b = 'a', 'b'
    c = Ctx([('Ord', a), ('Ord', b), ('Sub', a, b), N(eq(a, b))])
    D = diff(b, a)
    c.step(A(('Tr', a), ('Tr', b), ('Tri', b), ('WF', b)), ord_def(a), ord_def(b))
    sub_i(c, D, b, lambda s, z: s.step(mem(z, b), diff_d(b, a, z)))
    # b\a is not empty
    c.step(N(('Sub', b, a)), ext(a, b))
    e = 'e'
    not_sub(c, b, a, e)
    c.step(mem(e, D), diff_d(b, a, e))
    g = mn(b, D)
    c.step(mem(g, D), wf_e(b, D, e))
    c.step(A(mem(g, b), N(mem(g, a))), diff_d(b, a, g))
    sub_i(c, g, a, lambda s, z: (
        s.step(mem(z, b), tr_e(b, g, z)),
        s.step(mem(z, a), wf_m(b, D, e, z), diff_d(b, a, z))), z='z7')
    def back(s, z):
        s.step(mem(z, b), sub_e(a, b, z))
        s.step(V(mem(z, g), eq(z, g), mem(g, z)), tri_e(b, z, g))
        s.step(mem(z, g), tr_e(a, z, g))
    sub_i(c, a, g, back, z='z8')
    c.step(eq(g, a), ext(g, a))
    c.step(mem(a, b))
    return c

def lemma4():
    a, b = 'a', 'b'
    c = Ctx([('Ord', a), ('Ord', b)])
    k = cap(a, b)
    c.step(A(('Tr', a), ('Tr', b)), ord_def(a), ord_def(b))
    sub_i(c, k, a, lambda s, z: s.step(mem(z, a), cap_d(a, b, z)))
    sub_i(c, k, b, lambda s, z: s.step(mem(z, b), cap_d(a, b, z)), z='z9')
    # k is an ordinal
    c.step(A(('Tri', a), ('WF', a)), ord_def(a))
    y, z = 'y10', 'z10'
    tri_i(c, k, y, z,
          lambda s: (s.step(A(mem(y, a), mem(z, a)), cap_d(a, b, y), cap_d(a, b, z)),
                     s.step(V(mem(y, z), eq(y, z), mem(z, y)), tri_e(a, y, z))))
    u, v = 'u11', 'v11'
    tr_i(c, k, u, v,
         lambda s: s.step(mem(v, k), cap_d(a, b, u), cap_d(a, b, v), tr_e(a, u, v), tr_e(b, u, v)))
    S, w = 'S12', 'w12'
    def wf(s):
        sub_i(s, S, a, lambda q, t: q.step(mem(t, a), sub_e(S, k, t), sub_e(k, a, t)), z='z12')
        m = mn(a, S)
        s.step(mem(m, S), wf_e(a, S, w))
        min_i(s, m, S, lambda q, d: q.step(N(A(mem(d, m), mem(d, S))), wf_m(a, S, w, d)), d='d12')
        s.step(('HasMin', S), hasmin_i(m, S))
    wf_i(c, k, S, w, wf)
    c.step(('Ord', k), ord_def(k))
    c.step(V(eq(k, a), eq(k, b)), L3i(k, a), L3i(k, b), cap_d(a, b, k), L1i(a, k))
    def left(s):
        sub_i(s, a, b, lambda q, t: q.step(mem(t, b), cap_d(a, b, t)), z='z13')
        s.step(V(mem(a, b), eq(a, b)), L3i(a, b))
    implies(c, eq(k, a), V(mem(a, b), eq(a, b)), left)
    def right(s):
        sub_i(s, b, a, lambda q, t: q.step(mem(t, a), cap_d(a, b, t)), z='z14')
        s.step(V(mem(b, a), eq(a, b)), L3i(b, a))
    implies(c, eq(k, b), V(mem(b, a), eq(a, b)), right)
    c.step(V(mem(a, b), eq(a, b), mem(b, a)))
    return c

def lemma5(assume=True):
    c = Ctx([])
    def O(z): return all_ord(z) if assume else ('and',)
    # O is transitive
    u, v = 'u', 'v'
    tr_i(c, 'O', u, v, lambda s: s.step(mem(v, 'O'), O(u), O(v), L2i(u, v)))
    # O is linearly ordered by membership
    y, z = 'y', 'z'
    tri_i(c, 'O', y, z, lambda s: s.step(V(mem(y, z), eq(y, z), mem(z, y)), O(y), O(z), L4i(y, z)))
    # every non-empty part of O has a first element
    S, w = 'S', 'w'
    def wf(s):
        s.step(('Ord', w), sub_e(S, 'O', w), O(w))
        k = cap(w, S)
        s.step(('Tr', w), ord_def(w))
        def some(q, e):          # w meets S: the first element of the meet in w
            sub_i(q, k, w, lambda p, x: p.step(mem(x, w), cap_d(w, S, x)), z='z15')
            m = mn(w, k)
            q.step(mem(m, k), ord_def(w), wf_e(w, k, e))
            q.step(A(mem(m, w), mem(m, S)), cap_d(w, S, m))
            min_i(q, m, S, lambda p, d: p.step(N(A(mem(d, m), mem(d, S))),
                  tr_e(w, m, d), cap_d(w, S, d), ord_def(w), wf_m(w, k, e, d)), d='d2')
            q.step(('HasMin', S), hasmin_i(m, S))
        def none(q, inst):       # w does not meet S: w itself is first
            def body(p, d):
                p.facts.append(inst(d))
                p.step(N(A(mem(d, w), mem(d, S))), cap_d(w, S, d))
            min_i(q, w, S, body, d='d1')
            q.step(('HasMin', S), hasmin_i(w, S))
        cases_empty(s, k, ('HasMin', S), some, none)
    wf_i(c, 'O', S, w, wf)
    c.step(('Ord', 'O'), ord_def('O'))
    c.step(mem('O', 'O'), O('O'))
    c.step(FALSE, L1i('O', 'O'))
    return c
