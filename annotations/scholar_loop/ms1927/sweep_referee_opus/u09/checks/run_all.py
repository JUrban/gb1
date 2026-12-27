"""The referee's own checks; nothing is imported from the first reader's programs.

R084: every membership relation on 1..4 things (a set is the bit mask of its members); "every non-empty
subset" is taken over all subsets of the domain.  L3, L4 and the theorem need extensionality, so there only
relations with pairwise different masks count.
R088: formulas are nested tuples, substitution is syntactic, evaluation by brute force.
"""
import itertools

num = [0]
def check(name, fn):
    num[0] += 1
    ok, note = fn()
    print('J%02d %s %s (%s)' % (num[0], 'PASS' if ok else 'FAIL', name, note))

# ---------------------------------------------------------------- R084
def bits(m): return [i for i in range(4) if m >> i & 1]
BITS = [bits(m) for m in range(16)]
SUBS = [[s for s in range(1, 16) if s & ~m == 0] for m in range(16)]

def tr(ext, a): return all(ext[y] & ~a == 0 for y in BITS[a])
def tri(ext, a): return all(y == z or ext[z] >> y & 1 or ext[y] >> z & 1 for y in BITS[a] for z in BITS[a])
def wf(ext, a): return all(any(ext[m] & s == 0 for m in BITS[s]) for s in SUBS[a])
def is_ord(ext, a): return tr(ext, a) and tri(ext, a) and wf(ext, a)   # a is a mask

bad = dict.fromkeys(['L1', 'L2', 'L3', 'L4', 'cap', 'Oord', 'T'], 0)
hit = dict.fromkeys(bad, 0)
for n in range(1, 5):
    for ext in itertools.product(range(1 << n), repeat=n):
        O = [i for i in range(n) if is_ord(ext, ext[i])]
        for a in O:
            for x in BITS[ext[a]]:
                hit['L1'] += 1; bad['L1'] += ext[x] >> x & 1
                hit['L2'] += 1; bad['L2'] += x not in O
        if len(set(ext)) < n: continue
        for a in O:
            for b in O:
                A, B = ext[a], ext[b]
                hit['cap'] += 1; bad['cap'] += not is_ord(ext, A & B)
                hit['L4'] += 1; bad['L4'] += not (a == b or B >> a & 1 or A >> b & 1)
                if a != b and A & ~B == 0:
                    hit['L3'] += 1; bad['L3'] += not B >> a & 1
        o = sum(1 << i for i in O)
        hit['Oord'] += 1; bad['Oord'] += not is_ord(ext, o)
        hit['T'] += 1; bad['T'] += o in ext

def r(k): return lambda: (bad[k] == 0 and hit[k] > 0, '%d cases' % hit[k])
check('L1, all relations on up to 4 things', r('L1'))
check('L2, all relations on up to 4 things', r('L2'))
check('L3, all extensional relations on up to 4 things', r('L3'))
check('L4, the unargued step: the intersection of two ordinals is an ordinal', r('cap'))
check('L4, all extensional relations on up to 4 things', r('L4'))
check('Theorem, middle part: the totality of ordinals is itself an ordinal', r('Oord'))
check('Theorem: no thing has exactly the ordinals as members', r('T'))
def without_first():
    alone = (1,)
    return (tr(alone, 1) and tri(alone, 1) and not wf(alone, 1), 'x = {x}: transitive, comparable, own member')
check('L1 fails without the first-element clause (a real model)', without_first)

# ---------------------------------------------------------------- R088
# ('M',v) ('R',u,v) ('G',v) ('=',u,v) ('n',f) ('&',f,g) ('v',f,g) ('>',f,g) ('A',v,f) ('X',v,f)
def ev(f, D, env, R, G, M):
    k = f[0]
    if k == 'M': return env[f[1]] in M
    if k == 'R': return (env[f[1]], env[f[2]]) in R
    if k == 'G': return env[f[1]] in G
    if k == '=': return env[f[1]] == env[f[2]]
    if k == 'n': return not ev(f[1], D, env, R, G, M)
    if k == '&': return ev(f[1], D, env, R, G, M) and ev(f[2], D, env, R, G, M)
    if k == 'v': return ev(f[1], D, env, R, G, M) or ev(f[2], D, env, R, G, M)
    if k == '>': return not ev(f[1], D, env, R, G, M) or ev(f[2], D, env, R, G, M)
    q = all if k == 'A' else any
    return q(ev(f[2], D, {**env, f[1]: d}, R, G, M) for d in D)

def star(f, E):
    if f[0] == 'M': return E(f[1])
    return (f[0],) + tuple(star(g, E) if isinstance(g, tuple) else g for g in f[1:])

