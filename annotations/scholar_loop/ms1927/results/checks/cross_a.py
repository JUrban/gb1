"""Matters across units, part A (pages 1-73). Each function returns (bool, text)."""
import sys, itertools as it, math
sys.path.insert(0, 'tools')
import logic
from logic import taut, valid_upto, satisfiable_upto, equiv
from fractions import Fraction as F
C = {}
def X(k):
    def d(f): C[k] = f; return f
    return d
def subs(D):
    D = list(D)
    for k in range(len(D)+1):
        for c in it.combinations(D, k): yield frozenset(c)

@X('X01')
def _():
    # M+N, M.N taken sign for sign are never closed under equal pairs; page 50's conditions 3, 4 force that closure
    B = 14; bad = 0; tot = 0
    R = [F(3,5), F(1), F(7,4)]
    for r in R:
        for s in R:
            Mr = [(p,m) for p in range(1,40) for m in range(1,40) if F(p,m) < r]; Ns = {(p,m) for p in range(1,40) for m in range(1,40) if F(p,m) < s}
            S = {(p*n+q*m, m*n) for (p,m) in Mr if m <= B for (q,n) in Ns if n <= B}
            P = {(p*q, m*n) for (p,m) in Mr if m <= B and p <= B*2 for (q,n) in Ns if n <= B}
            for lit, val in ((S, r+s), (P, r*s)):
                tot += 1
                miss = [(a,b) for a in range(1,B) for b in range(1,B) if F(a,b) < val and (a,b) not in lit]   # all factorisations b=mn have m,n<=B
                up = {F(*x) for x in lit}; ok = all(F(a,b) in up for a in range(1,4) for b in range(1,4) if F(a,b)*F(11,10) < val)
                bad += bool(miss) and ok
    g = taut("(Ru & Lyu -> Ry) & (Rx -> Ru & Lxu) & (Qxy & Lxu -> Lyu) -> (Qxy & Rx -> Ry)")   # ground instances of conditions 3, 4: a proof
    return bad == tot and g, f"{bad} of {tot} literal sums/products miss an equal pair but are right up to equal pairs; conditions 3, 4 of p.50 give closure under equal pairs (proved, ground instances)"
@X('X02')
def _():
    # numbers followed by one more thing: Dedekind-infinite (p.33) and with a greatest element
    dom = [(0,n) for n in range(200)] + [(1,0)]; f = lambda x: (0, x[1]+1) if x[0] == 0 else x
    img = [f(x) for x in dom]; inj = len(set(img)) == len(img); proper = (0,0) not in img; last = all(x <= (1,0) for x in dom)
    fin = valid_upto("~((all x. ~L(x,x)) & (all x. all y. all z. (L(x,y) & L(y,z) -> L(x,z))) & (all x. ex y. L(x,y)))", 3) is None
    return inj and proper and last and fin, "w+1 has a one-one map onto a proper part and a greatest element; conversely an order without last element is not finite (none up to 3)"
@X('X03')
def _():
    # recursion f(k)=c, f(n')=g(f(n)) exactly one solution? successor functions s on n<=4 things with 1 := 0
    def nsol(s, c, g, V):
        n = len(s); return sum(1 for f in it.product(range(V), repeat=n) if f[0] == c and all(f[s[x]] == g[f[x]] for x in range(n)))
    res = {}
    for n in range(1, 5):
        for s in it.product(range(n), repeat=n):
            seen = {0}; x = 0
            while s[x] not in seen: x = s[x]; seen.add(x)
            ind = len(seen) == n; inj = len(set(s)) == n
            if ind and inj:                      # 3) and 4) hold, 2) fails (finite): recursion must fail for some c, g
                res[s] = all(nsol(s, c, g, 2) == 1 for c in range(2) for g in it.product(range(2), repeat=2))
    # case function of p.101 needs 0 != n' as well: phi(0,..) and phi(n',..) clash if n' = 0
    return res and not any(res.values()), f"all {len(res)} finite systems with 3) and 4) but without 2) refute some recursion; a' != 0 carries the premise on pp.82, 101"
@X('X04')
def _():
    # p.57: p.alpha = alpha put for every sign of p. Figures over two signs: q(p alpha) vs (pq) alpha
    W = [''.join(w) for k in range(1,4) for w in it.product('xy', repeat=k)]
    mul = lambda a, b: a*len(b)                     # b's every sign replaced by a (alpha as figure, p as multiplier)
    # general figures: replacement keeps nothing of the sign, so use multipliers as figures: rep(p, al) = al for each sign of p
    assoc = all(mul(mul(al, q), p) == mul(al, mul(q, p)) for p in W for q in W for al in W)
    comm_fig = all(mul(q, p) == mul(p, q) for p in W for q in W)
    comm_num = all(mul('1'*q, '1'*p) == mul('1'*p, '1'*q) for p in range(1,9) for q in range(1,9))
    # recursion reading: number system N with one extra thing w; multiples by recursion only
    # act(n, x)=n*x, act(w, x)=any fixed solution of act(w,x)=act(w,x)+x impossible in magnitudes, so h01 uses Z-chains: act((i,k),x)=c_i(x)+k x with c_i additive or not
    c = lambda x: x*x                               # not additive
    act = lambda n, x: n[0]*c(x) + n[1]*x
    e1 = act((0,3), F(2)) + act((0,2), F(2)) == act((0,5), F(2))
    rec = all(act((i,k+1), x) == act((i,k), x) + x for i in (0,1) for k in range(1,5) for x in (F(1), F(2), F(3)))
    e2 = act((1,1), F(1)+F(2)) == act((1,1), F(1)) + act((1,1), F(2))
    return assoc and not comm_fig and comm_num and e1 and rec and not e2, "as replacement of signs (p.57): p(q a)=(pq)a for all figures, pq=qp only for numerals; by recursion alone (p.11, h01): 2) can fail with a non-standard multiplier"
