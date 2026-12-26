"""Referee's own checks of R061.  Uses none of the first reader's code.  Formulas: a str is a variable,
('>',a,b) ('&',a,b) ('|',a,b) ('~',a,b) (equivalence) ('n',a) (bar)."""
import itertools, random, time
from functools import lru_cache
t0 = time.time(); res = []
def J(ok, text):
    res.append(bool(ok)); print("J%02d %s %s" % (len(res), "PASS" if ok else "FAIL", text), flush=True)
def I(a, b): return ('>', a, b)

# ---- derivability from I = intuitionistic implication (complete search for long normal proofs)
def split(f):
    hs = []
    while not isinstance(f, str): hs.append(f[1]); f = f[2]
    return hs, f
@lru_cache(maxsize=400000)
def closed(ctx):
    """the atoms derivable from ctx, and the contexts' least fixed point"""
    got = set(x for x in ctx if isinstance(x, str))
    changed = True
    while changed:
        changed = False
        for h in ctx:
            hs, p = split(h)
            if p not in got and all(prv(ctx, x, frozenset(got)) for x in hs):
                got.add(p); changed = True
    return frozenset(got)
def prv(ctx, g, got):
    hs, p = split(g)
    new = ctx | frozenset(hs)
    if new == ctx: return p in got
    return p in closed(new)          # strictly larger context inside the subformulas: terminates
def provable(f, ctx=frozenset()):
    hs, p = split(f); return p in closed(frozenset(ctx) | frozenset(hs))

# J01: distribution from I2, I3, I4 alone
I2 = lambda a, b: I(I(a, I(a, b)), I(a, b))
I3 = lambda a, b, c: I(I(a, I(b, c)), I(b, I(a, c)))
I4 = lambda a, b, c: I(I(b, c), I(I(a, b), I(a, c)))
def mp(x, xy):
    assert not isinstance(xy, str) and xy[1] == x; return xy[2]
def comp(f, g):   # f: X>Y, g: Y>Z  gives X>Z, by I4 and two detachments
    return mp(f, mp(g, I4(f[1], g[1], g[2])))
a, b, c = 'A', 'B', 'C'
s1 = I3(a, b, c)                                   # (a>(b>c)) > (b>(a>c))
s2 = I4(a, b, I(a, c))                             # (b>(a>c)) > ((a>b)>(a>(a>c)))
s3 = comp(s1, s2)
s4 = I2(a, c)                                      # (a>(a>c)) > (a>c)
s5 = mp(s4, I4(I(a, b), I(a, I(a, c)), I(a, c)))   # ((a>b)>(a>(a>c))) > ((a>b)>(a>c))
J(comp(s3, s5) == I(I(a, I(b, c)), I(I(a, b), I(a, c))), "distribution formula follows from instances of I2, I3, I4 by detachment alone")

# J02/J03: the statement itself on small cases: each pure formula is derivable from I, or false in a finite
# Kripke model (the closed subsets of its subformulas), where I-IV are valid with the usual &, v, equivalence
def subs(f): return {f} if isinstance(f, str) else {f} | subs(f[1]) | subs(f[2])
def model(f):
    S = list(subs(f)); W = set()
    for r in range(len(S) + 1):
        for t in itertools.combinations(S, r):
            T = frozenset(t)
            W.add(frozenset(x for x in S if provable(x, T)))
    return list(W)
def forces(f, w, W, memo):
    k = (f, w)
    if k not in memo:
        if isinstance(f, str): memo[k] = f in w
        else:
            up = [v for v in W if w <= v]
            x, y = f[1], f[2] if len(f) > 2 else None
            if f[0] == '>': memo[k] = all(not forces(x, v, W, memo) or forces(y, v, W, memo) for v in up)
            elif f[0] == '&': memo[k] = forces(x, w, W, memo) and forces(y, w, W, memo)
            elif f[0] == '|': memo[k] = forces(x, w, W, memo) or forces(y, w, W, memo)
            else: memo[k] = forces(I(x, y), w, W, memo) and forces(I(y, x), w, W, memo)
    return memo[k]
@lru_cache(None)
def trees(k, at):
    if k == 0: return tuple(at)
    return tuple(I(l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at))
def decide(forms, deadline):
    n = p = 0
    for f in forms:
        if time.time() - t0 > deadline: break
        if provable(f): p += 1
        else:
            W = model(f); m = {}
            if all(forces(f, w, W, m) for w in W): return n, p, f
        n += 1
    return n, p, None
small = [f for k in range(5) for f in trees(k, ('A', 'B', 'C'))]
n, p, bad = decide(small, 25)
J(bad is None and n == len(small), "statement, all %d pure formulas in A,B,C up to 4 arrows (of %d): %d derivable from I, %d false in a model of I-IV" % (n, len(small), p, n - p))
rnd = random.Random(7)
def rand(k, at):
    if k == 0: return rnd.choice(at)
    i = rnd.randrange(k); return I(rand(i, at), rand(k - 1 - i, at))
