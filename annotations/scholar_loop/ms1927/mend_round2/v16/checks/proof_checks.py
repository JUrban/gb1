"""Checks for page 055 r28-r32 with page 108 r00-r01.  Numbers begin with 1 (page 47: P(1)).
K01-K11: the programs of the first proof (messages of K03 and K10 reworded to what they test); K12-K15: the mended steps."""
import itertools, math, random, sys
from fractions import Fraction as Fr
bad = 0
def K(n, ok, msg):
    global bad; bad += not ok
    print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {msg}")

# K01 the schema f(1)=g, f(b')=h(b,f(b)) (parameter a fixed) has exactly one solution
ok, cnt = True, 0
for V, L in ((2, 5), (3, 3)):
    for h in itertools.product(range(V), repeat=(L-1)*V):
        for g in range(V):
            cnt += 1
            sols = sum(f[0] == g and all(f[b+1] == h[b*V+f[b]] for b in range(L-1))
                       for f in itertools.product(range(V), repeat=L))
            ok &= sols == 1
K(1, ok, f"one solution for each of {cnt} recursions (2 values to b=5, 3 values to b=3)")

# K02 the two recursions, run literally with nothing but the successor, give + and .
def rec(g, h):
    def f(a, b):
        v = g(a)
        for i in range(1, b): v = h(a, i, v)
        return v
    return f
s = lambda x: x+1
plus = rec(s, lambda a, b, v: s(v))
times = rec(lambda a: a, lambda a, b, v: plus(v, a))
K(2, all(plus(a, b) == a+b and times(a, b) == a*b for a in range(1, 26) for b in range(1, 26)),
  "a+1=a', a+b'=(a+b)'; a.1=a, a.b'=a.b+a give sum and product, a, b to 25")

# K03 which ingredients the defining expression must be allowed.  A term in the successor alone is x+c or a constant:
# it is a target only if target-x is constant for one variable x.
pts = [(a, b) for a in (1, 2) for b in (1, 2)]
def onevar(target, xs): return any(len({target(a, b)-x(a, b) for a, b in pts}) == 1 for x in xs)
A, B, Z = (lambda a, b: a), (lambda a, b: b), (lambda a, b: 0)
own = not onevar(lambda a, b: a+b+1, [A, B, Z]) and onevar(lambda a, b: a+b+1, [A, B, Z, lambda a, b: a+b])
pre = not onevar(lambda a, b: a*b+a, [A, B, Z, lambda a, b: a*b])
K(3, own and pre, "with the successor as only earlier function: a+b' is a term only if the own value is allowed; a.b' is none even then")

# K04 the back-and-forth step for (numbers, Seq, =), base point 1, threshold T -> T/2
def typ(t, T):
    t = (1,)+tuple(t)
    return tuple((d if abs(d) <= T else None) for i in range(len(t)) for j in range(i) for d in (t[i]-t[j],))
def answer(a, b, c, T):
    a, b = (1,)+tuple(a), (1,)+tuple(b)
    for x, y in zip(a, b):
        if abs(c-x) <= T//2: return y+c-x
    return max(b)+T
