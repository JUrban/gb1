"""Checks for group III (pp. 109-110) and the consistency of groups I-IV.  Run: python -I -B checks/run_all.py
A-things: frozensets of A-things.  B-things: P(x,y), tagged pairs.  Classes: Python frozensets of things.
Only the operations below, one for each axiom of group III, are allowed to build classes."""
import itertools, random
random.seed(1929)


class P(tuple):                       # a pair, never equal to a set
    __slots__ = ()
    def __new__(cls, x, y): return tuple.__new__(cls, (x, y))


def isA(x): return isinstance(x, frozenset)


USED = set()
fs = frozenset
# ---- the operations demanded in III 1)-8)
def unit(a): assert isA(a); USED.add('1'); return fs([a])
def union(m, n): USED.add('2u'); return m | n
def inter(m, n): USED.add('2i'); return m & n
def rest(m, n): assert n <= m; USED.add('2r'); return m - n          # only for a subclass n of m
def ident(W): USED.add('3'); return fs(P(x, x) for x in W)
def elem(W): USED.add('4'); return fs(P(x, y) for x in W for y in W if isA(y) and x in y)
def dom(R): USED.add('5d'); return fs(p[0] for p in R)
def conv(R): USED.add('5c'); return fs(P(p[1], p[0]) for p in R)
def prod(m, n): USED.add('6'); return fs(P(x, y) for x in m for y in n)
def seven_xz(R): USED.add('7'); return fs(P(p[0][0], p[1]) for p in R)
def seven_yz(R): USED.add('7'); return fs(P(p[0][1], p[1]) for p in R)
def eight_xz(R, m): USED.add('8'); return fs(p for p in R if P(p[0][0], p[1]) in m)
def eight_yz(R, m): USED.add('8'); return fs(p for p in R if P(p[0][1], p[1]) in m)


O = fs(); S = lambda x: fs([x])
W = fs([O, S(O), S(S(O)), fs([O, S(O)]), P(O, O), P(S(O), P(O, O))])   # four sets, two pairs


class World:
    def __init__(s, W):
        s.W = W; s.Un = {1: W}
        s.I = ident(W | prod(W, W)); s.E = elem(W)
        T = inter(s.I, prod(prod(W, W), W))          # ((x,y),z) with z = (x,y)
        s.P1, s.P2 = seven_xz(T), seven_yz(T)        # x (y) is the first (second) member of z
    def U(s, n):
        if n not in s.Un: s.Un[n] = prod(s.U(n - 1), s.W)
        return s.Un[n]
    def un(s, M, i, n):
        if i < n: return prod(s.un(M, i, n - 1), s.W)
        M = inter(M, s.W)
        return M if n == 1 else prod(s.U(n - 1), M)
    def bi(s, R, i, j, n):
        if i == j: return s.un(dom(inter(R, s.I)), i, n)
        if i > j: return s.bi(conv(R), j, i, n)
        if j < n: return prod(s.bi(R, i, j, n - 1), s.W)
        if n == 2: return inter(R, prod(s.W, s.W))
        if i == n - 1: return eight_yz(s.U(n), R)
        return eight_xz(s.U(n), s.bi(R, i, n - 1, n - 1))
    def comp(s, f, n):                               # class of the n-tuples ((..(x1,x2)..),xn) with f
        k = f[0]
        if k == 'eps': return s.bi(s.E, f[1], f[2], n)
        if k == 'eq': return s.bi(s.I, f[1], f[2], n)
        if k == 'phi': return inter(s.bi(s.P1, f[1], f[3], n), s.bi(s.P2, f[2], f[3], n))
        if k == 'in': return s.un(f[2], f[1], n)
        if k == 'epsc': return s.un(dom(inter(s.E, prod(s.W, unit(f[2])))), f[1], n)
        if k == 'not': return rest(s.U(n), s.comp(f[1], n))
        if k == 'and': return inter(s.comp(f[1], n), s.comp(f[2], n))
        if k == 'ex': return dom(s.comp(f[1], n + 1))


