"""Referee's own checks; no code of the first reader is used."""
import itertools, random

def subsets(n, lo=1):
    return [set(c) for r in range(lo, n + 1) for c in itertools.combinations(range(n), r)]
def I(p, q): return (not p) or q
def identity(f, k):
    return all(f(*v) for v in itertools.product((False, True), repeat=k))

# J01  E2, one list per quantifier: X for (x), Y for (Ew), chosen independently
def j01():
    S = subsets(8)
    def ok(X, Y):
        first = all(x + 1 in Y for x in X)
        A = all(any(w == x + 1 for w in Y) for x in X)
        third = all(I(A, any(w == y + 1 for w in Y)) for y in Y)
        second = I(A, 1 in Y)
        return first and second and third
    return not any(ok(X, Y) for X in S for Y in S)

# E6: identities (3) and (7); A1 in (1), A2,A3 in G, A4 the rule's, A5 in A->N
def G(a2, a3, F, E): return I(F, a2) and ((F and E) or not a3)
def id3(a1, a2, a3, F, E, P, Q):          # P = Ba', Q = Ba
    return I(I(a1, P), I(I(E, I(P, Q)), I(I(not F, Q), I(G(a2, a3, F, E), Q))))
def id7(b2, b3, a4, a5, F, E, N):
    return I(I(G(b2, b3, F, E), a4), I(I(F, N), I(I(a5, N), N)))

def good(q):          # q: class of A1,A2,A3,A4,A5,A2in7,A3in7
    k = max(q) + 1
    o3 = identity(lambda *v: id3(v[q[0]], v[q[1]], v[q[2]], *v[k:]), k + 4)
    o7 = identity(lambda *v: id7(v[q[5]], v[q[6]], v[q[3]], v[q[4]], *v[k:]), k + 3)
    return o3 and o7

def parts(n):
    if n == 0:
        yield (); return
    for p in parts(n - 1):
        for c in range(max(p, default=-1) + 2):
            yield p + (c,)

# J02  with G carried unchanged through the rule, A1..A4 are forced to be one
def j02():
    g = [p for p in parts(5) if good(p + (p[1], p[2]))]
    return bool(g) and all(p[0] == p[1] == p[2] == p[3] for p in g)
# J03  without the rule clause (G of (3) and of (7) free) A1 and A4 can be told apart
def j03():
    return good((0, 0, 0, 1, 1, 1, 1))
# J04  E6, one list X for A: every starting formula right for every X in {0..7}
def j04():
    B = lambda t: t + 1 != 0
    for X in subsets(8):
        A = all(B(a) for a in X)
        for a in X:
            if not I(A, B(a + 1)) and a + 1 in X: return False
            if not (I(True, I(B(a + 1), B(a))) and I(False, B(a)) and id3(A, A, A, True, True, B(a + 1), B(a))): return False
        if not (id7(A, A, A, A, True, True, True) and I(True, True) and I(A, True)): return False
    return True
# J05  E6: the needed value a+1 is never inside a finite non-empty X
def j05():
    return all(any(a + 1 not in X for a in X) for X in subsets(10))

# J06  Lemma 2 (elimination of constants), own implementation on random sets
Z = ('0',)
def c(B): return ('c', B)                       # constant named by (Ex)B; B uses ('v',k), k = depth
def sub(F, a, b):                               # replace every a by b, names included
    if F == a: return b
    if isinstance(F, tuple): return tuple(sub(x, a, b) for x in F)
    return F
def outer(F, a, b):                             # replace formula a by b, names not entered
    if F == a: return b
    if F[0] in ('not', 'imp'): return (F[0],) + tuple(outer(x, a, b) for x in F[1:])
    return F
def rank(F):
    if F[0] == 'E': return 1 + rank(F[1])
    if F[0] in ('not', 'imp'): return max(rank(x) for x in F[1:])
    return 0
def V(k): return ('v', k)
def isub(F, a, b):                              # instantiation: names of constants are not entered
    if F == a: return b
    if isinstance(F, tuple) and F[0] != 'c': return tuple(isub(x, a, b) for x in F)
    return F
def inst(B, t):                                 # B(t): the variable of the outermost quantifier of B
    return isub(B, V(rank(B)), t)
def form(l):
    if l[0] == 'S': return ('imp', ('E', l[1]), inst(l[1], c(l[1])))
    if l[0] == 'K': return ('imp', inst(l[1], l[2]), ('E', l[1]))
    return l[1]
def atoms(F, out):
    if F[0] in ('not', 'imp'):
        for x in F[1:]: atoms(x, out)
    else: out.add(F)
def ev(F, v):
    if F[0] == 'not':
        x = ev(F[1], v); return None if x is None else not x
    if F[0] == 'imp':
        p, q = ev(F[1], v), ev(F[2], v)
        if p is False or q is True: return True
        if p is True and q is False: return False
        return None
    return v.get(F)
