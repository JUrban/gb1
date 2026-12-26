import sys, time, random
sys.path.insert(0, 'checks')
from itertools import product, combinations
import fol, derive
from derive import *
S = lambda *x: frozenset(x)
out = []
def say(ok, text): out.append(ok); print(f"K{len(out):02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)
def part(K, f, text, need):
    a = len(K.log); f(K); new = K.log[a:]; bad = [n for n, r, _ in new if r is None]
    say(not bad and need <= {n for n, r, _ in new}, f"{text}: {len(new)} lines, {sum(r or 0 for _, r, _ in new)} instances" + (f"; NOT PROVED {bad}" if bad else ''))

# ---- the prover itself
def soundness():
    """random clause sets that are true in a structure with free pairs must never be called contradictory"""
    rnd = random.Random(1); C = list('abcd')
    for _ in range(1500):
        val = {c: rnd.choice([0, 1, (0, 0), (0, 1), (1, 0)]) for c in C}; tab = {}
        def ev(t): return val[t] if isinstance(t, str) else (ev(t[1]), ev(t[2]))
        def term(): return rnd.choice(C) if rnd.random() < .6 else pr(rnd.choice(C), rnd.choice(C))
        cl = {}
        for _ in range(14):
            c = set()
            while len(c) < 2:
                a = rnd.choice([eq(term(), term()), E(term(), term()), A(term())])
                v = ev(a[1]) == ev(a[2]) if a[0] == '=' else tab.setdefault((a[0],) + tuple(ev(t) for t in a[1:]), rnd.random() < .5)
                c.add((v if not c else rnd.random() < .5, a))
            c = [fol.norm(l) for l in c]
            if True in c: continue
            cl[tuple(sorted((l for l in c if l is not False), key=repr))] = 1
        if fol.sat(list(cl), 10**5) is None: return False
    return True
say(soundness(), "prover: 1500 random clause sets with a known model, none called contradictory")
K = Kit()
part(K, basics, "members of product, diagonal, epsilon-class, converse, V (axioms III 3)-6))", {'V'})
part(K, separation, "IV 1) derived from IV 2) with second members sets, I 1), III 1)-6), II", {'S12'})
part(K, literal, "IV 2) word for word gives A((0,0)), against pairs being no sets", {'X3'})
part(K, supplement, "supplement 1): the pair-set determines x, y; then IV 2) as worded is the repaired one", {'Y2', 'Y3'})
part(K, simplify, "p.112 r06-r10: union, range, both parts of 7) and of 8), in every model", {'union', 'range', '7) (y,z)', '7) (x,z)', '8) (x,z)', '8) (y,z)'})
say(K.L['S12'][1] == imp(ex('x', an(A('x'), al('y', imp(H('y', 'm'), E('y', 'x'))))), ex('b', an(A('b'), al('y', iff(H('y', 'm'), E('y', 'b')))))),
    "the last line is r09-r10 sign for sign (bound x of r10 written b)")

# ---- one common model: hereditarily finite sets, pairs {{x},{0,{y}}}, classes = finite collections
O = S(); one = S(O); PC = {}; UN = {}
def P(x, y):
    if (x, y) not in PC: PC[x, y] = q = S(S(x), S(O, S(y))); assert UN.setdefault(q, (x, y)) == (x, y)
    return PC[x, y]
d_dom = lambda M: S(*(UN[u][0] for u in M)); d_conv = lambda M: S(*(P(*UN[u][::-1]) for u in M))
d_prod = lambda M, N: S(*(P(x, y) for x in M for y in N))
def d_al(M):
    r = []
    for u in M: p, z = UN[u]; x, y = UN[p]; r.append(P(x, P(y, z)))
    return S(*r)
d_rho = lambda M: d_conv(d_al(M))
sub_ = lambda X: [S(*c) for k in range(len(X) + 1) for c in combinations(sorted(X, key=repr), k)]
B = [O, one]; P2 = [P(x, y) for x in B for y in B]; T3 = [P(P(x, y), z) for x in B for y in B for z in B]
Vf = S(*B, *P2, *T3); DI = S(*(P(x, x) for x in Vf))
Vd = d_dom(DI)
cl2 = sub_(S(*B, *P2))
say(Vd == Vf and all(m | n == Vd - ((Vd - m) & (Vd - n)) for m in cl2 for n in cl2), f"common model ({len(Vf)} things): union, all {len(cl2)**2} pairs of classes of 6 things")
say(all(d_dom(d_conv(R)) == S(*(UN[u][1] for u in R)) for R in sub_(S(*P2)) + sub_(S(*T3))), "common model: range, 16 + 256 classes of pairs")
g7 = g8 = True; n8 = 0; cyl = []
for m in sub_(S(*P2)): cyl.append((m, d_rho(d_prod(d_conv(m), Vd)), d_rho(d_rho(d_prod(m, Vd)))))
xyz = {u: (*UN[UN[u][0]], UN[u][1]) for u in T3}
for R in sub_(S(*T3)):
    r1 = d_rho(R); t = [xyz[u] for u in R]
    g7 &= d_dom(r1) == S(*(P(y, z) for x, y, z in t)) and d_conv(d_dom(d_rho(r1))) == S(*(P(x, z) for x, y, z in t))
    for m, c1, c2 in cyl:
        n8 += 1
        g8 &= R & c1 == S(*(u for u in R if P(xyz[u][0], xyz[u][2]) in m)) and R & c2 == S(*(u for u in R if P(xyz[u][1], xyz[u][2]) in m))
say(g7, "common model: 7), all 256 classes of triples"); say(g8, f"common model: 8), all {n8} pairs (R, m), both parts")
L = [O]
for _ in range(3): L = sub_(S(*L))
things = sorted(L, key=lambda x: (len(repr(x)), repr(x)))[:8]; n = 0; good = True
for a in sub_(S(*things)):
    V2 = S(*L); eps = S(*(P(x, a) for x in V2 if x in a))
    st = d_dom(eps & d_prod(V2, S(a)))
    good &= st == a
    for m in sub_(a):
        n += 1
        if not m: continue
        for c in list(m)[:1]:
            R = (S(*(P(x, x) for x in V2)) & d_prod(m, m)) | d_prod(st - m, S(c))
            good &= d_dom(R) == a and len(R) == len(a) and S(*(UN[u][1] for u in R)) == m
say(good, f"the class R of the derivation, all {n} pairs m in a over 8 sets: domain a, single-valued, range m")
# ---- 0 is needed: one set q with q e q (no 0): replacement holds, separation fails for the empty class
q = 'q'; el = {q: S(q)}; IV = lambda rng_: any(el[b] == rng_ for b in el)
Rs = [S((x, y)) for x in el for y in el]
say(all(IV(S(*(y for _, y in R))) for R in Rs) and not IV(S()), "without I 1): in the model with the one set q = {q} IV 2) holds and IV 1) fails for the empty class")
print(f"{sum(out)} of {len(out)} pass")
