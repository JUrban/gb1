"""Checks for item 20 (R196, R198, R199).  Self-contained proof checker plus finite checks.

Terms: a variable or constant is a string; an application is (f, t1, ...).
Formulas: ('=', s, t), ('Z', t), ('~', F), ('&', F, G), ('|', F, G), ('->', F, G), ('all', x, F).

A derivation is a list of steps (rule, formula, data):
  eq    an instance of a listed equation/axiom of the system: data = (name, substitution)
  refl  t = t                       (only if the system has unrestricted a=a)
  reflZ Z t -> t = t                (page 115 form)
  leib  [Zs & Zt ->] (s=t -> (A(s) -> A(t))): data = (s, t, hole, A)
  ind   A(0) & all x.(A(x)->A(x')) -> [Z b ->] A(b) resp. A(b): data = (x, A, b)
  gen   all x.F from step i         (no hypotheses with x exist: every line is a theorem)
  prop  propositional consequence of earlier steps: data = list of indices
"""
import itertools

def Eq(s, t): return ('=', s, t)
def Imp(a, b): return ('->', a, b)
def And(a, b): return ('&', a, b)
def Or(a, b): return ('|', a, b)
def Not(a): return ('~', a)
def Z(t): return ('Z', t)
def S(t): return ('S', t)
def D(t): return ('d', t)

def sub(e, m):
    """Simultaneous substitution of terms for variables; quantified variable is not replaced."""
    if isinstance(e, str):
        return m.get(e, e)
    if e[0] == 'all':
        m2 = {k: v for k, v in m.items() if k != e[1]}
        assert all(not occurs(e[1], v) for v in m2.values()), "capture"
        return ('all', e[1], sub(e[2], m2))
    return (e[0],) + tuple(sub(x, m) for x in e[1:])

def occurs(x, e):
    if isinstance(e, str):
        return e == x
    return any(occurs(x, y) for y in e[1:])

def atoms(F, acc):
    if F[0] in ('~', '&', '|', '->'):
        for G in F[1:]:
            atoms(G, acc)
    elif F not in acc:
        acc.append(F)

def val(F, v):
    if F[0] == '~': return not val(F[1], v)
    if F[0] == '&': return val(F[1], v) and val(F[2], v)
    if F[0] == '|': return val(F[1], v) or val(F[2], v)
    if F[0] == '->': return (not val(F[1], v)) or val(F[2], v)
    return v[F]

def follows(prem, concl):
    acc = []
    for F in prem + [concl]:
        atoms(F, acc)
    assert len(acc) <= 14
    for bits in itertools.product((False, True), repeat=len(acc)):
        v = dict(zip(acc, bits))
        if all(val(p, v) for p in prem) and not val(concl, v):
            return False
    return True

def check(deriv, sys_):
    """sys_: dict with 'axioms' {name: formula}, 'refl', 'reflZ', 'leibZ', 'indZ' flags."""
    done = []
    for n, (rule, F, data) in enumerate(deriv):
        if rule == 'eq':
            name, m = data
            ok = name in sys_['axioms'] and F == sub(sys_['axioms'][name], m)
        elif rule == 'refl':
            ok = bool(sys_.get('refl')) and F[0] == '=' and F[1] == F[2]
        elif rule == 'reflZ':
            ok = bool(sys_.get('reflZ')) and F[0] == '->' and F[2][0] == '=' and F[2][1] == F[2][2] and F[1] == Z(F[2][1])
        elif rule == 'leib':
            s, t, h, A = data
            G = Imp(Eq(s, t), Imp(sub(A, {h: s}), sub(A, {h: t})))
            if sys_.get('leibZ'):
                G = Imp(And(Z(s), Z(t)), G)
            ok = F == G
        elif rule == 'ind':
            x, A, b = data
            concl = sub(A, {x: b})
            if sys_.get('indZ'):
                concl = Imp(Z(b), concl)
            G = Imp(And(sub(A, {x: '0'}), ('all', x, Imp(A, sub(A, {x: S(x)})))), concl)
            ok = F == G
        elif rule == 'gen':
            i, x = data
            ok = 0 <= i < n and F == ('all', x, done[i])
        elif rule == 'prop':
            ok = all(0 <= i < n for i in data) and follows([done[i] for i in data], F)
        else:
            ok = False
        if not ok:
            return False
        done.append(F)
    return True

