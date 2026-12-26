"""Referee's own checks. Own code; nothing imported from proof/. Numbers begin with 1."""
import itertools, math, os, random, re, sys
from functools import lru_cache
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = 0
def J(n, ok, msg):
    global bad
    bad += not ok
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {msg}")

def closure(suc, g, h):
    F, todo = set(), [(1, g)]
    while todo:
        p = todo.pop()
        if p not in F:
            F.add(p)
            if p[0] in suc:
                todo.append((suc[p[0]], h(p[0], p[1])))
    return F

# J01: A, step b -> b'. Successor injective (axiom 3 holds), 1 is a successor (axiom 2 fails).
suc, g, h = {1: 2, 2: 1}, 0, (lambda b, w: 1 - w if b == 2 else w)
F = closure(suc, g, h)
two = {w for b, w in F if b == 1}
extra = (1, g)                      # z = g differs from h(a,b,w) at b = 2
w2 = [w for b, w in F if b == 2]
J(1, len(set(suc.values())) == 2 and two == {0, 1} and h(2, w2[0]) != g and extra[1] == g,
  "without axiom 2 the pair (b',z), z != h, can be (1,g) and cannot be removed: the step b to b' needs axiom 2 as well as 3")

# J02: A on an initial segment 1..5 with axioms 2, 3 kept: closure single valued, one solution
ok, n = True, 0
suc = {1: 2, 2: 3, 3: 4, 4: 5}
keys = [(b, w) for b in range(1, 5) for w in (0, 1)]
for vals in itertools.product((0, 1), repeat=8):
    t = dict(zip(keys, vals))
    for g in (0, 1):
        n += 1
        F = closure(suc, g, lambda b, w: t[b, w])
        sols = [f for f in itertools.product((0, 1), repeat=5)
                if f[0] == g and all(f[b] == t[b, f[b-1]] for b in range(1, 5))]
        ok &= len(sols) == 1 and F == {(i+1, v) for i, v in enumerate(sols[0])}
J(2, ok, f"{n} recursions on 1..5: exactly one solution, equal to the least closed set")

# J03: lemma of B as a game: tuples alike for 2^q have equal rank-q types (witnesses up to max+2^(q+2))
def atoms(t):
    return tuple((x == y, y == x + 1) for x in t for y in t)
@lru_cache(maxsize=None)
def rank(t, q):
    if q == 0:
        return atoms(t[1:])
    return (atoms(t[1:]), frozenset(rank(t + (c,), q - 1) for c in range(1, max(t) + 2**(q+1) + 3)))
def alike(t, T):
    return tuple(d if abs(d) <= T else None for i, x in enumerate(t) for y in t[:i] for d in (x - y,))
ok, n = True, 0
for q, k, N in ((1, 1, 14), (1, 2, 11), (2, 1, 16), (2, 2, 12)):
    cls = {}
    for t in itertools.product(range(1, N+1), repeat=k):
        full = (1,) + t
        cls.setdefault(alike(full, 2**q), []).append(full)
    for ts in cls.values():
        n += len(ts) - 1
        ok &= len({rank(t, q) for t in ts}) == 1
J(3, ok and n > 0, f"ranks 1 and 2, one and two variables: {n} comparisons inside classes, no two types differ")

