"""python -I -B checks/run_all.py : one line a claim (L-number, PASS or FAIL, what was computed)."""
import sys, os, random, itertools
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', 'tools')]
from engine import *
import logic
C = []
def c(l, txt):
    def w(f): C.append((l, f, txt)); return f
    return w
def proofs(n, steps=9, ax=AX, ind=False, seed=0):
    for i in range(n):
        r = random.Random(seed + i); random.seed(seed + i); yield rproof(r, steps, ax, ind)
def tree(p): return elim(p, *close(con(p), {}, {}))
K = lambda t: eq(('d', ('s', t)), t)                     # a sample formula for the induction letter
def nom(F): return (('_0',), F)                          # a formula for Aa, nominal variable _0
N = V('_0')
def closed(d):                                           # closed terms from 0, stroke, delta
    L = [O]
    for _ in range(d): L = list(dict.fromkeys(L + [(k, t) for t in L for k in 'sd']))
    return L

# ---------------- page 86
def narrow(t):                                           # strokes on the basic signs only (86 r03-r07 to the letter)
    if t[0] == 'f': return all(narrow(u) for u in t[2])
    while t[0] == 's': t = t[1]
    return t[0] in 'v0'
@c('L01', 'function term put for a in the axiom: is the result a term by the wider concept')
def f():
    phi = ('f', 'phi', (V('b'),)); r = sf(NZ, {'a': phi}, {})[1][1]
    def wide(t): return t[0] in 'v0' or (all(map(wide, t[2])) if t[0] == 'f' else t[0] in 'sd' and wide(t[1]))
    assert not narrow(r)                                 # the first formalisation (narrow concept) fails
    return wide(r)
@c('L02', 'in the bound example a is not free, in a=0 it is')
def f():
    free = lambda t: set() if t[0] == '0' else {t[1]} if t[0] == 'v' else free(t[2]) - {t[1]} if t[0] == 'eps' else free(t[1]) | free(t[2])
    return free(('eps', 'a', eq(a, O))) == set() and free(eq(a, O)) == {'a'}
@c('L03', 'first Aa, then a := term: equals the direct substitution, 300 random cases')
def f():
    for i in range(300):
        r = random.Random(i); G = sf(rform(r, 2), {}, {'F': nom(NUMERICAL), 'A': ((), REFL), 'B': ((), NZ)}); t = rterm(r)
        if sf(sf(P('F', a), {}, {'F': nom(sf(G, {'a': N}, {}))}), {'a': t}, {}) != sf(P('F', t), {}, {'F': nom(sf(G, {'a': N}, {}))}): return False
    return True
@c('L04', 'one formula for all places keeps A0->A0 richtig, two different ones make it falsch')
def f():
    F = imp(P('F', O), P('F', O)); same = all(true(sf(F, {}, {'F': nom(eq(N, num(k)))})) for k in range(4))
    return same and not true(imp(eq(O, O), eq(O, num(1))))
@c('L05', 'nominal variable b instead of a gives the same result')
def f():
    return all(sf(eq(('d', a), a), {'a': t}, {}) == sf(eq(('d', b), b), {'b': t}, {}) for t in closed(4))
# ---------------- page 87
@c('L06', 'the listed propositional schemas are tautologies (checker logic.py)')
def f():
    s = lambda F: F[1] if F[0] == 'A' else '~(%s)' % s(F[1]) if F[0] == 'not' else '(%s %s %s)' % (s(F[1]), {'imp': '->', 'and': '&', 'or': '|'}[F[0]], s(F[2]))
    return all(logic.taut(s(F)) for F in TAUT)
@c('L07', 'a=a and the equality axiom richtig for all a,b<6 and all predicates on 0..5 (as sets)')
def f():
    return all((x != y) or ((x not in S) or (y in S)) for n in range(7) for S in itertools.combinations(range(6), n) for x in range(6) for y in range(6))