ok, cnt = True, 0
for T, k, N in ((2, 1, 14), (2, 2, 11), (4, 1, 18), (4, 2, 15), (8, 1, 30), (8, 2, 20), (2, 3, 7)):
    cls = {}
    for t in itertools.product(range(1, N+1), repeat=k): cls.setdefault(typ(t, T), []).append(t)
    for ts in cls.values():
        reps = ts if len(ts) < 40 else ts[:20]+ts[-20:]
        for a in reps:
            for b in reps:
                for c in range(1, N+T+1):
                    d = answer(a, b, c, T); cnt += 1
                    ok &= d >= 1 and typ(a+(c,), T//2) == typ(b+(d,), T//2)
def atoms(t):
    t = (1,)+t
    return tuple((x == y, y == x+1) for x in t for y in t)
at = {}
for t in itertools.product(range(1, 8), repeat=3): at.setdefault(typ(t, 1), set()).add(atoms(t))
K(4, ok and all(len(v) == 1 for v in at.values()),
  f"answering move keeps the half threshold ({cnt} moves); threshold 1 fixes all = and Seq")

# K05 so <, +, . are not definable from Seq and =
ok = True
for q in range(0, 21):
    T = 2**q; k = 10*T
    ok &= typ((k, 2*k), T) == typ((2*k, k), T) and k < 2*k
    ok &= typ((k, 2*k, 3*k), T) == typ((k, 2*k, 4*k), T)
    ok &= typ((k, 2*k, 2*k*k), T) == typ((k, 2*k, 2*k*k+k), T)
K(5, ok, "for ranks 0..20: tuples alike to Seq and = on which <, + and . differ")

# K06 no relation with S(R) is definable from Seq and = : far pairs of one type lie on both sides of every cut
ok, n = True, 0
cuts = [Fr(p, q) for p in range(1, 13) for q in range(1, 13)]+[Fr(math.isqrt(m*10**20), 10**10) for m in (2, 3, 5, 7)]
for r in set(cuts):
    for q in range(0, 9):
        T = 2**q; n += 1
        def far(lo, hi):                       # a pair with ratio strictly between lo and hi, all distances > T
            m = (lo+hi)/2
            if m == 1: m = (lo+m)/2
            t = (2*T+4)*m.denominator
            return m.numerator*t, m.denominator*t
        x, y = far(Fr(0), r); u, v = far(r, 2*r)
        ok &= Fr(x, y) < r < Fr(u, v) and typ((x, y), T) == typ((u, v), T) == ((None,)*3)
K(6, ok, f"{n} cases (cut, rank): a pair inside and a pair outside the cut of the same type")

# K07 the two conditions of page 50 on examples: q.x<p.y (addition only) and x.x<2.y.y
def closed(R, N): return all(not (R(x, y) and u*y < v*x) or R(u, v)
                             for x in range(1, N) for y in range(1, N) for u in range(1, N) for v in range(1, N))
ok = True
for p, q in ((1, 1), (2, 3), (5, 2)):
    R = lambda x, y: q*x < p*y
    ok &= closed(R, 13) and any(R(1, y) for y in range(1, 9)) and not R(9, 1)
    ok &= all(R(x+p, y+q) and x*(y+q) < (x+p)*y for x in range(1, 40) for y in range(1, 40) if R(x, y))
R2 = lambda x, y: x*x < 2*y*y
ok &= closed(R2, 13) and R2(1, 1) and not R2(2, 1)
ok &= all(R2(3*x+4*y, 2*x+3*y) and x*(2*x+3*y) < (3*x+4*y)*y for x in range(1, 90) for y in range(1, 90) if R2(x, y))
# identity of degree 2 in x, y: agreement on a 3x3 grid proves it
ok &= all((3*x+4*y)**2-2*(2*x+3*y)**2 == x*x-2*y*y for x in range(3) for y in range(3))
ok &= all((3*x+4*y)*y-x*(2*x+3*y) == 2*(2*y*y-x*x) for x in range(3) for y in range(3))
K(7, ok, "cuts 1, 2/3, 5/2 and root 2: not empty, not all, closed downward, no greatest ratio")

# K08 addition alone: linear conditions and congruences are constant in a cone about an irrational ray
random.seed(1); ok, n = True, 0
r2 = Fr(math.isqrt(2*10**40), 10**20)
for _ in range(300):
    ats = [(random.randint(-9, 9), random.randint(-9, 9), random.randint(-30, 30), random.randint(1, 6)) for _ in range(4)]
    def val(x, y): return tuple((a*x+b*y+c < 0, (a*x+b*y+c) % m == 0) for a, b, c, m in ats)
    # conv. 577/408 > root 2 > 1393/985 ; no slope with coefficients to 9 lies between or near
    t = 60*50
    n += 1; ok &= val(577*t, 408*t) == val(1393*t, 985*t)
K(8, ok and Fr(1393, 985) < r2 < Fr(577, 408), f"{n} random sets of such conditions do not separate the two sides of root 2 (illustration)")

# K09 beta: every finite sequence is given by two numbers
def code(seq):
    n = len(seq); v = math.factorial(n)*max(seq)
    u, M = 0, 1
    for i, c in enumerate(seq, 1):
        m = 1+i*v; assert math.gcd(m, M) == 1 and c < m
        u += M*(((c-u)*pow(M, -1, m)) % m); M *= m
    return u or M, v
beta = lambda u, v, i: u % (1+i*v)
ok, n = True, 0
for L, V in ((1, 9), (2, 9), (3, 7), (4, 5), (5, 4)):
    for q in itertools.product(range(1, V+1), repeat=L):
        u, v = code(q); n += 1
        ok &= u >= 1 and all(beta(u, v, i) == c for i, c in enumerate(q, 1))
K(9, ok, f"two numbers u, v found for each of {n} sequences")

# K10 the formula in + and . for a recursion, evaluated for powers and factorials
def holds(G, H, a, b, u, v, c):
    return beta(u, v, 1) == G(a) and all(beta(u, v, i+1) == H(a, i, beta(u, v, i)) for i in range(1, b)) and beta(u, v, b) == c
ok = True
for G, H in ((lambda a: a, lambda a, i, d: d*a), (lambda a: 1, lambda a, i, d: d*(i+1)), (lambda a: a, lambda a, i, d: d*d+i)):
    f = rec(G, H)
    for a in range(1, 5):
        for b in range(1, 6):
            u, v = code([f(a, i) for i in range(1, b+1)])
            ok &= holds(G, H, a, b, u, v, f(a, b)) and not holds(G, H, a, b, u, v, f(a, b)+1)
# the recursion clauses fix the last remainder (follows from the clauses alone)
f = rec(lambda a: a, lambda a, i, d: d*a)
ok &= all(beta(u, v, 3) == 8 for u in range(1, 1500) for v in range(1, 40)
          if beta(u, v, 1) == 2 and all(beta(u, v, i+1) == 2*beta(u, v, i) for i in (1, 2)))
K(10, ok, "powers, factorials and v.v+i: the formula holds for the value and not for the next number")

# K11 with the product given, the sum is definable from Seq
ok = all((s(a*c)*s(b*c) == s(c*c*s(a*b))) == (a+b == c) for a in range(1, 41) for b in range(1, 41) for c in range(1, 90))
K(11, ok, "(ac)'(bc)' = (cc(ab)')' exactly when a+b=c, a, b to 40, c to 89")

# K12 A, first paragraph: existence and uniqueness from axioms 1)-4) of page 5
def least(suc, g, h):                          # least set with (1,g) and, with (b,w), also (b',h(b,w))
    F, todo = set(), [(1, g)]
    while todo:
        p = todo.pop()
        if p in F: continue
        F.add(p); b, w = p
        if b in suc: todo.append((suc[b], h[b, w]))
    return F
ok, n, m = True, 0, 0
for N in (1, 2, 3, 4):                         # finite systems with induction: each breaks axiom 2) or 3) ...
    for im in itertools.product(range(1, N+1), repeat=N):
        suc = dict(enumerate(im, 1)); seen, x = set(), 1
        while x not in seen: seen.add(x); x = suc[x]
        if len(seen) < N: continue
        n += 1; ok &= 1 in im or len(set(im)) < N
        keys = [(b, w) for b in suc for w in (0, 1)]; fail = False
        for vals in itertools.product((0, 1), repeat=2*N):
            h = dict(zip(keys, vals))
            for g in (0, 1):
                sol = any(f[0] == g and all(f[suc[b]-1] == h[b, f[b-1]] for b in suc) for f in itertools.product((0, 1), repeat=N))
                fail |= not sol
                F = least(suc, g, h)
                ok &= sol == all(sum((b, w) in F for w in (0, 1)) == 1 for b in suc)
        ok &= fail                             # ... and has a recursion without solution
for vals in itertools.product((0, 1, 2), repeat=9):   # numbers 1..4, axioms 2), 3) kept: least set is a solution
    suc = {1: 2, 2: 3, 3: 4}; h = dict(zip([(b, w) for b in (1, 2, 3) for w in (0, 1, 2)], vals))
    for g in (0, 1, 2):
        F = least(suc, g, h); f = dict(F); m += 1
        ok &= len(F) == 4 == len(f) and f[1] == g and all(f[b+1] == h[b, f[b]] for b in suc)
K(12, ok, f"all {n} finite systems with induction (to 4 things) break axiom 2) or 3) and have a recursion without solution; "
          f"with 2), 3) kept the least set is the solution ({m} recursions to b=4)")

# K13 A, second paragraph, sum: functions built without own values stay near an argument or 1
random.seed(7)
def gen(d):                                    # function of (a,b) and its constant C by the rules of the proof
    k = random.choice("SURR") if d else random.choice("ab1")
    if k == "a": return (lambda a, b: a), 0
    if k == "b": return (lambda a, b: b), 0
    if k == "1": return (lambda a, b: 1), 0
    if k == "S": f, C = gen(d-1); return (lambda a, b: f(a, b)+1), C+1
    if k == "U":
        (f, C), (u, D), (v, E) = gen(d-1), gen(d-1), gen(d-1)
        return (lambda a, b: f(u(a, b), v(a, b))), C+max(D, E)
    (g, C), (h, D) = gen(d-1), gen(d-1)
    return (lambda a, b: g(a, 1) if b == 1 else h(a, b-1)), max(C, D+1)
ok, n = True, 3000
for _ in range(n):
    f, C = gen(5)
    ok &= all(min(abs(f(a, b)-z) for z in (a, b, 1)) <= C for a in (1, 2, 5, 40, 99) for b in (1, 2, 3, 41, 98))
    ok &= f(C+2, C+2) != 2*C+4
ok &= all(min(2*w-w, 2*w-1) > C for C in range(400) for w in (C+2,))
K(13, ok, f"{n} functions built without own values keep the bound, none is a+b; a+b leaves every bound at a=b=C+2 (C to 399)")

# K14 the situation against the old sum step: with P(a,b)=a+b' the recursion of a+b needs no own value, but P leaves every bound
P = rec(lambda a: s(s(a)), lambda a, b, v: s(v))
nov = rec(s, lambda a, b, v: P(a, b))
ok = all(P(a, b) == a+b+1 and nov(a, b) == a+b for a in range(1, 26) for b in range(1, 26))
ok &= all(min(abs(P(w, w)-w), P(w, w)-1) > C for C in range(200) for w in (C+2,))
K(14, ok, "a+b'=P(a,b) without own value there, a, b to 25; P has one in its own recursion and leaves every bound (C to 199)")

# K15 product: no term x+c works; P and the predecessor V do the work of +
V = lambda b: rec(lambda a: 1, lambda a, i, v: i)(1, b)
M = rec(lambda a: a, lambda a, b, v: V(P(v, a)))
ok = all(M(a, b) == a*b for a in range(1, 16) for b in range(1, 16)) and all(P(a, b) != a+b for a in range(1, 16) for b in range(1, 16))
for x in (A, B, lambda a, b: a*b, Z): ok &= len({a*b+a-x(a, b) for a, b in pts}) > 1
K(15, ok, "a.b' = a.b+a is no x+c (x = a, b, a.b or none); with P and V as earlier functions the recursion gives a.b, a, b to 15")
sys.exit(bad > 0)
