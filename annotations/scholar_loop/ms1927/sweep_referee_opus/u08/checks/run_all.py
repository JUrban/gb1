"""Referee's own checks; none of the first reader's code is used."""
from itertools import product, combinations, permutations

N = 0


def J(text, fn):
    global N
    N += 1
    try:
        ok = bool(fn())
    except Exception as e:
        ok, text = False, text + ' [%r]' % (e,)
    print('J%02d %s %s' % (N, 'PASS' if ok else 'FAIL', text))


def subs(s):
    s = list(s)
    return [frozenset(c) for r in range(len(s) + 1) for c in combinations(s, r)]


# ---------- R073 ----------
def systems(d):
    D = range(d)
    for O in subs(D):
        for T in subs(D):
            for f in product(D, repeat=d):
                yield O, T, f


def clauses():
    n = m = 0
    for d in (1, 2, 3, 4):
        for O, T, f in systems(d):
            if not all(f[x] in T for x in O):       # premise 1
                continue
            if T <= O:                              # premise 2: phi maps O into O
                n += 1
                if not all(f[x] in O for x in O):
                    return False
            for c in O - T:                         # premise 4: c is no value on O
                m += 1
                if any(f[v] == c for v in O):
                    return False
    return n > 100 and m > 100


J('R073: each clause of the conclusion from the premises it cites alone, all systems of 1-4 things', clauses)


def orbit(f, a, k):
    out = [a]
    while len(out) < k and f[out[-1]] is not None:
        out.append(f[out[-1]])
    return out


def p38():
    """partial one-one f on 1..5 things (defined where the thought is still in the finite system)"""
    n = 0
    for d in range(1, 6):
        for f in product([None] + list(range(d)), repeat=d):
            v = [x for x in f if x is not None]
            if len(set(v)) != len(v):
                continue
            for a in set(range(d)) - set(v):
                n += 1
                o = orbit(f, a, d + 2)
                if len(set(o)) != len(o):
                    return False
    return n > 100


J('R073, page 38: if f is one-one and a no value, a, fa, ffa, ... are different (partial maps, 1-5 things)', p38)


def without2():
    """premises 1, 3, 4 and the formulas of K04, K05 hold; premise 2 fails; the series returns"""
    for d in (2, 3):
        for O, T, f in systems(d):
            p1 = all(f[x] in T for x in O)
            p3 = all(x == y for x in O for y in O if f[x] == f[y])
            k4 = all(a != f[y] for a in O - T for y in O)
            k5 = all(f[x] != f[y] for x in O for y in O if x != y)
            if p1 and p3 and k4 and k5 and any(len(set(orbit(f, a, 3))) < 3 for a in O - T):
                return True
    return False


J('R073, page 38: with K04 and K05 but without premise 2 the series can return (so premise 2 is used there)', without2)


# ---------- R077 ----------
def formula(p, q):
    D = range(p + q)
    P = lambda x: x < p
    left = any(all(P(y) == (y == x) for y in D) for x in D)
    right = any(P(x) for x in D) and all(x == y for x in D for y in D if P(x) and P(y))
    return left == right


J('R077: the formula for p things under P and q not, p, q <= 5; quantifier rank 2, so p, q <= 2 already decide it',
  lambda: all(formula(p, q) for p in range(6) for q in range(6)))


def equi(a, b):
    a, b = sorted(a), sorted(b)
    return any(True for im in permutations(b, len(a)) if set(im) == set(b))


def recursion():
    S = subs(range(5))
    eq = {(a, b): equi(a, b) for a in S for b in S}
    cl = {frozenset()}
    for k in range(6):
        if cl != {s for s in S if len(s) == k}:
            return False
        near = {p for p in S if any(eq[p, c] for c in cl)}
        cl = {q for q in S if any(q - {x} in near for x in q)}
    return not cl


J('R077: 0, next, next, ... are the concepts of 0, 1, ..., 5 things; equinumerosity by search for a map', recursion)


# ---------- R081 ----------
def l1():
    """from every bijection g: Q -> R build the maps the lemma needs, and check them"""
    n = 0
    S = subs(range(5))
    for Q in S:
        for R in S:
            q = sorted(Q)
            if len(q) > 4:
                continue
            for im in permutations(sorted(R), len(q)):
                if set(im) != set(R):
                    continue
                g = dict(zip(q, im))
                for x in Q:                      # remove x and y: swap
                    for y in R:
                        h = {z: (g[x] if g[z] == y else g[z]) for z in Q if z != x}
                        n += 1
                        if set(h.values()) != R - {y} or len(set(h.values())) != len(h):
                            return False
                for x in set(range(5)) - Q:      # add x and y
                    for y in set(range(5)) - R:
                        h = dict(g)
                        h[x] = y
                        n += 1
                        if set(h.values()) != R | {y} or len(set(h.values())) != len(h):
                            return False
    return n > 1000


J('R081 L1: removing or adding one thing, the maps built and checked for every one-one map (5 things)', l1)


def series(d, oneone=True):
    for f in product([None] + list(range(1, d)), repeat=d):
        v = [x for x in f if x is not None]
        if not oneone or len(set(v)) == len(v):
            yield f