@c('L08', "a' /= 0 for a = 0..50")
def f(): return all(true(sf(NZ, {'a': num(n)}, {})) for n in range(51))
@c('L09', "delta a' = a for a = 0..50")
def f(): return all(true(rf(sf(DEL, {'a': num(n)}, {}))) for n in range(51))
@c('L10', '0 /= 0 comes out falsch')
def f(): return not true(neg(eq(O, O)))
@c('L11', 'every numerical formula in a random sample gets exactly one value')
def f():
    return all(isinstance(true(rf(sf(F, {x: num(1) for x in fv(F)[0]}, {'F': nom(eq(N, O)), 'A': ((), REFL and NUMERICAL), 'B': ((), neg(NUMERICAL))}))), bool) for F in (rform(random.Random(i), 4) for i in range(500)))
@c('L12', '1500 random proofs: no numerical end formula falsch')
def f(): return all(true(rf(tree(p)[1])) for p in proofs(1500))
@c('L13', 'every node of 1500 trees has 0 (axiom), 1 or 2 predecessors; all threads end in axiom instances')
def f():
    return all(len(n[2:]) == {'leaf': 1, 'one': 1, 'two': 2}.get(n[0], -1) and (n[0] != 'leaf' or n[2] in AX) for p in proofs(1500) for n in nodes(tree(p)))
@c('L14', 'a proof with an unused formula and one without: both exist')
def f():
    def used(seq, i):                                    # seq: list of (formula, indices of premises)
        S = {i}; [S.update(seq[k][1]) for k in range(i, -1, -1) if k in S]; return S
    return used([('a=a', ()), ("a'/=0", ()), ('0=0', (0,))], 2) == {0, 2} and used([('a=a', ()), ('0=0', (0,))], 1) == {0, 1}
# ---------------- page 88
@c('L15', 'a formula used twice with a:=0 and a:=1: one closed instance cannot serve both, two threads can')
def f():
    p = ('ax', REFL); need = {sf(con(p), {'a': num(k)}, {}) for k in (0, 1)}
    S, R = eq(O, O), eq(num(1), num(1)); fm = {'A': ((), S), 'B': ((), R)}
    q = ('mp', ('sub', p, {'a': num(1)}, {}), ('mp', ('sub', p, {'a': O}, {}), ('sub', ('ax', TAUT[3]), {}, fm)))
    return len(need) == 2 and good(tree(q)) is None
@c('L16', 'case 1: after the step the upper formula is the lower one, all single threads of 1500 trees')
def f(): return all(n[0] != 'one' or n[2][1] == n[1] for p in proofs(1500) for n in nodes(tree(p)))
@c('L17', 'case 2: S, S->T / T is a rule: S, S->T entail T; every inference of 1500 trees still has this form')
def f():
    return logic.follows(['S', 'S -> T'], 'T') and logic.mp('S', 'S -> T', 'T') and all(n[0] != 'two' or n[3][1] == imp(n[2][1], n[1]) for p in proofs(1500) for n in nodes(tree(p)))
@c('L18', 'variables of T always occur in S->T (second premise); there is a case where they do not occur in S')
def f():
    free = False
    for p in proofs(800):
        for q in walk(p):
            if q[0] == 'mp':
                T, S = fv(con(q)), fv(con(q[1])); I = fv(con(q[2]))
                if not (T[0] <= I[0] and T[1] <= I[1]): return False
                free |= not (T[0] <= S[0])
    return free
def walk(p):
    yield p
    for q in p[1:]:
        if isinstance(q, tuple) and q and q[0] in ('ax', 'sub', 'mp', 'ind'): yield from walk(q)
def cutA():                                              # S contains the formula variable B, T = (0=0) does not
    S1 = imp(B0, B0); top = ('sub', ('ax', TAUT[0]), {}, {'A': ((), B0)}); z = ('sub', ('ax', REFL), {'a': O}, {})
    return ('mp', top, ('mp', z, ('sub', ('ax', TAUT[1]), {}, {'A': ((), NUMERICAL), 'B': ((), S1)})))
@c('L19', 'numbers only for the remaining variables: a proof of 0=0 with S = B->B keeps the formula variable B')
def f():
    try: return good(elim(cutA(), {}, {}, special=False)) is None
    except Left: return False
