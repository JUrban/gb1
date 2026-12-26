"""Referee's own checks (group III, pp. 109-110).  Own code; things are ints/tuples.
A-things: ('s', frozenset).  B-things: ('p', x, y).  Classes: frozensets of things."""
import itertools, random
random.seed(7)


def S(*xs): return ('s', frozenset(xs))
def P(x, y): return ('p', x, y)
def isA(x): return x[0] == 's'
def eps(x, y): return isA(x) and isA(y) and x in y[1]


O = S(); O1 = S(O); O2 = S(O1); T = S(O, O1)
W = frozenset([O, O1, O2, T, P(O, O), P(O1, P(O, O))])
fs = frozenset

# the demanded operations, one per clause of III
unit = lambda a: (fs([a]) if isA(a) else None)
inter = lambda m, n: m & n
rest = lambda m, n: m - n
ident = lambda V: fs(P(x, x) for x in V)
elem = lambda V: fs(P(x, y) for x in V for y in V if eps(x, y))
dom = lambda R: fs(p[1] for p in R)
conv = lambda R: fs(P(p[2], p[1]) for p in R)
prod = lambda m, n: fs(P(x, y) for x in m for y in n)
s_xz = lambda R: fs(P(p[1][1], p[2]) for p in R)
s_yz = lambda R: fs(P(p[1][2], p[2]) for p in R)
e_xz = lambda R, m: fs(p for p in R if P(p[1][1], p[2]) in m)
e_yz = lambda R, m: fs(p for p in R if P(p[1][2], p[2]) in m)

I = ident(W); E = elem(W)
Z = inter(I, prod(prod(W, W), W)); F1, F2 = s_xz(Z), s_yz(Z)
_U = {1: W}


def U(n):
    if n not in _U: _U[n] = prod(U(n - 1), W)
    return _U[n]


def un(M, i, n):
    if i < n: return prod(un(M, i, n - 1), W)
    M = inter(M, W)
    return M if n == 1 else prod(U(n - 1), M)


def bi(R, i, j, n):
    if i == j: return un(dom(inter(R, I)), i, n)
    if i > j: return bi(conv(R), j, i, n)
    if j < n: return prod(bi(R, i, j, n - 1), W)
    if n == 2: return inter(R, U(2))
    if i == n - 1: return e_yz(U(n), R)
    return e_xz(U(n), bi(R, i, n - 1, n - 1))


# terms: int = variable place; thing or ('cls', frozenset) = parameter
def var(t): return isinstance(t, int)


def comp(f, n):
    k = f[0]
    if k == 'not': return rest(U(n), comp(f[1], n))
    if k == 'and': return inter(comp(f[1], n), comp(f[2], n))
    if k == 'ex': return dom(comp(f[1], n + 1))
    if k == 'eta':
        x, y = f[1], f[2]
        if var(y): return rest(U(n), U(n))                 # sorts disjoint: no thing is a class
        M = y[1]
        if var(x): return un(M, x, n)
        return U(n) if x in M else rest(U(n), U(n))
    args = f[1:]
    for pos, a in enumerate(args):
        if not var(a):                                      # THE STEP MISSING IN 3.1: parameter -> variable, {a}, domain
            g = (k,) + args[:pos] + (n + 1,) + args[pos + 1:]
            u = unit(a); assert u is not None
            return dom(inter(comp(g, n + 1), prod(U(n), u)))
    if k == 'eps': return bi(E, args[0], args[1], n)
    if k == 'eq': return bi(I, args[0], args[1], n)
    return inter(bi(F1, args[0], args[2], n), bi(F2, args[1], args[2], n))


def true(f, v):
    k = f[0]
    if k == 'not': return not true(f[1], v)
    if k == 'and': return true(f[1], v) and true(f[2], v)
    if k == 'ex': return any(true(f[1], v + (x,)) for x in W)
    g = lambda t: v[t - 1] if var(t) else t
    if k == 'eta': return not var(f[2]) and g(f[1]) in f[2][1]
    if k == 'eps': return eps(g(f[1]), g(f[2]))
    if k == 'eq': return g(f[1]) == g(f[2])
    return g(f[3]) == P(g(f[1]), g(f[2]))


def tup(v):
    t = v[0]
    for x in v[1:]: t = P(t, x)
    return t


def ext(f, n): return fs(tup(v) for v in itertools.product(W, repeat=n) if true(f, v))


APARS = sorted((x for x in W if isA(x)), key=repr)
MPAR = ('cls', fs([O, T, P(O, O)]))


def atoms(n):
    ts = list(range(1, n + 1)) + APARS[:3]
    for a, b in itertools.product(ts, repeat=2):
        yield ('eps', a, b); yield ('eq', a, b)
    for a, b, c in itertools.product(ts, repeat=3):
        yield ('phi', a, b, c)
    for a in ts:
        yield ('eta', a, MPAR)
        if n >= 1: yield ('eta', a, 1)