n, p, bad = decide([rand(rnd.randint(5, 8), 'ABC') for _ in range(3000)], 33)
J(bad is None and n > 100, "statement, %d random pure formulas of 5 to 8 arrows: %d derivable from I, %d refuted in a model of I-IV" % (n, p, n - p))

# J04..: the translation, written anew
def chain(xs, y):
    for x in reversed(xs): y = I(x, y)
    return y
def T(f, P, orvars=None):
    if isinstance(f, str): return (f,)
    if f[0] == 'n': return (chain(T(f[1], P, orvars), 'z'),)
    x, y = T(f[1], P, orvars), T(f[2], P, orvars)
    if f[0] == '>': return tuple(chain(x, m) for m in y)
    if f[0] == '&': return x + y
    if f[0] == '~': return tuple(chain(x, m) for m in y) + tuple(chain(y, m) for m in x)
    Q = P if orvars is None else orvars(f)
    return tuple(I(chain(x, q), I(chain(y, q), q)) for q in Q)
def have(prem, concl, P, ov=None):
    ctx = frozenset(m for q in prem for m in T(q, P, ov))
    return all(provable(m, ctx) for m in T(concl, P, ov))
def form(d, at):
    if d == 0 or rnd.random() < .45: return rnd.choice(at)
    op = rnd.choice('>>&|~'); return (op, form(d - 1, at), form(d - 1, at))
AX = [lambda A, B, C: I(A, I(B, A)), lambda A, B, C: I2(A, B), lambda A, B, C: I3(A, B, C), lambda A, B, C: I4(A, B, C),
      lambda A, B, C: I(('&', A, B), A), lambda A, B, C: I(('&', A, B), B),
      lambda A, B, C: I(I(A, B), I(I(A, C), I(A, ('&', B, C)))),
      lambda A, B, C: I(A, ('|', A, B)), lambda A, B, C: I(B, ('|', A, B)),
      lambda A, B, C: I(I(B, A), I(I(C, A), I(('|', B, C), A))),
      lambda A, B, C: I(('~', A, B), I(A, B)), lambda A, B, C: I(('~', A, B), I(B, A)),
      lambda A, B, C: I(I(A, B), I(I(B, A), ('~', A, B)))]
V = [lambda A, B, C: I(I(A, B), I(('n', B), ('n', A))), lambda A, B, C: I(I(A, ('n', A)), ('n', A)),
     lambda A, B, C: I(A, ('n', ('n', A)))]
def sweep(schemas, P, trials, deadline):
    done = 0
    for _ in range(trials):
        if time.time() - t0 > deadline: break
        sb = [form(2, 'AB') for _ in range(3)]
        for s in schemas:
            f = s(*sb); ms = T(f, P)
            if len(ms) > 60 or max(len(str(m)) for m in ms) > 1500: continue
            if not all(provable(m) for m in ms): return done, f
            done += 1
    return done, None
d, bad = sweep(AX, ('A', 'B'), 300, 40)
J(bad is None and d > 200, "step 4: %d compound instances of the 13 axioms of I-IV, every member of the translation derivable from I" % d)
d, bad = sweep(V, ('A', 'B', 'z'), 300, 45)
J(bad is None and d > 50, "V1 and V2 (both forms), bar read as -> z: %d instances, all members derivable from I" % d)

# lemma (d), the one the proof leans on, with Z compound
done = 0; ok = True
while done < 150 and time.time() - t0 < 51:
    X, Y, Z = form(2, 'AB'), form(2, 'AB'), form(2, 'ABC'); P = ('A', 'B', 'C')
    pr = [I(X, Z), I(Y, Z), ('|', X, Y)]
    if max(len(str(m)) for q in pr + [Z] for m in T(q, P)) > 700 or len(T(Z, P)) > 30: continue
    ok &= have(pr, Z, P); done += 1
J(ok and done >= 30, "lemma 3(d): from X->Z, Y->Z, XvY the translation of Z follows from I, %d random compound triples" % done)

# control: the quantification over all of P is needed
P = ('A', 'B', 'C'); f = AX[9]('C', 'A', 'B')
own = lambda g: sorted({v for v in ('A', 'B', 'C') if v in str(g)})
J(all(provable(m) for m in T(f, P)) and not all(provable(m) for m in T(f, P, own)),
  "control: III3 translates correctly with p over all of P, and fails if p runs only over the variables of XvY")
v3 = T(I(('n', ('n', 'A')), 'A'), ('A', 'z'))
J(len(v3) == 1 and not provable(v3[0]) and not provable(I(I(I('A', 'B'), 'A'), 'A')), "control: translated V3 and Peirce's formula are not derivable from I")
bad = I(I('A', 'A'), I(I('A', 'A'), ('~', 'A', 'C')))
J(not provable(I('A', 'C')) and T(('~', 'A', 'C'), P)[0] == I('A', 'C'), "control: A->C (which A~C in r12 would give) is not derivable from I")
print("%d of %d pass, %.0f s" % (sum(res), len(res), time.time() - t0))