@c('L20', 'any special value (numeral, or numerical formula for a formula variable): no variable left, this proof and 1500')
def f(): return good(elim(cutA(), {}, {})) is None and all(good(tree(p)) != 'variable left' for p in proofs(1500))
@c('L21', 'after step 2 each start formula is a substitution instance of its axiom (matched)')
def f():
    return all(match(n[2], n[1], {}, {}) for p in proofs(1000) for n in nodes(tree(p)) if n[0] == 'leaf')
def mt(s, t, vm):
    if s[0] == 'v': return vm.setdefault(s[1], t) == t
    return s[0] == t[0] and (s == O or mt(s[1], t[1], vm))
def match(s, F, vm, fm):
    if s[0] == 'A' and not s[2]: return fm.setdefault(s[1], F) == F
    if s[0] == 'A': fm.setdefault(s[1], []).append((s[2][0], F)); return gen(fm[s[1]], vm)
    if s[0] != F[0]: return False
    if s[0] in LOG: return all(match(x, y, vm, fm) for x, y in zip(s[1:], F[1:]))
    return all(mt(x, y, vm) for x, y in zip(s[1:], F[1:]))
def gen(pairs, vm):
    """is there one formula G(_) with G(vm[x]) = F for the (at most two) pairs (x, F)?"""
    if len(pairs) < 2: return True
    (x, F), (y, G) = pairs; p, q = vm[x[1]], vm[y[1]]
    def go(u, w):
        if (u, w) == (p, q) or u == w and not isinstance(u, tuple): return True
        return isinstance(u, tuple) and isinstance(w, tuple) and len(u) == len(w) and all(go(i, j) for i, j in zip(u, w))
    return go(F, G)
@c('L22', 'innermost delta in all closed terms of depth <= 6 stands before a numeral')
def f():
    def inner(t):
        if t == O: return True
        if t[0] == 'd' and 'd' not in str(t[1]): return isnum(t[1])
        return inner(t[1])
    return all(inner(t) for t in closed(6))
@c('L23', "delta0:=0, delta k':=k brings every closed term of depth <= 6 to a numeral, value as in arithmetic")
def f():
    v = lambda t: 0 if t == O else v(t[1]) + 1 if t[0] == 's' else max(v(t[1]) - 1, 0)
    return all(isnum(red(t)) and val(red(t)) == v(t) for t in closed(6))
@c('L24', 'after step 3 all formulas of 1500 trees are numerical')
def f(): return all(numerical(rf(n[1])) for p in proofs(1500) for n in nodes(tree(p)))
def eqex():                                              # equality axiom, a:=1, b:=2, Aa := (delta a = 0)
    return rf(sf(EQ, {'a': num(1), 'b': num(2)}, {'F': nom(eq(('d', N), O))}))
def anyinst(F): return any(match(s, F, {}, {}) for s in AX)
@c('L25', 'ja nicht: after step 3 no start formula is an instance of an axiom')
def f(): return all(not anyinst(rf(n[1])) for p in proofs(300) for n in nodes(tree(p)) if n[0] == 'leaf')
@c('L26', 'eventuell nicht: some start formulas are no longer instances (1=2 -> (0=0 -> 1=0)), others still are')
def f():
    F = eqex(); lv = [anyinst(rf(n[1])) for p in proofs(300) for n in nodes(tree(p)) if n[0] == 'leaf']
    return F == imp(eq(num(1), num(2)), imp(eq(O, O), eq(num(1), O))) and not anyinst(F) and any(lv)
