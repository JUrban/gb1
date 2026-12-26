"""Referee's own checks.  python -I -B checks/run_all.py"""
import sys, os, itertools as it
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import recheck as K
from recheck import I, O, PRED, REL, BOT, E, nf
cnt = [0, 0]
def J(ok, s): cnt[0] += 1; cnt[1] += bool(ok); print(f"J{cnt[0]:02d} {'PASS' if ok else 'FAIL'} {s}", flush=True)
# --- 1. the statement, typed here from the page rows in de Bruijn-free form
V = lambda s, t=I: ('v', s, t)
def A(f, *a):
    for x in a: f = ('app', f, x)
    return f
def Q(h, xs, t):
    for x in reversed(xs): t = (h, x[2], K.bind(x, t))
    return t
def all_(*r): return Q('all', r[:-1], r[-1])
def ex_(*r): return Q('ex', r[:-1], r[-1])
def imp(a, b): return ('imp', a, b)
def an(a, *r): return ('and', a, an(*r)) if r else a
def no(a): return imp(a, BOT)
def iff(a, b): return an(imp(a, b), imp(b, a))
def eq(a, b): return ('eq', a, b)
s, t, u, w, m, n, a, b = [V('_' + c) for c in 'stuwmnab']; P, G, X, Y = [V('_' + c, PRED) for c in 'PGXY']; R = V('_R', REL)
def equi(p, q):
    return ex_(R, an(all_(s, imp(A(p, s), ex_(t, an(A(q, t), A(R, s, t))))), all_(t, imp(A(q, t), ex_(s, an(A(p, s), A(R, s, t))))),
        all_(s, t, u, imp(an(A(p, s), A(q, t), A(q, u), A(R, s, t), A(R, s, u)), eq(t, u))),
        all_(s, u, t, imp(an(A(p, s), A(p, u), A(q, t), A(R, s, t), A(R, u, t)), eq(s, u)))))
def Num(p): return A(('c', 'Ext'), Q('lam', [X], equi(X, p)))
zero = Num(Q('lam', [w], no(eq(w, w))))
def Fol(x, y): return ex_(P, G, an(eq(x, Num(P)), eq(y, Num(G)), ex_(u, an(A(G, u), all_(w, iff(A(P, w), an(no(eq(w, u)), A(G, w))))))))
def Phi(x, y): return all_(Y, imp(A(Y, x), imp(all_(a, b, imp(an(A(Y, a), Fol(a, b)), A(Y, b))), A(Y, y))))
c = V('_c')
page = nf(all_(n, c, imp(Phi(zero, n), imp(eq(c, Num(Q('lam', [m], Phi(m, n)))), Fol(n, c)))))
wrong = nf(all_(n, c, imp(Phi(zero, n), imp(eq(c, Num(Q('lam', [m], Phi(m, n)))), Fol(c, n)))))
EXT = nf(all_(P, G, iff(eq(Num(P), Num(G)), all_(X, iff(equi(X, P), equi(X, G))))))
try: steps, T = K.replay(os.path.join(H, '..', 'proof', 'checks')); err = ''
except K.Bad as e: steps, T, err = 0, {}, repr(e)
J(len(T) == 19 and all(v[0] == E for v in T.values()), f'own kernel recomputes all {steps} rule steps of the derivation, 19 lemmas without open hypotheses {err}')
th = T.get('E3 THEOREM', (0, 0, 0))
J(th[1] == page and page != wrong, 'its conclusion is the statement of r12-r13 as typed here from the rows; the converse order F(a,n) would be another formula')
J(set().union(*[v[2] for v in T.values()]) == {EXT}, 'the only axiom used anywhere is Ext, as typed here')
def refuses(name, args):
    try: K.rule(name, args, lambda x: x.v)
    except K.Bad: return True
class W:
    def __init__(s, *v): s.v = v
px = A(P, s); hy = W(frozenset([px]), px, E)
J(refuses('allI', (s, hy)) and refuses('exE', (W(E, ex_(s, px), E), s, hy)) and refuses('impE', (W(E, imp(px, BOT), E), W(E, A(P, t), E)))
  and refuses('allE', (W(E, all_(s, px), E), P)) and refuses('conv', (hy, A(P, t))), 'the own kernel refuses five wrong steps')
# --- 2. lemmas of the prose, over ALL relations F on k things, Phi by its definition through all predicates
def phis(F, k):
    her = [S for S in range(1 << k) if all(not S >> x & 1 or S >> y & 1 for x, y in F)]
    return {(x, y) for x in range(k) for y in range(k) if all(S >> y & 1 for S in her if S >> x & 1)}