def phi_rel(d, f):
    closed = [S for S in subs(range(d)) if all(f[a] is None or f[a] in S for a in S)]
    return {(m, n) for m in range(d) for n in range(d) if all(n in S for S in closed if m in S)}


def l2(oneone):
    for d in range(1, 6):
        for f in series(d, oneone):
            R = phi_rel(d, f)
            for a in range(d):
                b = f[a]
                if b is not None and {m for m in range(d) if (m, b) in R} != \
                        {m for m in range(d) if (m, a) in R} | {b}:
                    return False
    return True


J('R081 L2 in all one-one series on 1-5 things; without one-one it fails', lambda: l2(True) and not l2(False))


def l3(finite):
    for d in range(1, 6):
        for f in series(d):
            R = phi_rel(d, f)
            for a in range(d):
                if f[a] is not None and (not finite or (0, a) in R) and (f[a], a) in R:
                    return False
    return True


J('R081 L3 in the same series; without "a is finite" it fails', lambda: l3(True) and not l3(False))


def l3step():
    """the two cases of the induction step, for every a with a predecessor c, finite or not"""
    n = 0
    for d in range(1, 6):
        for f in series(d):
            R = phi_rel(d, f)
            for c in range(d):
                a = f[c]
                if a is None or f[a] is None or (f[a], a) not in R:
                    continue
                n += 1
                if (a, c) not in R:             # claim for c must fail
                    return False
    return n > 10


J('R081 L3 step: if the claim fails for a it fails for the c before a (non-empty: loops occur)', l3step)


def l4():
    for d in range(2, 7):
        S = subs(range(d))
        F = {(len(Q) - 1, len(Q)) for Q in S for x in Q if len(Q) < d}  # numbers that are things
        f = [None] * d
        for a, b in F:
            f[a] = b
        R = phi_rel(d, f)
        for n in range(d - 1):
            Nn = frozenset(m for m in range(d) if (m, n) in R)
            if not any(len(Q) == len(Nn) and len(Q - {x}) == n for Q in S for x in Q):
                return False
    return True


J('R081 L4: F and Phi computed from the concepts of 2-6 things; F(n, number of N(n)) from the definition of F', l4)

# a symbolic infinite domain: things 0, 1, 2, ... and 'w'; concepts: finite or cofinite sets
W = 'w'


def inn(c, x):
    return (x in c[1]) != c[0]


def num(c):
    return W if c[0] else len(c[1])


def minus(c, x):
    return (c[0], c[1] | {x}) if c[0] else (c[0], c[1] - {x})


def infinite():
    things = list(range(6)) + [W]
    conc = [(k, s) for k in (False, True) for s in subs(things)]
    F = {(num(minus(c, x)), num(c)) for c in conc for x in things if inn(c, x)}
    if not all((a, b) == (W, W) or (a != W and b == a + 1) for a, b in F):
        return False
    N_ = (True, frozenset([W]))                 # all things but w
    closed = inn(N_, 0) and all(inn(N_, b) for a, b in F if inn(N_, a))
    return (W, W) in F and closed and num(N_) == W and not inn(N_, W)


J('R081 theorem in a symbolic infinite domain: the finite numbers are all but w, their number is w, w is not finite',
  infinite)


def l5step():
    """the reduction step where it is not void: P = the naturals, h(z) = p z + q, seen in a window"""
    n = 0
    for p in range(1, 5):
        for q in range(0, 5):
            h = lambda z: p * z + q
            inR = lambda y: y >= q and (y - q) % p == 0
            for x in range(40):
                if inR(x):
                    continue
                n += 1
                if h(x) == x:
                    return False
                img = {h(z) for z in range(200) if z != x}
                want = {y for y in range(200) if inR(y) and y != h(x)}
                if {y for y in img if y < 200} != want or x in want:
                    return False
                if h(x) == x or not inR(h(x)):  # h(x) lies in P without x, not in the new image
                    return False
    return n > 100


J('R081 L5 step on an infinite concept, where one-one maps onto proper parts exist (linear maps, window 200)', l5step)


def l5():
    for d in range(6):
        for im in product(range(d), repeat=d):
            if len(set(im)) == d and set(im) != set(range(d)):
                return False
    return True


J('R081 L5: no one-one map of 0-5 things onto a proper part', l5)


def void():
    """the situations for which K11 announces the reduction step: x in P outside R, h one-one P -> R"""
    n = 0
    S = subs(range(5))
    for P in S:
        for R in S:
            if R <= P and P - R:
                n += sum(1 for im in permutations(sorted(R), len(P)))
    return n == 0


J('on 5 things the reduction-step part of the first reader\'s K11 has no case at all (it cannot fail)', void)


def greatest():
    for d in range(1, 5):
        D = range(d)
        for g in product((0, 1), repeat=d * d):
            if any(all(g[n * d + m] for m in D) for n in D) and not any(g[x * d + x] for x in D):
                return False
    return True


J('R081 second clause: a number exceeding all exceeds itself, all relations on 1-4 things', greatest)