@c('L27', 'only the equality axiom is affected: leaves from all other axioms are still instances of axioms, 1000 trees')
def f(): return all(anyinst(rf(n[1])) for p in proofs(1000) for n in nodes(tree(p)) if n[0] == 'leaf' and n[2] != EQ)
@c('L28', 'every start formula richtig after step 3, 1500 trees and the example of L26')
def f(): return true(eqex()) and all(true(rf(n[1])) for p in proofs(1500) for n in nodes(tree(p)) if n[0] == 'leaf')
@c('L29', 'start formulas from axioms of the first kind richtig after step 3')
def f(): return all(true(rf(n[1])) for p in proofs(1500) for n in nodes(tree(p)) if n[0] == 'leaf' and n[2] in TAUT)
@c('L30', 'one stroke missing in the second rule (delta k := k): the delta axiom becomes falsch')
def f():                                                 # the reading with the stroke is needed
    bad = lambda t: t if t == O else (bad(t[1]) if t[0] == 'd' else ('s', bad(t[1])))
    return bad(('d', num(3))) != num(2) and red(('d', num(3))) == num(2)
@c('L31', 'delta 0 := 0 passes; delta 0 := 1 and := 2 would pass too (no axiom speaks of delta 0)')
def f():
    def r(t, k): return t if t == O else ('s', r(t[1], k)) if t[0] == 's' else (lambda u: num(k) if u == O else u[1])(r(t[1], k))
    g = lambda F, k: (F[0],) + tuple(g(G, k) for G in F[1:]) if F[0] in LOG else ('eq', r(F[1], k), r(F[2], k))
    return all(true(g(n[1], k)) for k in range(3) for p in proofs(300) for n in nodes(tree(p)))
# ---------------- page 89
@c('L32', 'with Z: rules of r04-r05 leave delta0 standing')
def f(): return red(('d', O), True) == ('d', O) and red(('d', num(3)), True) == num(2) and red(('d', ('d', num(3))), True) == num(1)
@c('L33', 'with Z: 1000 proofs, every formula richtig and every inference in order; some formulas not numerical')
def f():
    T = [tree(p) for p in proofs(1000, ax=AXZ)]
    stuck = lambda F: any(stuck(G) for G in F[1:]) if F[0] in LOG else not all(isnum(t) for t in F[1:])   # a functional that is no numeral
    return all(good(t, True) is None for t in T) and any(stuck(F) for t in T for n in nodes(t) for F in [rf(n[1], True)])
@c('L34', 'with Z: start formulas richtig for all closed a,b of depth <= 4')
def f():
    L = closed(4); fs = [eq(N, O), neg(eq(N, O)), ('Z', N), eq(('d', N), O), neg(eq(('d', N), N))]
    return all(true(rf(sf(X, {'a': s, 'b': t}, {'F': nom(G), 'A': ((), G2), 'B': ((), neg(G2)), 'C': ((), NUMERICAL)}), True)) for X in AXZ for s in L for t in L for G in fs for G2 in [eq(s, t)])
@c('L35', "1 = 0', 2 = 0''")
def f(): return num(1) == ('s', O) and num(2) == ('s', ('s', O)) and val(num(2)) == 2
# recursion: functions in order of introduction; f(0)=base, f(n')=step(f(n), n)
DEFS = {'f1': (num(1), ('s', ('s', V('p')))), 'f2': (('f', 'f1', (O,)), ('f', 'f1', (V('p'),))), 'f3': (O, ('f', 'f1', (('f', 'f1', (V('n'),)),)))}
ORD = ['f1', 'f2', 'f3']
def has(t, g): return t[0] == 'f' and (t[1] == g or has(t[2][0], g)) or t[0] in 'sd' and has(t[1], g)
def nest(t, g):
    if t[0] in '0v': return 0
    return nest(t[2][0], g) + (t[1] == g) if t[0] == 'f' else nest(t[1], g)
def ev(t, i, lim=None):
    """value of a closed term with functions ORD[:i], by the procedure of r14-r17"""
    while i and has(t, ORD[i - 1]): 
        g = ORD[i - 1]; k = nest(t, g); t = innermost(t, g, i); assert nest(t, g) == k - 1
    if i == 0: return red(t)
    return ev(t, i - 1)
def innermost(t, g, i):
    if t[0] in '0v': return t
    if t[0] == 'f' and t[1] == g and not has(t[2][0], g):
        z = ev(t[2][0], i - 1); assert isnum(z)
        w = ev(DEFS[g][0], i - 1)
        for n in range(val(z)): w = ev(st(DEFS[g][1], {'p': w, 'n': num(n)}), i - 1)
        return w
    return ('f', t[1], (innermost(t[2][0], g, i),)) if t[0] == 'f' else (t[0], innermost(t[1], g, i))