def examples():
    c = 0
    for n in range(1, 5):
        S = range(1 << n)
        for E in S:
            for E1 in S:
                M = sum(1 << x for x in range(n) if E >> x & 1)
                left = all(E1 >> x & 1 for x in range(n) if M >> x & 1)
                right = all(E1 >> x & 1 for x in range(n) if E >> x & 1)
                c += 1
                if left != right or any((M >> a & 1) != (E >> a & 1) for a in range(n)): return False, 'fails'
    return True, '%d models' % c
check('the two examples, all E and E1 on up to 4 things', examples)

AT = [('M', 'x'), ('M', 'y'), ('G', 'x'), ('=', 'x', 'y')]
def grow(F):
    return ([('n', f) for f in F] + [(o, f, g) for o in '&v>' for f in F for g in F]
            + [(q, v, f) for q in 'AX' for v in 'xy' for f in F])
L1F = AT + grow(AT)
E_R = lambda t: ('X', 'u', ('R', t, 'u'))         # t has something it stands in R to
def rels(n):
    cells = list(itertools.product(range(n), repeat=2))
    return [{c for k, c in enumerate(cells) if b >> k & 1} for b in range(1 << len(cells))]

def general():
    """one level: domains up to 3; two levels, both parts of a connective of level one: domains up to 2"""
    c = mixed = 0
    forms2 = [f for f in grow(L1F)]
    for n, F in ((1, L1F), (2, L1F), (3, L1F), (1, forms2), (2, forms2)):
        D = range(n)
        for R in rels(n):
            M = {a for a in D if any((a, b) in R for b in D)}
            if F is forms2 and n == 2 and len(M) != 1: continue     # keep the models where M is a proper part
            mixed += 0 < len(M) < n
            G = {0}
            for f in F:
                g = star(f, E_R)
                for x, y in itertools.product(D, repeat=2):
                    c += 1
                    env = {'x': x, 'y': y}
                    if ev(f, D, env, R, G, M) != ev(g, D, env, R, G, M): return False, repr(f)
    return mixed > 0, '%d formulas of level two, %d comparisons' % (len(forms2), c)
check('general sentence, E closed but for its argument, M a proper part included', general)

def parameter():
    """E(t) is t = p, p a parameter; formula: for all p, p in M.  No variable of t is captured."""
    D, p = range(2), 0
    M = {d for d in D if d == p}
    f = ('A', 'p', ('M', 'p'))
    E = lambda t: ('=', t, 'p')
    H = all((d in M) == ev(E('d'), D, {'d': d, 'p': p}, set(), set(), M) for d in D)
    a = ev(f, D, {'p': p}, set(), set(), M); b = ev(star(f, E), D, {'p': p}, set(), set(), M)
    return H and not a and b, 'H true, formula false, its transform true'
check('the claim as worded FAILS if E has a parameter that the formula binds', parameter)

def mended():
    """same E; the formulas' own bound variables are kept different from p"""
    c = 0
    E = lambda t: ('=', t, 'p')
    for n in (1, 2, 3):
        D = range(n)
        for p, x, y in itertools.product(D, repeat=3):
            for f in L1F:
                env = {'p': p, 'x': x, 'y': y}
                c += 1
                if ev(f, D, env, set(), {0}, {p}) != ev(star(f, E), D, env, set(), {0}, {p}): return False, repr(f)
    return True, '%d comparisons' % c
check('mended claim: parameters of E not bound in the formula', mended)

def second_order():
    """formula: for every predicate E, a in M; M is given by the predicate E"""
    D = range(2); preds = [set(s) for k in range(3) for s in itertools.combinations(D, k)]
    E = {0}; M = set(E); a = 0
    left = all(a in M for _ in preds)
    right = all(a in P for P in preds)
    return left and not right, 'formula true, its transform false'
check('same failure when a predicate quantifier binds the letter E', second_order)

def constant_property():
    for n in (1, 2, 3):
        M = {t for t in range(n) if any(t != u for u in range(n))}
        if 0 < len(M) < n: return False, 'proper part'
    return True, 'domains 1 to 3'
check("the property used in the first reader's K15 makes M empty or everything, never a proper part", constant_property)

def equality():
    """M = N, with extensionality, is: for all x, E(x) iff x in N"""
    c = 0
    for n in (1, 2, 3):
        for ext in itertools.product(range(1 << n), repeat=n):
            if len(set(ext)) < n: continue
            for m, k in itertools.product(range(n), repeat=2):
                E = ext[m]; c += 1
                if (m == k) != all((E >> x & 1) == (ext[k] >> x & 1) for x in range(n)): return False, 'fails'
    return True, '%d cases' % c
check('beyond membership: an equation M = N is transformed by extensionality', equality)