def j01():
    c = bad = 0
    for n in (1, 2):
        for f in atoms(n):
            c += 1; bad += comp(f, n) != ext(f, n)
    return bad == 0, f"all {c} atoms in 1-2 places incl. x=a, a eps x, Phi with parameters, eta: right once parameters are removed by {{a}}+domain, {bad} wrong"


def j02():
    at = {n: list(atoms(n)) for n in (1, 2, 3, 4)}

    def rnd(n, d):
        r = random.random()
        if d == 0 or r < .2: return random.choice(at[n])
        if r < .4: return ('not', rnd(n, d - 1))
        if r < .65 or n >= 3: return ('and', rnd(n, d - 1), rnd(n, d - 1))
        return ('ex', rnd(n + 1, d - 1))
    bad = sum(comp(f, n) != ext(f, n) for n, f in ((n, rnd(n, 3)) for n in (random.randint(1, 2) for _ in range(250))))
    return bad == 0, f"250 random formulas over the full atom list (bound variables included), {bad} wrong"


def j03():
    D = [O, O1, O2, T, S(O2)]
    empty = not inter(elem(fs(D)), ident(fs(D)))
    inD = fs(x for x in D if any(eps(x, y) for y in D))
    return empty and inD != fs(D), "reader's K03 is weak: with well-founded sets 4)&3) is empty (Russell class = V), and dom of 4) is not all A-things of a finite domain"


def j04():
    bad = 0
    for _ in range(2000):
        vals = [random.randrange(10 ** 6) for _ in range(random.randint(0, 6))]
        b = sum(1 << x for x in set(vals) if x < 4000)
        bad += {i for i in range(b.bit_length()) if b >> i & 1} != {x for x in vals if x < 4000}
    return bad == 0, "reader's K06 IV 2 assertion is a code/decode round trip, true of any list; IV 1 assertion is m<=a implies bits(m)<=bits(a)"


def j05():
    p, q = ('s?', 1), ('s?', 2)                       # two B-things that are no pairs
    base = [O, O1, p, q]; pr = [P(x, y) for x in base for y in base]
    tri = [P(P(x, y), z) for x in base for y in base for z in base]

    def sw(x):
        if x == p: return q
        if x == q: return p
        return P(sw(x[1]), sw(x[2])) if x[0] == 'p' else x
    im = lambda m: fs(map(sw, m))
    ok = im(ident(fs(base + pr))) == ident(fs(base + pr)) and im(elem(fs(base))) == elem(fs(base))
    for _ in range(500):
        m, n, R, Q = (fs(random.sample(pr, 5)), fs(random.sample(pr, 5)), fs(random.sample(pr, 6)), fs(random.sample(tri, 12)))
        for op, a in ((inter, (m, n)), (rest, (m, inter(m, n))), (dom, (R,)), (conv, (R,)), (prod, (m, n)),
                      (s_xz, (Q,)), (s_yz, (Q,)), (e_xz, (Q, R)), (e_yz, (Q, R))):
            ok &= op(*map(im, a)) == im(op(*a))
    return ok and im(fs([p])) != fs([p]), "swap of two non-pair B-things commutes with every operation (equivariance, not only on invariant classes); {p} not invariant"


def j06():
    c = 0
    for n in range(1, 5):
        for r in range(1 << (n * n)):
            m = [fs(x for x in range(n) if r >> (x * n + a) & 1) for a in range(n)]
            russ = fs(x for x in range(n) if x not in m[x]); c += 1
            if russ in m: return False, "Russell class is a set"
    return True, f"S16: in all {c} membership relations on 1-4 things no thing has exactly the members of Russell's class"


def j07():
    zero = unit(O); one = prod(zero, zero); R = prod(zero, one)
    z = P(O, O)
    pair = lambda x, y: S(S(x), S(O, S(y)))
    xs = [O, O1, O2, T, S(T), S(O2), S(O, O2)]
    inj = len({pair(x, y) for x in xs for y in xs}) == len(xs) ** 2
    return R == fs([P(O, z)]) and dom(R) == fs([O]) and not isA(z) and inj, \
        "S18: {(0,(0,0))} from 1)+6), domain = members of (0), value no set; p.111 pair ((x),(0,(y))) injective on 49 pairs"


def j08():
    A = [O, O1]
    tri = [P(P(x, y), z) for x in A for y in A for z in A]; pr = [P(x, y) for x in A for y in A]
    bad = 0
    for k in range(16):
        m = fs(t for i, t in enumerate(pr) if k >> i & 1)
        bad += e_yz(fs(tri), m) != fs(P(P(x, y), z) for x in A for y in A for z in A if P(y, z) in m)
    return bad == 0, "second half of 8) (not tested by reader's K08) adds an idle first place, 16 classes"


for name, f in list(globals().items()):
    if name[0] == 'j' and name[1:].isdigit():
        try: good, msg = f()
        except Exception as e: good, msg = False, repr(e)
        print(name.upper(), 'PASS' if good else 'FAIL', msg)