def rrec(r, d): return O if d == 0 else (lambda k: ('s', rrec(r, d - 1)) if k == 0 else ('d', rrec(r, d - 1)) if k == 1 else ('f', r.choice(ORD), (rrec(r, d - 1),)))(r.randrange(4))
def ar(t):
    if t == O: return 0
    x = ar(t[2][0] if t[0] == 'f' else t[1])
    return x + 1 if t[0] == 's' else max(x - 1, 0) if t[0] == 'd' else {'f1': 2 * x + 1, 'f2': 2 ** (x + 1) - 1, 'f3': 0 if x == 0 else 4 * (x - 1) + 3}[t[1]]
def sample():
    out = []; i = 0
    while len(out) < 150:
        t = rrec(random.Random(i), 5); i += 1
        try: ok = ar(t) < 200 and all(ar(u) < 60 for u in subs(t))
        except OverflowError: ok = False
        if ok: out.append(t)
    return out
def subs(t):
    yield t
    if t != O: yield from subs(t[2][0] if t[0] == 'f' else t[1])
@c('L36', 'recursion: 150 random closed terms in three stacked functions go to the right numeral')
def f(): return all(isnum(ev(t, 3)) and val(ev(t, 3)) == ar(t) for t in sample())
@c('L37', 'arguments of the innermost psi are numerals and one pass lowers the greatest nesting by exactly 1 (asserted in every pass)')
def f():
    try: [ev(t, 3) for t in sample()]; return True
    except AssertionError: return False
@c('L38', 'order needed: removing one function altogether first, in order or in reverse, can meet an argument that is no numeral')
def f():
    t1 = ('f', 'f1', (('f', 'f2', (O,)),)); t2 = ('f', 'f2', (('f', 'f1', (O,)),))
    return not isnum(red(t1[2][0])) and not isnum(red(t2[2][0])) and isnum(ev(t1, 3)) and isnum(ev(t2, 3))
def two_ind():                                           # an induction (conclusion with variable c) above another one
    p0 = ('sub', ('ax', DEL), {}, {})
    def ind(p, t):
        F = con(p); s1 = ('sub', p, {'a': ('s', a)}, {})
        return ('ind', ('sub', p, {'a': O}, {}), ('mp', s1, ('sub', ('ax', TAUT[1]), {}, {'A': ((), con(s1)), 'B': ((), F)})), 'a', F, t)
    up = ind(p0, V('a')); return up, ind(up, num(3))
@c('L39', 'erste schema inference in the order of the proof (topmost): is its number term a numeral?')
def f(): up, low = two_ind(); return isnum(red(up[5]))
@c('L40', 'letzte schema inference in the proof (lowest, first met backwards): number term a numeral, here and in 500 random proofs')
def f():
    up, low = two_ind(); T = [tree(p) for p in proofs(500, 8, ind=True)]
    return isnum(red(low[5])) and all(isnum(red(st(n[2][5], dict({x: O for x in tv(n[2][5])}, **n[3])))) for t in T for n in opens(t)) and any(opens(t) for t in T)
@c('L41', 'induction schema K0, Ka->Ka\' / Kz holds in 0..7 for every predicate')
def f():
    return all(not (S & 1 and all(not S >> i & 1 or S >> (i + 1) & 1 for i in range(z))) or S >> z & 1 for S in range(256) for z in range(8))
def chain(z, l=lambda i: 'K%d' % i): return [(l(i), '%s -> %s' % (l(i), l(i + 1)), l(i + 1)) for i in range(z)]
@c('L42', 'the chain: z detachments, each conclusion is the next first premise, last conclusion Kz; z = 1..12')
def f():
    return all(len(chain(z)) == z and all(logic.mp(*m) for m in chain(z)) and chain(z)[0][0] == 'K0' and chain(z)[-1][2] == 'K%d' % z and all(x[2] == y[0] for x, y in zip(chain(z), chain(z)[1:])) for z in range(1, 13))