class P:
    def __init__(self): self.l = []
    def add(self, rule, F, data=None):
        self.l.append((rule, F, data)); return len(self.l) - 1
    def f(self, i): return self.l[i][1]
    def prop(self, F, *idx): return self.add('prop', F, list(idx))
    def leib(self, s, t, h, A, Zp=False):
        G = Imp(Eq(s, t), Imp(sub(A, {h: s}), sub(A, {h: t})))
        if Zp: G = Imp(And(Z(s), Z(t)), G)
        return self.add('leib', G, (s, t, h, A))
    def sym(self, i):
        """from step i: s = t (unrestricted refl and leib) get t = s"""
        s, t = self.f(i)[1], self.f(i)[2]
        r = self.add('refl', Eq(s, s))
        k = self.leib(s, t, 'w', Eq('w', s))
        return self.prop(Eq(t, s), i, r, k)
    def trans(self, i, j):
        """from r = s (step i) and s = t (step j) get r = t"""
        r, s, t = self.f(i)[1], self.f(i)[2], self.f(j)[2]
        assert self.f(j)[1] == s
        k = self.leib(s, t, 'w', Eq(r, 'w'))
        return self.prop(Eq(r, t), i, j, k)

RESULTS = []
def report(ok, text):
    RESULTS.append(ok)
    print("K%02d %s %s" % (len(RESULTS), "PASS" if ok else "FAIL", text))

# ---------- R199: uniqueness, without and with a parameter ----------
def uniqueness(param):
    pv = ('p',) if param else ()
    def y(f, n, q): return (f,) + q + (n,)
    def base(q): return ('c',) + q if q else 'c'
    def step(u, n, q): return ('b', u, n) + q
    av = ('q',) if param else ()
    ax = {}
    for f in 'fg':
        ax[f + '0'] = Eq(y(f, '0', av), base(av))
        ax[f + 'S'] = Eq(y(f, S('n'), av), step(y(f, 'n', av), 'n', av))
    sysm = {'axioms': ax, 'refl': True}
    m = {'q': 'p'} if param else {}
    d = P()
    f0 = d.add('eq', Eq(y('f', '0', pv), base(pv)), ('f0', m))
    g0 = d.add('eq', Eq(y('g', '0', pv), base(pv)), ('g0', m))
    A0 = d.trans(f0, d.sym(g0))
    fa, ga = y('f', 'a', pv), y('g', 'a', pv)
    bf, bg = step(fa, 'a', pv), step(ga, 'a', pv)
    r = d.add('refl', Eq(bf, bf))
    k = d.leib(fa, ga, 'w', Eq(bf, step('w', 'a', pv)))
    cong = d.prop(Imp(Eq(fa, ga), Eq(bf, bg)), r, k)
    m2 = dict(m, n='a')
    fS = d.add('eq', Eq(y('f', S('a'), pv), bf), ('fS', m2))
    gS = d.add('eq', Eq(y('g', S('a'), pv), bg), ('gS', m2))
    gSs = d.sym(gS)
    fs, gs = y('f', S('a'), pv), y('g', S('a'), pv)
    k1 = d.leib(bf, bg, 'w', Eq(fs, 'w'))
    k2 = d.leib(bg, gs, 'w', Eq(fs, 'w'))
    st = d.prop(Imp(Eq(fa, ga), Eq(fs, gs)), cong, fS, gSs, k1, k2)
    gen = d.add('gen', ('all', 'a', d.f(st)), (st, 'a'))
    A = Eq(y('f', 'a', pv), y('g', 'a', pv))
    goal = Eq(y('f', 't', pv), y('g', 't', pv))
    ind = d.add('ind', Imp(And(sub(A, {'a': '0'}), ('all', 'a', Imp(A, sub(A, {'a': S('a')})))), goal), ('a', A, 't'))
    end = d.prop(goal, A0, gen, ind)
    return d, sysm, end, goal

for param in (False, True):
    d, sysm, end, goal = uniqueness(param)
    report(check(d.l, sysm) and d.f(end) == goal,
           "R199 uniqueness %s parameter: derivation of f(t)=g(t), %d steps" % ("with a" if param else "without", len(d.l)))

# ---------- R199: a value for each numeral ----------
def num(k):
    t = '0'
    for _ in range(k): t = S(t)
    return t