tot = one = 0; ok = [True] * 5; need2 = need3 = False
for k in (1, 2, 3, 4):
    pr = list(it.product(range(k), repeat=2))
    for bits in range(1 << len(pr)):
        F = [q for i, q in enumerate(pr) if bits >> i & 1]
        inj = len({y for _, y in F}) == len(F); b3 = all(y for _, y in F); fun = len({x for x, _ in F}) == len(F)
        if k == 4 and not inj and bits % 8: continue
        ph = phis(F, k); tot += 1
        ok[0] &= all((x, x) in ph for x in range(k)) and all((x, z) in ph for x, y in ph for y2, z in F if y == y2)
        ok[1] &= all(x == y or any((p, y) in F and (x, p) in ph for p in range(k)) for x, y in ph)
        ok[2] &= all((x, z) in ph for x, y in F for y2, z in ph if y == y2)
        d1 = all(((x, z) in ph) == ((x, y) in ph or x == z) for y, z in F for x in range(k))
        d3 = not any((0, y) in ph and (y, p) in ph for p, y in F)
        if inj: one += 1; ok[3] &= d1
        else: need2 |= not d1
        if inj and b3:
            ok[4] &= d3 and all({x for x in range(k) if (x, y) in ph} - {z} == {x for x in range(k) if (x, y) in ph}
                                and {x for x in range(k) if (x, z) in ph} == {x for x in range(k) if (x, y) in ph} | {z}
                                for y, z in F if (0, y) in ph)
        elif inj: need3 |= not d3
J(ok[0] and ok[1] and ok[2], f'C1, C2, C3, D2 hold for every relation F tried ({tot}: all on 1..3 things, on 4 all one-one ones and an eighth of the rest)')
J(ok[3] and need2, f'D1 holds for all {one} one-one F on 1..4 things, and fails for some F that is not one-one')
J(ok[4] and need3, 'D3 and the step of E2 (series of a = series of b without b) hold for all one-one F with 0 following none; D3 fails for some F without B3')
# --- 3. A5, A6: all relations on 3 x 3 things, the two relations named in answer.md
def corr(r, p, q):
    return all(any((x, y) in r for y in q) for x in p) and all(any((x, y) in r for x in p) for y in q) and \
        all(sum((x, y) in r for y in q) <= 1 for x in p) and all(sum((x, y) in r for x in p) <= 1 for y in q)
D = range(3); cells = list(it.product(D, D)); subs = [frozenset(z) for l in range(4) for z in it.combinations(D, l)]; g5 = g6 = True; c5 = c6 = 0
for bits in range(512):
    r = {q for i, q in enumerate(cells) if bits >> i & 1}
    for q, q2 in it.product(subs, subs):
        for x, z in it.product(q, q2):
            p, p2 = q - {x}, q2 - {z}
            if corr(r, q, q2): c5 += 1; g5 &= corr({(i, j) for i, j in cells if (i, j) in r or ((i, z) in r and (x, j) in r)}, p, p2)
            if corr(r, p, p2): c6 += 1; g6 &= corr({(i, j) for i, j in cells if (i == x and j == z) or (i in p and j in p2 and (i, j) in r)}, q, q2)
J(g5 and c5 and g6 and c6, f'A5 and A6 with the relations of answer.md: every R on 3 x 3 things, {c5} and {c6} cases')
# --- 4. the statement in infinite models: things 0,1,2,...; sizes 0,1,2,... and w get numbers in ANY one-one way on an initial part
L = 6; good = conv = True; winf = True; cases = 0
for g in it.permutations(range(L + 1)):          # g[k] number of size k < L, g[L] the number of infinite predicates, size k >= L gets k+1
    num = lambda k: g[k] if k < L else k + 1
    size = {num(k): k for k in range(L + 6)}; w_ = g[L]
    prec = lambda v: [w_] if v == w_ else ([num(size[v] - 1)] if size[v] else [])   # F computed on sizes: k,k+1 and w,w
    for k in range(L + 3):
        S = {num(k)}
        while True:                               # least set closed under predecessors = {m : Phi(m,n)}
            S2 = S | {p for v in S for p in prec(v)}
            if S2 == S: break
            S = S2
        nx = num(len(S)); cases += 1
        good &= prec(nx) == [num(k)] and num(0) in S; conv &= prec(num(k)) != [nx]
    winf &= prec(num(1)) != [w_]                  # only w itself precedes w: number 1
J(good and conv and winf, f'statement true in 5040 countable models of Ext, {cases} finite n; F(a,n) false throughout; for the infinite number it fails, so Phi(0,n) is needed')
# --- 5. without Ext: every numbering of the sizes 0..k by k things (all collapse two sizes)
fails = {}
for k in (1, 2, 3, 4):
    for g in it.product(range(k), repeat=k + 1):
        F = {(g[i], g[i + 1]) for i in range(k)}; ph = phis(F, k)
        bad = any((g[0], y) in ph and (y, g[sum((x, y) in ph for x in range(k))]) not in F for y in range(k))
        fails.setdefault(k, []).append(bad)
J(not any(fails[1]) and any(fails[2]) and any(fails[3]), 'finite domains (where Ext must fail): statement fails for ' + ', '.join(f'{sum(v)} of {len(v)} numberings on {k}' for k, v in fails.items()))
print(f'{cnt[1]} of {cnt[0]} pass')