@c('L43', "first link: K0' and K1 are the same formula because 1 = 0'")
def f(): return sf(K(('s', a)), {'a': O}, {}) == sf(K(a), {'a': num(1)}, {})
@c('L44', "last link: a := z-1 in Ka->Ka' gives K(z-1)->Kz, z = 1..12")
def f(): return all(sf(imp(K(a), K(('s', a))), {'a': num(z - 1)}, {}) == imp(K(num(z - 1)), K(num(z))) for z in range(1, 13))
@c('L45', 'letter A on page 89 with letter K on page 90: are the proved formulas the premises of the chain?')
def f():
    A89 = [m[1] for m in chain(3, lambda i: 'A%d' % i)]; K90 = ['K%d -> K%d' % (i, i + 1) for i in range(3)]
    return A89 == K90
@c('L46', 'letter K on both pages: the proved formulas are the premises of the chain')
def f(): return [m[1] for m in chain(3)] == ['K%d -> K%d' % (i, i + 1) for i in range(3)]
# ---------------- page 90
@c('L47', "a := 0, 1, ... z-1 in the proof of Ka->Ka': correct proofs of all z premises (500 random proofs, 161 with induction, all rounds)")
def f():
    for p in proofs(500, 8, ind=True):
        t = tree(p)
        while opens(t): t = replace_open(t)
        if good(t): return False
    return True
@c('L48', 'number of values 0..z-1 is z, as many as links in the chain')
def f(): return all(len(range(z)) == len(chain(z)) for z in range(1, 13))
def flat(z): up, low = two_ind(); return up[:5] + (num(z),)
@c('L49', 'more formulas: grows for z = 2..6 (z = 0 fewer, z = 1 not more: the first formalisation, all z, fails)')
def f():
    cnt = lambda p: 1 + sum(cnt(q) for q in p[1:] if isinstance(q, tuple) and q and q[0] in ('ax', 'sub', 'mp', 'ind'))
    g = [len([n for n in nodes(expand(('open', con(flat(z)), flat(z), {}, {}))[0])]) - 1 - cnt(flat(z)) for z in range(7)]
    return g[0] < 0 and g[1] <= 0 and all(x > 0 for x in g[2:])
@c('L50', 'greatest unreduced thread length falls in every round when all lowest inductions are replaced, 500 proofs')
def f():
    for p in proofs(500, 8, ind=True):
        t = tree(p)
        while opens(t):
            m = measure(t); t = replace_open(t)
            if measure(t) >= m: return False
    return True
@c('L51', 'two inductions of equal length side by side, only one replaced: does the greatest length fall?')
def f():
    q = two_ind()[1]; F = con(q); fm = {'A': ((), F), 'B': ((), F)}
    t = tree(('mp', q, ('mp', q, ('sub', ('ax', TAUT[3]), {}, fm)))); m = measure(t); return measure(replace_open(t, only_first=True)) < m