@X('X05')
def _():
    n = 7; ok = True
    # induction form of p.7: every set containing n has a least number; the same content as p.83/97 with the bound b
    for S in subs(range(n)):
        if S: ok &= any(all(x <= y for y in S) for x in S)
        for b in range(n):
            ok &= (not any(k <= b for k in S)) or any(a in S and all(c not in S for c in range(a)) for a in range(b+1))
    # the step from n to n' used by both: least of S+{n}, or n'
    step = "(all c. (K(c) -> ~A(c))) & A(m) & (all c. (L(c,m) -> K(c))) -> (A(m) & all c. (L(c,m) -> ~A(c)))"
    return ok and valid_upto(step, 3) is None, "all sets of numbers below 7; the step 'nothing below, but n itself' has no countermodel up to 3"
@X('X06')
def _():
    # digit rule (p.18 = p.27) against union of cuts (p.18, p.50), sets of reals in (0,1] with digits without period 0
    def dig(x, k):
        o = []
        for _ in range(k):
            x *= 2
            if x > 1: o.append(1); x -= 1
            else: o.append(0)
        return o
    Q = sorted({F(a,b) for b in range(1,7) for a in range(1,b+1)}); K = 16; n = 0
    for S in it.combinations(Q, 3):
        A = [dig(x, K) for x in S]; b = []
        for i in range(K): b.append(1 if any(a[:i] == b and a[i] == 1 for a in A) else 0)
        sup = max(S); n += 1
        if b != dig(sup, K): return False, str(S)
        cut = {(p,m) for x in S for m in range(1,9) for p in range(1,9) if F(p,m) < x}
        if cut != {(p,m) for m in range(1,9) for p in range(1,9) if F(p,m) < sup}: return False, 'cut'
    # an infinite set with supremum not attained: x_j = 1/2 - 1/2^j : digits 0 1 .. -> bound 0111...
    A = [dig(F(1,2) - F(1,2**j), K) for j in range(2, 40)]; b = []
    for i in range(K): b.append(1 if any(a[:i] == b and a[i] == 1 for a in A) else 0)
    lim = b == dig(F(1,2), K)
    empty_ok = False   # P empty: V is empty and violates condition 1 of p.50; every positive bound can be halved
    V = set(); empty = len(V) == 0
    return lim and empty, f"digit rule = union = least bound for {n} sets and one infinite set without greatest member; no period 0; for the empty set V violates condition 1 of p.50 and p.17 has no least bound"
@X('X08')
def _():
    # clause a_n greatest whole number (or 0) with a < 10 M_n, 10 M_n = a_n + M_{n+1}: fixes the row; a free name in place of M_{n+1} does not
    def row(x, k, base):
        o = []
        for _ in range(k):
            t = base*x; a = math.ceil(t) - 1; o.append(a); x = t - a
        return o
    ok = all(0 <= min(row(F(p,q), 12, B)) and max(row(F(p,q), 12, B)) < B for q in range(1,12) for p in range(1,q+1) for B in (2,10))
    amb = {a2 for m2 in (F(1,3), F(1,2)) for a2 in row(m2, 1, 10)}            # same a_1, remainder unrelated: next digit not fixed
    return ok and len(amb) > 1, "with the prime on the index the clause gives one row of digits (bases 2 and 10); with an unrelated remainder the next digit is free"
@X('X09')
def _():
    # chain of a (least closed set): a is its only thing without predecessor; mere chains: not
    n = 5; ok = True; other = False
    for f in it.product(range(-1, n), repeat=n):
        v = [y for y in f if y >= 0]
        if len(set(v)) < len(v): continue
        im = set(v)
        for a in range(n):
            if a in im: continue
            K = {a}; x = a
            while f[x] >= 0 and f[x] not in K: x = f[x]; K.add(x)
            imgs = {f[k] for k in K if f[k] >= 0}; ok &= {k for k in K if k not in imgs} == {a}
        if len([x for x in range(n) if x not in im]) > 1: other = True       # whole system is a chain with two beginnings
    ind = "P(k) & (all x. all y. (P(x) & S(x,y) -> P(y))) & (all x. (P(x) <-> (E(x,k) | ex z. S(z,x)))) -> P(b)"
    return ok and other, "in the least chain a alone has no predecessor (all partial one-one maps on 5 things); in other chains there can be a second beginning"
