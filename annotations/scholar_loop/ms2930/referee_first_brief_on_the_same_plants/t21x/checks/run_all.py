"""Referee's checks.  Own code (sets as bit masks); only J10 touches the first reader's code, to test its SAT search.
A relation Y on 0..m-1 is given by its predecessor sets P[u] = {x : Y(x,u)}."""
import itertools, os, random, sys
random.seed(7)
n = 0; bad = 0
def J(ok, text):
    global n, bad
    n += 1; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

def members(s): return [i for i in range(s.bit_length()) if s >> i & 1]
def Wcols(m, P=()):
    """all P with W: any two members of P[u] have the same predecessors (backtracking on the columns)"""
    k = len(P)
    if k == m: yield P; return
    for s in range(1 << m):
        Q = P + (s,)
        if all(len({Q[x] for x in members(q) if x <= k}) <= 1 for q in Q): yield from Wcols(m, Q)
def W_plain(m, P):
    r = range(m); Y = lambda a, b: P[b] >> a & 1
    return all(Y(v, y) for x in r for y in r for u in r if Y(x, u) and Y(y, u) for v in r if Y(v, x))
def rows(m, P): return [sum((P[u] >> x & 1) << u for u in range(m)) for x in range(m)]
def image(R, s):
    o = 0
    for i in members(s): o |= R[i]
    return o
def build(m, P):
    """K and N literally as intersections over all closed sets Z"""
    r = range(m); full = (1 << m) - 1; R = rows(m, P)
    JR = [0] * m
    for x in r:
        for w in r:
            if P[w] == P[x]: JR[x] |= R[w]
    closed = [Z for Z in range(1 << m) if not image(JR, Z) & ~Z]
    def least(s):
        o = full
        for Z in closed:
            if not s & ~Z: o &= Z
        return o
    E = sum(1 << x for x in r if not P[x]); K = [least(JR[x]) for x in r]; N = least(E)
    return R, JR, E, K, N
def order(m, K, N): return [K[x] if N >> x & 1 else N for x in range(m)]
def irr(R): return not any(R[x] >> x & 1 for x in range(len(R)))
def tra(R): return not any(image(R, R[x]) & ~R[x] for x in range(len(R)))

# 1-4: statement and lemmas of section 2 on every relation with W on 1..5 things
cnt = []; o_ok = l_ok = d_ok = f_ok = True
for m in range(1, 6):
    c = 0
    for P in Wcols(m):
        c += 1; R, JR, E, K, N = build(m, P); L = order(m, K, N); r = range(m)
        o_ok &= irr(L) and tra(L) and not any(N >> x & 1 and R[x] & ~L[x] for x in r) and (not N or all(L[x] for x in r if not N >> x & 1))
        eq = lambda a, b: P[a] == P[b]
        l_ok &= all(eq(x, y) for u in r for x in r for y in r if JR[x] >> u & 1 and JR[y] >> u & 1)
        l_ok &= all(any(JR[w] >> v & 1 and (eq(w, x) or K[x] >> w & 1) for w in r) for x in r for v in members(K[x]))
        l_ok &= not any(K[x] & E for x in r) and not any(K[u] >> u & 1 and not K[x] >> x & 1 for x in r for u in members(JR[x]))
        lev, seen = E, 0
        for _ in range(m + 2): d_ok &= not lev & seen; seen |= lev; lev = image(JR, lev)
        f_ok &= not (E and all(R))
    cnt.append(c)
plain = [sum(W_plain(m, P) for P in itertools.product(range(1 << m), repeat=m)) for m in (1, 2, 3)]
J(o_ok and plain == cnt[:3], f"all relations with W on 1-5 things {cnt}: the order of section 2 is irreflexive, transitive, contains Y on N, and gives each thing outside N a later one")
J(l_ok, "on the same relations: J(x,u)&J(y,u)->x==y; last member of a chain; no chain meets E; K(u,u)&J(x,u)->K(x,x)")
J(d_ok, "on the same relations: the levels L0=E, L(n+1)=J-successors of Ln are pairwise disjoint")
J(f_ok, "none of these relations is total with a thing without predecessor (D2W has no model with 1-5 things)")

# 5: the reason answer.md gives for the disjoint levels does not suffice without W
M = 12; ed = {(0, 1), (0, 2), (1, 2)} | {(i, i + 1) for i in range(2, M - 1)}
P = tuple(sum(1 << a for a, b in ed if b == u) for u in range(M)); R, JR, E, K, N = build(M, P)
L1 = image(JR, E); L2 = image(JR, L1)
J(not any(K[x] >> x & 1 for x in range(M)) and N == (1 << M) - 1 and L1 & L2 == 1 << 2 and not W_plain(M, P),
  "e->x, e->y, x->y, y->y1->...: never K(x,x) on N, yet y lies in L1 and L2 (W fails): 'never K(x,x)' alone does not give disjoint levels")

# 6: D1 has no finite model, D2 -> W, transitivity in place of W has models
def rel(m): return (list(R) for R in itertools.product(range(1 << m), repeat=m))
d1 = 0; tm = []; dw = True
for m in (1, 2, 3, 4):
    c = 0
    for R in rel(m):
        if all(R):
            t = tra(R)
            if t:
                d1 += irr(R); v = 0
                for x in R: v |= x
                c += v != (1 << m) - 1
        if m < 4 and all(not a & b for a, b in itertools.combinations(R, 2)):
            dw &= W_plain(m, [sum((R[x] >> u & 1) << x for x in range(m)) for u in range(m)])
    tm.append(c)