@c('L52', '(a)Aa -> Ab: no countermodel up to 4 elements')
def f(): return logic.valid_upto('(all x. A(x)) -> A(b)', 4) is None
@c('L53', 'Ab -> (Ea)Aa: no countermodel up to 4 elements')
def f(): return logic.valid_upto('A(b) -> (ex x. A(x))', 4) is None
J = lambda op, n, l='A': '(' + (' %s ' % op).join('%s%d' % (l, i) for i in range(1, n + 1)) + ')'
@c('L54', '& over b1..bn -> A bj and A bj -> v over b1..bn are tautologies, n = 1..5, all j')
def f(): return all(logic.taut('%s -> A%d' % (J('&', n), j)) and logic.taut('A%d -> %s' % (j, J('|', n))) for n in range(1, 6) for j in range(1, n + 1))
@c('L55', 'they are instances of tautologies A&B->A, A&B->B, chained (n = 2 matched, detachment steps for n = 3)')
def f(): return all(logic.instance_of(*x) for x in [('A1 & A2 -> A1', 'A & B -> A'), ('A1 & A2 -> A2', 'A & B -> B'), ('A1 -> A1 | A2', 'A -> A | B'), ('A2 -> A1 | A2', 'B -> A | B'), ('(A1 & A2) & A3 -> A1 & A2', 'A & B -> A')])
@c('L56', 'rule A->Ba / A->(a)Ba: no countermodel up to 4 elements')
def f(): return logic.valid_upto('(all x. (P -> B(x))) -> (P -> (all x. B(x)))', 4) is None
@c('L57', 'A->Bb1, ..., A->Bbn entail A -> Bb1&...&Bbn, n = 1..6')
def f(): return all(logic.follows(['A -> B%d' % i for i in range(1, n + 1)], 'A -> ' + J('&', n, 'B')) for n in range(1, 7))
# replacing quantifiers over given terms bs: ('all',x,F), ('ex',x,F)
def tr(F, bs):
    if F[0] in ('all', 'ex'):
        G = [sq(tr(F[2], bs), F[1], u) for u in bs]; r = G[0]
        for g in G[1:]: r = ('and' if F[0] == 'all' else 'or', r, g)
        return r
    return (F[0],) + tuple(tr(G, bs) for G in F[1:]) if F[0] in LOG else F
def sq(F, x, t): return sf(F, {x: t}, {})
R = lambda s, t: P('R', s, t)
def rule_ok(bs):
    """the premise A->Ba translated, then a := b1 (proof copied): is it A~ -> B~b1 for Ba = (x)R(a,x)?"""
    prem = tr(('all', 'x', R(a, V('x'))), bs); want = sq(tr(('all', 'x', R(V('y'), V('x'))), bs), 'y', bs[0])
    return sq(prem, 'a', bs[0]) == want
@c('L58', 'struck draft, r11-r12: with b1 = a\' (a variable in b) the copied premise is still A~ -> B~b1?')
def f(): return rule_ok([('s', a), O])
@c('L59', 'struck draft with b1, b2 free of variables: the copied premise is A~ -> B~b1')
def f(): return rule_ok([num(1), O]) and rule_ok([num(2), num(5)])

# ---------------- formula decisions of the first reader (both readings computed)
def mixed(k):
    """links of the chain (z = 4) whose premise, first premise or conclusion does not fit when the item k alone is read A"""
    let = lambda j: (lambda i: ('A%d' if j == k else 'K%d') % i)
    # items: 0 = r22.1 (K0), 1 = r24.10, 2 = r23.1, 3 = r24.12, 4 = r24.5 (the schema whose conclusion is replaced)
    l1 = (let(0)(0), '%s -> %s' % (let(1)(0), let(1)(1)), let(1)(1)); l4 = (let(2)(3), '%s -> %s' % (let(3)(3), let(3)(4)), let(3)(4))
    mid = [('K%d' % i, 'K%d -> K%d' % (i, i + 1), 'K%d' % (i + 1)) for i in (1, 2)]
    ch = [l1] + mid + [l4]; schema = (let(4)(0), '%s -> %s' % (let(4)(0), let(4)(1)), let(4)(4))
    return all(logic.mp(*m) for m in ch) and all(x[2] == y[0] for x, y in zip(ch, ch[1:])) and schema[0] == ch[0][0] and schema[2] == ch[-1][2]
fn = {l: f for l, f, t in C}
def reading(l, k, what):
    c(l, 'proposal K at %s: chain fits; with A there alone it does not' % what)(lambda: mixed(None) and not mixed(k))
c('L60', 'proposal delta0 := 0: all start formulas richtig (as would be any other value)')(fn['L31'])
reading('L61', 0, 'r22.1'); reading('L62', 2, 'r23.1'); reading('L63', 4, 'r24.5'); reading('L64', 1, 'r24.10'); reading('L65', 3, 'r24.12')

if __name__ == '__main__':
    for l, fn, txt in C:
        random.seed(1)
        print(l, 'PASS' if fn() else 'FAIL', txt, sep='\t')