def true(f, v, W):
    k = f[0]
    if k == 'eps': return isA(v[f[2] - 1]) and v[f[1] - 1] in v[f[2] - 1]
    if k == 'eq': return v[f[1] - 1] == v[f[2] - 1]
    if k == 'phi': return v[f[3] - 1] == P(v[f[1] - 1], v[f[2] - 1])
    if k == 'in': return v[f[1] - 1] in f[2]
    if k == 'epsc': return v[f[1] - 1] in f[2]
    if k == 'not': return not true(f[1], v, W)
    if k == 'and': return true(f[1], v, W) and true(f[2], v, W)
    return any(true(f[1], v + (x,), W) for x in W)


def tup(v):
    t = v[0]
    for x in v[1:]: t = P(t, x)
    return t


def rnd(n, d):
    r = random.random()
    if d == 0 or r < .15:
        i, j, k = (random.randint(1, n) for _ in range(3))
        return random.choice([('eps', i, j), ('eps', i, j), ('eq', i, j), ('phi', i, j, k), ('phi', i, j, k),
                              ('in', i, fs(x for x in W if random.random() < .5)),
                              ('epsc', i, random.choice([x for x in sorted(W, key=repr) if isA(x)]))])
    if r < .4: return ('not', rnd(n, d - 1))
    if r < .65 or n >= 4: return ('and', rnd(n, d - 1), rnd(n, d - 1))
    return ('ex', rnd(n + 1, d - 1))


def k01():
    w = World(W); bad = 0; N = 400; proper = 0
    for _ in range(N):
        n = random.randint(1, 3); f = rnd(n, 4)
        want = fs(tup(v) for v in itertools.product(W, repeat=n) if true(f, v, W))
        proper += 0 < len(want) < len(W) ** n
        bad += w.comp(f, n) != want
    need = {'1', '2i', '2r', '3', '4', '5d', '5c', '6', '7', '8'}
    return bad == 0 and proper > 100 and need <= USED, f"class theorem: {N} random formulas ({proper} neither empty nor full), {bad} wrong"


def k02():
    w = World(W); bad = 0; c = 0
    for n in (1, 2, 3, 4):
        at = [('eps', i, j) for i in range(1, n + 1) for j in range(1, n + 1)]
        at += [('eq', i, j) for _, i, j in at] + [('phi',) + t for t in itertools.product(range(1, n + 1), repeat=3)]
        for f in at:
            c += 1; bad += w.comp(f, n) != fs(tup(v) for v in itertools.product(W, repeat=n) if true(f, v, W))
    return bad == 0, f"all {c} atomic formulas eps, =, Phi in up to 4 places"


def k03():
    """Struck axiom, V, sorts, absolute complement, Russell's class, from 2)-6)."""
    sets = [O]
    for _ in range(3): sets = list({fs(c) for r in range(3) for c in itertools.combinations(sets, r)})
    D = fs(sets) | fs(S(x) for x in sets) | fs(P(x, O) for x in sets)
    base = fs(sets)
    E = fs(P(x, y) for x in D for y in D if isA(y) and x in y); I = ident(D)
    V = dom(I)
    russ = rest(V, dom(inter(E, I)))
    ok = V == D and base <= dom(E) and all(isA(x) for x in dom(E)) and russ == fs(x for x in D if not (isA(x) and x in x))
    return ok, "V = dom of 3); the A-things = dom of 4); Russell's class is built by 2)-5)"


def k04():
    """Literal IV 2 with separate sorts."""
    z = unit(O); R = prod(z, prod(z, z)); p = P(O, O)
    single = all(sum(q[0] == x for q in R) == 1 for x in dom(R))
    rng = dom(conv(R))
    return R == fs([P(O, p)]) and single and dom(R) == S(O) and rng == fs([p]) and not isA(p), \
        "class {(0,(0,0))} from 1), 6): domain (0), single-valued, its range has a member that is no A-thing"


def mem(x, a): return a >> x & 1
def bits(a): return [i for i in range(a.bit_length()) if a >> i & 1]
def code(xs):
    r = 0
    for x in xs: r |= 1 << x
    return r
def spair(x, y): return code([1 << x, code([0, 1 << y])])