class Budget(Exception): pass
def sat(fs, v, n):
    n[0] += 1
    if n[0] > 4000: raise Budget
    open_ = None
    for f in fs:
        r = ev(f, v)
        if r is False: return False
        if r is None and open_ is None: open_ = f
    if open_ is None: return True
    s = set(); atoms(open_, s)
    a = sorted((x for x in s if x not in v), key=repr)[0]
    return any(sat(fs, {**v, a: b}, n) for b in (True, False))
def unsat(D): return not sat([form(l) for l in D], {}, [0])

def inside(a, F):
    return F == a or (isinstance(F, tuple) and any(inside(a, x) for x in F))
def step(D):
    have = {l[1] for l in D if l[0] != 'N'}
    n = max(rank(B) for B in have)
    T = [B for B in have if rank(B) == n]
    B = sorted((B for B in T if not any(o != B and inside(c(B), o) for o in T)), key=repr)[0]
    D0 = {l for l in D if l[0] == 'N' or l[1] != B}
    ts = {l[2] for l in D if l[0] == 'K' and l[1] == B}
    new = set(D0).union(*[{sub(l, c(B), t) for l in D0} for t in ts])
    left = {l[1] for l in new if l[0] != 'N' and rank(l[1]) >= n}
    assert left == set(T) - {B}
    return new

def rand_D(r):
    D, qf = set(), []
    def lit(t):
        a = ('eq', t, r.choice([Z, ('s', Z)]))
        return a if r.random() < .5 else ('not', a)
    def leaf(k): return lit(V(k))
    deep = r.random() < .5
    for _ in range(1 if deep else r.randint(1, 3)):
        if not deep:
            B = leaf(0)
        else:                                   # nested: (Ex2)(Ex1 body mentioning x2)
            body = ('imp', leaf(0), ('eq', V(0), V(1)))
            B = ('E', body) if r.random() < .5 else ('not', ('E', body))
        ts = [r.choice([Z, ('s', Z), c(B), ('s', c(B))]) for _ in range(r.randint(0, 2))]
        if r.random() < .85: D.add(('S', B))
        for t in ts: D.add(('K', B, t))
        for t in ts + [c(B)]:
            F = inst(B, t)
            G_ = F[1] if F[0] == 'not' else F
            if G_[0] == 'E':
                C = G_[1]; u = r.choice([Z, c(C), t])
                D.add(('S', C)) if r.random() < .5 else D.add(('K', C, u))
                qf.append(inst(C, u)); qf.append(inst(C, c(C)))
            else: atoms(F, s := set()); qf.extend(sorted(s, key=repr))
    lit_ = lambda: (lambda a: a if r.random() < .5 else ('not', a))(r.choice(qf))
    for _ in range(14 if deep else 9): D.add(('N', lit_() if r.random() < .5 else ('imp', lit_(), lit_())))
    return D

COUNT = [0, 0, 0]
def j06():
    r = random.Random(7)
    import time
    t0 = time.time()
    while time.time() - t0 < 20 and COUNT[0] < 300:
        D = rand_D(r)
        try:
            if not unsat(D): continue
            for l in sorted(D, key=repr):
                if unsat(D - {l}): D = D - {l}
            if all(l[0] == 'N' for l in D): continue
            nested = any(rank(l[1]) == 1 for l in D if l[0] != 'N')
            k = 0
            while any(l[0] != 'N' for l in D):
                D = step(D); k += 1
                assert k < 200
                if len(D) > 150: raise Budget
                if not unsat(D): return False
        except Budget:
            continue
        COUNT[0] += 1; COUNT[1] += nested; COUNT[2] += k
    return COUNT[0] >= 50 and COUNT[1] > 0

for name, what, f in [
    ("J01", "E2: no independent X, Y inside {0..7} make all starting formulas right", j01),
    ("J02", "E6: of 52 splittings, those keeping (3),(7) have A1..A4 one, G carried through the rule", j02),
    ("J03", "E6: if the rule is NOT counted as identifying G, A1 and A4 can be told apart (definition needs that clause)", j03),
    ("J04", "E6: starting formulas right for every non-empty X inside {0..7}", j04),
    ("J05", "E6: every non-empty X inside {0..9} lacks some a+1: lists cannot close", j05),
    ("J06", "Lemma 2 on random contradictory sets: stays contradictory each round, count drops by 1, ends", j06)]:
    try: ok = f()
    except Exception as e: ok = False; what += " " + repr(e)[:100]
    extra = " (sets %d, nested %d, rounds %d)" % tuple(COUNT) if name == "J06" else ""
    print(name, "PASS" if ok else "FAIL", what + extra)