def value(K):
    ax = {'y0': Eq(('y', '0'), 'c'), 'yS': Eq(('y', S('n')), ('b', ('y', 'n'), 'n'))}
    d = P()
    cur = d.add('eq', ax['y0'], ('y0', {}))
    t = 'c'
    for k in range(K):
        e = d.add('eq', Eq(('y', num(k + 1)), ('b', ('y', num(k)), num(k))), ('yS', {'n': num(k)}))
        lk = d.leib(('y', num(k)), t, 'w', Eq(('y', num(k + 1)), ('b', 'w', num(k))))
        t = ('b', t, num(k))
        cur = d.prop(Eq(('y', num(k + 1)), t), cur, e, lk)
    return d, {'axioms': ax, 'refl': True}, cur, Eq(('y', num(K)), t), t

ok, sizes = True, []
for K in range(0, 31):
    d, sysm, end, goal, t = value(K)
    ok &= check(d.l, sysm) and d.f(end) == goal and not occurs('y', t) and all(s[0] != 'ind' for s in d.l)
    sizes.append(len(d.l))
report(ok and all(sizes[k + 1] - sizes[k] == 3 for k in range(30)),
       "R199 numerals 0..30: y(k) = term without y, no induction, each numeral adds the same 3 steps")

# the checker is not vacuous
d, sysm, end, goal, t = value(3)
bad = list(d.l); bad[end] = ('prop', Eq(('y', num(3)), 'c'), bad[end][2])
du, su, eu, gu = uniqueness(False)
less = dict(su, axioms={k: v for k, v in su['axioms'].items() if k != 'gS'})
tam = list(du.l); j = [s[0] for s in tam].index('ind'); tam[j] = ('ind', du.f(eu), tam[j][2])
report(not check(bad, sysm) and not check(du.l, less) and not check(tam, su),
       'checker rejects a wrong value, a missing equation and a false induction instance')

# ---------- R199: existence, brute force on initial segments ----------
def exist(V, m):
    cnt = 0
    keys = [(u, n) for u in range(V) for n in range(m)]
    seqs = list(itertools.product(range(V), repeat=m + 1))
    for table in itertools.product(range(V), repeat=len(keys)):
        b = dict(zip(keys, table))
        good = [s for s in seqs if all(s[n + 1] == b[s[n], n] for n in range(m))]
        if sorted(s[0] for s in good) != list(range(V)):
            return 0
        cnt += V
    return cnt

c1, c2 = exist(2, 4), exist(3, 3)
report(c1 == 512 and c2 == 59049,
       "R199 all (c,b): exactly one solution on 0..m (2 values, m=4: %d cases; 3 values, m=3: %d cases)" % (c1, c2))

# ---------- R199: d(a') = a as part of a recursion (page 83) ----------
ax = {'d0': Eq(D('0'), '0'), 'dS': Eq(D(S('n')), ('b', D('n'), 'n')), 'bdef': Eq(('b', 'u', 'n'), 'n')}
d = P()
e1 = d.add('eq', Eq(D(S('a')), ('b', D('a'), 'a')), ('dS', {'n': 'a'}))
e2 = d.add('eq', Eq(('b', D('a'), 'a'), 'a'), ('bdef', {'u': D('a'), 'n': 'a'}))
end = d.trans(e1, e2)
report(check(d.l, {'axioms': ax, 'refl': True}) and d.f(end) == Eq(D(S('a')), 'a'),
       "R199 d(a')=a follows from the schema instance d0=0, d(n')=b(dn,n), b(u,n)=n")

# ---------- R196: remark, 0 is the only number that follows none ----------
ax = {'dS': Eq(D(S('n')), 'n')}
d = P()
A = Or(Eq('x', '0'), Eq('x', S(D('x'))))
r0 = d.add('refl', Eq('0', '0'))
A0 = d.prop(sub(A, {'x': '0'}), r0)
e = d.add('eq', Eq(D(S('x')), 'x'), ('dS', {'n': 'x'}))
es = d.sym(e)
r = d.add('refl', Eq(S('x'), S('x')))
k = d.leib('x', D(S('x')), 'w', Eq(S('x'), S('w')))
st = d.prop(Imp(A, sub(A, {'x': S('x')})), es, r, k)
g = d.add('gen', ('all', 'x', d.f(st)), (st, 'x'))
goal = sub(A, {'x': 't'})
i = d.add('ind', Imp(And(sub(A, {'x': '0'}), ('all', 'x', d.f(st))), goal), ('x', A, 't'))
end = d.prop(goal, A0, g, i)
report(check(d.l, {'axioms': ax, 'refl': True}) and d.f(end) == goal,
       "R196 from d(a')=a and induction: t=0 or t=(dt)'")