# J04: the inference d >= 1 in the lemma
T = 8
d_only = [d for d in range(-40, 41) if abs(d - 1) > T//2 and d < 1]
full = all(b + e >= 1 for b in range(1, 80) if abs(b - 1) > T for e in range(-T//2, T//2 + 1))
J(4, bool(d_only) and full, "'d is more than T/2 from the base point' allows d < 1; with b_i >= 1, |b_i-1| > T, |d-b_i| <= T/2 it gives d >= 1")

# J05: random formulas of rank <= 2 in Seq, = do not separate far pairs
random.seed(3)
def gen(depth, nv, qr):
    k = random.choice(['=', 'S'] if depth == 0 else ['=', 'S', 'n', 'a', 'o', 'E', 'E'])
    if k == 'E' and qr == 0:
        k = 'a'
    if k in ('=', 'S'):
        return (k, random.randrange(nv), random.randrange(nv))
    if k == 'n':
        return (k, gen(depth-1, nv, qr))
    if k in 'ao':
        return (k, gen(depth-1, nv, qr), gen(depth-1, nv, qr))
    return (k, gen(depth-1, nv+1, qr-1))
def ev(f, e):
    k = f[0]
    if k == '=': return e[f[1]] == e[f[2]]
    if k == 'S': return e[f[2]] == e[f[1]] + 1
    if k == 'n': return not ev(f[1], e)
    if k == 'a': return ev(f[1], e) and ev(f[2], e)
    if k == 'o': return ev(f[1], e) or ev(f[2], e)
    return any(ev(f[1], e + (c,)) for c in range(1, max(e) + 8))
pairs = [(10, 20), (20, 10), (11, 30), (30, 11), (25, 40)]
ok = all(len({ev(f, p) for p in pairs}) == 1 for f in (gen(4, 2, 2) for _ in range(600)))
J(5, ok, "600 random formulas of rank <= 2: one truth value on five far pairs with ratios on both sides of 1")

# J06: sum without own values: exhaustive closure of value tables on a grid
pts = [(a, b) for a in range(1, 9) for b in range(1, 9)]
base = {tuple(a for a, b in pts), tuple(b for a, b in pts), tuple(1 for _ in pts)}
idx = {p: i for i, p in enumerate(pts)}
cur = set(base)
for _ in range(2):
    new = set(cur)
    new |= {tuple(v+1 for v in f) for f in cur}
    L = list(cur)
    for g_ in L:
        for h_ in L:
            new.add(tuple(g_[idx[a, 1]] if b == 1 else h_[idx[a, b-1]] for a, b in pts))
    cur = new
target = tuple(a+b for a, b in pts)
J(6, target not in cur and all(min(abs(f[i]-z) for z in (a, b, 1)) <= 3 for f in cur for i, (a, b) in enumerate(pts)),
  f"{len(cur)} tables from two rounds of successor and recursion without own value: all within 3 of a, b or 1; a+b not among them")

# J07: product recursion: no step term x+c or c
xs = [lambda a, b: a, lambda a, b: b, lambda a, b: a*b, lambda a, b: 0]
hit = [1 for x in xs for c in range(-60, 61)
       if all(x(a, b)+c == a*b+a for a in range(1, 6) for b in range(1, 6))]
J(7, not hit, "no x+c (x = a, b, own value, or none; |c| <= 60) equals own value + a on a, b to 5")

# J08: C1 rational half and C2
ok = True
for p in range(1, 7):
    for q in range(1, 7):
        for x in range(1, 30):
            for y in range(1, 30):
                if q*x < p*y:
                    u, v = x+p, y+q
                    ok &= q*u < p*v and x*v < u*y
ok &= all((3*x+4*y)**2 - 2*(2*x+3*y)**2 == x*x - 2*y*y and (x*x >= 2*y*y or x*(2*x+3*y) < (3*x+4*y)*y)
          for x in range(1, 200) for y in range(1, 200))
J(8, ok, "mediant step for q.x<p.y (p, q to 6) and the step (3x+4y, 2x+3y) for x.x<2.y.y give greater ratios inside")

# J09: C3 moduli coprime when v is a positive multiple of n!
ok = all(math.gcd(1+i*v, 1+j*v) == 1 for n in range(1, 9) for m in range(1, 30) for v in (m*math.factorial(n),)
         for i in range(1, n+1) for j in range(1, i))
J(9, ok and math.gcd(1+1*1, 1+3*1) > 1, "moduli 1+i.v coprime for n to 8, 29 multiples of n!; not so for v without n!")

# J10: C4
ok = all(((a*c+1)*(b*c+1) == c*c*(a*b+1)+1) == (a+b == c) for a in range(1, 60) for b in range(1, 60) for c in range(1, 130))
J(10, ok, "(ac)'(bc)' = (cc(ab)')' iff a+b=c, a, b to 59, c to 129")

# J11: what the first reader's K10 leaves out: other u, v for a wrong value (doubling, b = 3)
good, wrong = 0, 0
for u in range(1, 4000):
    for v in range(1, 40):
        r = [u % (1+i*v) for i in (1, 2, 3)]
        if r[0] == 2 and r[1] == 2*r[0] and r[2] == 2*r[1]:
            good += 1
            wrong += r[2] != 8
J(11, good > 0 and wrong == 0, f"search over u < 4000, v < 40: {good} codings satisfy the clauses, {wrong} with a wrong last value")

# J12: K08's assertion cannot fail: for |a|,|b| <= 9, |c| <= 30 the two points always agree
ok = all((a*577*3000 + b*408*3000 + c < 0) == (a*1393*3000 + b*985*3000 + c < 0)
         for a in range(-9, 10) for b in range(-9, 10) for c in range(-30, 31))
ok &= all(3000 % m == 0 for m in range(1, 7))
J(12, ok, "every linear condition and congruence K08 can draw agrees at its two points by construction")

# J13: the remark that text.md lacks the rows of the note
t55 = open(os.path.join(ROOT, 'units/n09/page055/text.md')).read()
t108 = open(os.path.join(ROOT, 'units/n21/page108/text.md')).read()
r = lambda t, n: [l for l in t.split('\n') if l.startswith(n + ' |')]
J(13, not any(r(t55, f"r{i}") for i in range(28, 33)) and len(r(t108, 'r01')) == 1,
  "055 r28-r32 are absent from text.md; 108 r01 is present (the remark is right only in part)")
sys.exit(bad > 0)