def k05():
    N = 64; ok = True
    for a in range(N):
        for b in range(9): ok &= bits(a | 1 << b) == sorted(set(bits(a)) | {b})
        ok &= set(bits(code([y for x in bits(a) for y in bits(x)]))) == {y for x in bits(a) for y in bits(x)}
        for b in range(N): ok &= (a == b) == (bits(a) == bits(b)) == (mem(a, 1 << a) == mem(b, 1 << a))
    for a in range(12):
        sub = [s for s in range(a + 1) if s & ~a == 0]
        ok &= bits(code(sub)) == sub and len(sub) == 2 ** len(bits(a))
    # no set satisfies I 5: member 0 and closed under y -> (y) means unbounded members
    ok &= all(not (mem(0, a) and all(mem(1 << y, a) for y in bits(a))) for a in range(4096))
    return ok, "hereditarily finite sets (coded by numbers): I 1)-4) hold on codes < 64 (Pt < 12); I 5 fails for all codes < 4096"


def k06():
    seen = {}; ok = True
    for x in range(5):
        for y in range(4):
            p = spair(x, y); ok &= p not in seen; seen[p] = 1
    cnt = 0
    for a in range(16):                       # IV 2 for every map of a into {0..4} and the pair-set (0,0)
        for vals in itertools.product([0, 1, 2, 3, 4, spair(0, 0)], repeat=len(bits(a))):
            b = code(set(vals)); cnt += 1; ok &= set(bits(b)) == set(vals)
        for m in range(16):                   # IV 1
            if m & ~a == 0: ok &= set(bits(m)) <= set(bits(a))
    C = [(x, bits(x)[0]) for x in range(1, 300)]     # III 9: least member
    ok &= all(mem(y, x) for x, y in C) and len({x for x, _ in C}) == 299
    return ok, f"same model, pairs as sets of p. 111 r20: IV 1, IV 2 literally ({cnt} maps), choice by the least member"


def k07():
    """Swap of two B-things p, q that are not pairs: every operation of III commutes with it."""
    p, q = ('atom', 1), ('atom', 2)
    A = [O, S(O), S(S(O))]; base = A + [p, q]
    def sw(x):
        if x == p: return q
        if x == q: return p
        return P(sw(x[0]), sw(x[1])) if isinstance(x, P) else x
    im = lambda m: fs(sw(x) for x in m)
    L1 = base + [P(x, y) for x in base for y in base]
    def inv(xs, k):
        m = fs(random.sample(xs, k)); return m | im(m)
    ok = im(ident(L1)) == ident(L1) and im(elem(fs(base))) == elem(fs(base))
    bin_ = [P(x, y) for x in base for y in base]; tri = [P(P(x, y), z) for x in base for y in base for z in base]
    for _ in range(300):
        m, n, R, T = inv(L1, 5), inv(L1, 5), inv(bin_, 6), inv(tri, 9)
        out = [union(m, n), inter(m, n), rest(m, inter(m, n)), dom(R), conv(R), prod(m, n), seven_xz(T), seven_yz(T),
               eight_xz(T, R), eight_yz(T, R)] + [unit(a) for a in A]
        ok &= all(im(x) == x and x != fs([p]) for x in out)
    return ok, "classes invariant under a swap of two unpaired B-things are closed under III; the unit class of one is missing"


def k08():
    n = 0; bad = 0; T = [0, 1]
    tri = [P(P(x, y), z) for x in T for y in T for z in T]; pr = [P(x, y) for x in T for y in T]
    for r in range(256):
        R = fs(t for i, t in enumerate(tri) if r >> i & 1)
        bad += dom(R) != fs(P(x, y) for x in T for y in T if any(P(P(x, y), z) in R for z in T))
        bad += seven_xz(R) != fs(P(x, z) for x in T for z in T if any(P(P(x, y), z) in R for y in T))
        bad += seven_yz(R) != fs(P(y, z) for y in T for z in T if any(P(P(x, y), z) in R for x in T))
        for k in range(16):
            m = fs(t for i, t in enumerate(pr) if k >> i & 1); n += 1
            bad += eight_xz(R, m) != inter(R, fs(t for t in tri if P(t[0][0], t[1]) in m))
    return bad == 0, f"5), 7) = quantifying away z, y, x of a triple; 8) = adding an idle place ({n} cases)"


for name, f in list(globals().items()):
    if name[0] == 'k' and name[1:].isdigit():
        try: good, msg = f()
        except Exception as e: good, msg = False, repr(e)
        print(name.upper(), 'PASS' if good else 'FAIL', msg)