# ---------- R198: the system of page 82 r16-r21 does not give a'=b' -> a=b ----------
dom = range(4)                      # 0,1,2 numbers, 3 not a number
Zs = {0, 1, 2}
suc = {0: 1, 1: 2, 2: 1, 3: 3}
dlt = {0: 0, 1: 3, 2: 1, 3: 3}
E = {(x, x) for x in dom} | {(3, 0), (3, 2)}
preds = [set(c) for r in range(5) for c in itertools.combinations(dom, r)]
imp = lambda p, q: (not p) or q
axioms_ok = (
    0 in Zs and all(imp(a in Zs, suc[a] in Zs) for a in dom)
    and all(imp(a in Zs, (suc[a], 0) not in E) for a in dom)
    and all(imp(a in Zs, (dlt[suc[a]], a) in E) for a in dom)
    and all(imp(0 in A and all(imp(a in A, suc[a] in A) for a in dom), imp(b in Zs, b in A)) for A in preds for b in dom)
    and all((a, a) in E for a in dom)
    and all(imp(a in Zs and b in Zs, imp((a, b) in E, imp(a in A, b in A))) for A in preds for a in dom for b in dom))
lost = 0 in Zs and 2 in Zs and (suc[0], suc[2]) in E and (0, 2) not in E
report(axioms_ok and lost, "R198 four-element model of all of r16-r21 and a=a with 0'=2' and not 0=2 (all 16 predicates)")

# ---------- R198: with page 115 (premise struck, Za -> a=a) the formula is derivable ----------
def inj(variant):
    ax = {'dS': Imp(Z('n'), Eq(D(S('n')), 'n')), 'ZS': Imp(Z('n'), Z(S('n')))}
    if variant == 'Zd':
        ax['Zd'] = Imp(Z('n'), Z(D('n')))
    sysm = {'axioms': ax, 'indZ': True}
    if variant == '115': sysm['reflZ'] = True
    else: sysm.update(refl=True, leibZ=True)
    Zp = variant != '115'
    d = P()
    a1, b1 = S('a'), S('b')
    da, db = D(a1), D(b1)
    dA = d.add('eq', Imp(Z('a'), Eq(da, 'a')), ('dS', {'n': 'a'}))
    dB = d.add('eq', Imp(Z('b'), Eq(db, 'b')), ('dS', {'n': 'b'}))
    sA = d.add('eq', Imp(Z('a'), Z(a1)), ('ZS', {'n': 'a'}))
    sB = d.add('eq', Imp(Z('b'), Z(b1)), ('ZS', {'n': 'b'}))
    extra = []
    if variant == '115':
        # A(w) := not Z w, from d(a') = a: gives Z a -> Z(d a')
        k = d.leib(da, 'a', 'w', Not(Z('w')))
        extra.append(d.prop(Imp(Z('a'), Z(da)), dA, k))
        extra.append(d.add('reflZ', Imp(Z(da), Eq(da, da))))
    else:
        if variant == 'Zd':
            extra.append(d.add('eq', Imp(Z(a1), Z(da)), ('Zd', {'n': a1})))
            extra.append(d.add('eq', Imp(Z(b1), Z(db)), ('Zd', {'n': b1})))
        extra.append(d.add('refl', Eq(da, da)))
    k1 = d.leib(a1, b1, 'w', Eq(da, D('w')), Zp)
    k2 = d.leib(da, 'a', 'w', Eq('w', db), Zp)
    k3 = d.leib(db, 'b', 'w', Eq('a', 'w'), Zp)
    goal = Imp(And(Z('a'), Z('b')), Imp(Eq(a1, b1), Eq('a', 'b')))
    end = len(d.l)
    d.prop(goal, dA, dB, sA, sB, k1, k2, k3, *extra)
    return check(d.l, sysm) and d.f(end) == goal

report(inj('115'), "R198 page-115 equality axioms: Za&Zb -> (a'=b' -> a=b) derived")
report(inj('Zd'), "R198 page-82 premise kept plus Za -> Z(da): the same formula derived")
report(not inj('82'), "R198 the same proof lines without Za -> Z(da) do not yield it (control only)")

print("passed %d of %d" % (sum(RESULTS), len(RESULTS)))