J(d1 == 0 and dw and tm == [0, 2, 33, 804], f"no D1 model with 1-4 things; Umkeind gives W (1-3 things); models with transitivity in place of W: {tm}")

# 7: atoms with equality only, 0-3 fixed atoms, 3 atoms outside, every symmetric relation
hit = tot = 0
for k in (0, 1, 2, 3):
    out = ((1 << 3) - 1) << k
    for FF in itertools.product(range(1 << k), repeat=k):
        for fo in range(1 << k):
            for of in range(1 << k):
                for diag, off in itertools.product((0, 1), repeat=2):
                    tot += 1
                    R = [FF[i] | (out if fo >> i & 1 else 0) for i in range(k)]
                    R += [of | (out & ~(1 << k + j) if off else 0) | (diag << k + j) for j in range(3)]
                    hit += all(R) and irr(R) and tra(R)
J(hit == 0, f"atoms with equality, 0-3 fixed atoms: none of {tot} symmetric relations satisfies D1")

# 8: densely ordered atoms, 1 fixed atom all relations, 2 fixed atoms a random sample
def dense(k, bits, idx, pts):
    return [sum((bits >> idx[(tp(a), tp(b), (a[0] > b[0]) - (a[0] < b[0]))] & 1) << j for j, b in enumerate(pts)) for a in pts]
def tp(a): return a[1]
def setup(k):
    pts = []; c = 0
    for i in range(k + 1):
        for _ in range(5): pts.append((c, 2 * i)); c += 1
        if i < k: pts.append((c, 2 * i + 1)); c += 1
    ts = sorted({(tp(a), tp(b), (a[0] > b[0]) - (a[0] < b[0])) for a in pts for b in pts})
    mid = [j for j, a in enumerate(pts) if a[1] % 2 or j % 6 == 2]
    return pts, {t: i for i, t in enumerate(ts)}, mid
def W_rows(R):
    m = len(R); P = [sum((R[x] >> u & 1) << x for x in range(m)) for u in range(m)]
    return P, all(len({P[x] for x in members(q)}) <= 1 for q in P)
d1c = d2w = 0; tots = []
for k, sample in ((0, None), (1, None), (2, 20000)):
    pts, idx, mid = setup(k); t = 0
    for bits in (range(1 << len(idx)) if sample is None else (random.getrandbits(len(idx)) & random.getrandbits(len(idx)) for _ in range(sample))):
        R = dense(k, bits, idx, pts); t += 1
        if not all(R[i] for i in mid): continue
        d1c += irr(R) and tra(R)
        P, w = W_rows(R); d2w += w and not all(P[i] for i in mid)
    tots.append(t)
J(d1c > 0 and d2w == 0, f"dense order: of {tots} symmetric relations with 0, 1, 2 fixed atoms (the last a random sample) {d1c} satisfy D1, none D2W")

# 9: pairs of atoms, first pair fixed, every symmetric relation on 3 pairs (many-valued ones too)
sw = [(0, 1, 3, 2, 4, 5), (0, 1, 2, 3, 5, 4)]; orb = {}
for a in range(6):
    for b in range(6):
        if (a, b) not in orb:
            cl = {(a, b)}
            for _ in range(2): cl |= {(s[x], s[y]) for s in sw for x, y in cl}
            i = len(set(orb.values()))
            for c in cl: orb[c] = i
num = len(set(orb.values())); part = [[0] * 6 for _ in range(num)]
for (a, b), i in orb.items(): part[i][a] |= 1 << b
inj = nonv = 0
def rec(i, R):
    """injective relations only: a value may have one argument"""
    global inj, nonv
    if i == num:
        if all(R):
            inj += 1; v = 0
            for x in R: v |= x
            nonv += v != 63
        return
    rec(i + 1, R)
    S = [a | b for a, b in zip(R, part[i])]
    if all(not a & b for a, b in itertools.combinations(S, 2)): rec(i + 1, S)
rec(0, [0] * 6)
pr = [3 << 2 * (x // 2) + 2 for x in range(10)]           # each member of a pair joined to both of the next one
P, w = W_rows(pr)
J(inj > 0 and nonv == 0 and w and P[0] == 0 and all(pr), f"pairs of atoms: all {inj} total one-one symmetric relations on 3 pairs (first pair fixed) have every thing as value; joining to the next pair gives W and a first thing")

# 10: the first reader's search for a truth assignment against trying all assignments
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proof", "checks"))
from herbrand import sat
agree = uns = 0; T = 3000
for _ in range(T):
    v = random.randint(3, 7); cl = [frozenset(random.choice((1, -1)) * x for x in random.sample(range(1, v + 1), random.randint(1, 3))) for _ in range(random.randint(v, 5 * v))]
    cl = list(set(cl))
    br = any(all(any((a >> abs(l) - 1 & 1) == (l > 0) for l in c) for c in cl) for a in range(1 << v))
    agree += sat(cl) == br; uns += not br
J(agree == T and 0 < uns < T, f"the search behind the first reader's 27+3 derivation steps agrees with trying all assignments on {agree} of {T} random clause sets ({uns} unsatisfiable)")
print(f"{n - bad} of {n} pass")
