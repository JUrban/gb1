"""Referee's own checks (no code of the first reader is used).  Relations are lists of row bit masks or sets of pairs."""
import itertools
n = [0]
def J(ok, text):
    n[0] += 1; print(f"J{n[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

def allrel(m):
    for rows in itertools.product(range(1 << m), repeat=m): yield rows
def pred(Y): return [sum(1 << x for x in range(len(Y)) if Y[x] >> u & 1) for u in range(len(Y))]
def inj(Y): return all(p & (p - 1) == 0 for p in pred(Y))            # one x for each u
def fun(Y): return all(r & (r - 1) == 0 for r in Y)
def W(Y):                                                            # literally the clause of 120 r14-r15, 124 r17
    m = len(Y); R = range(m); h = lambda a, b: Y[a] >> b & 1
    return all(h(v, y) for x in R for y in R for u in R if h(x, u) and h(y, u) for v in R if h(v, x))
def irr(Y): return not any(Y[x] >> x & 1 for x in range(len(Y)))
def tra(Y):
    return all(Y[y] & ~Y[x] == 0 for x in range(len(Y)) for y in range(len(Y)) if Y[x] >> y & 1)
def tot(Y): return all(Y)
def non(Y): return any(p == 0 for p in pred(Y))
def build(Y):
    """N, K, J, classes, order of section 2, from the definitions"""
    m = len(Y); P = pred(Y); R = range(m)
    Q = [sum(1 << y for y in R if P[x] == P[y]) for x in R]
    Jr = [0] * m
    for x in R:
        for w in R:
            if Q[x] >> w & 1: Jr[x] |= Y[w]
    def close(s):
        while True:
            t = s
            for p in R:
                if s >> p & 1: t |= Jr[p]
            if t == s: return s
            s = t
    K = [close(Jr[x]) for x in R]; E = sum(1 << x for x in R if P[x] == 0); N = close(E)
    L = [K[x] if N >> x & 1 else N for x in R]
    return E, N, Q, Jr, K, L

# 1-3: the statement on all small relations
rel = [Y for m in (1, 2, 3) for Y in allrel(m)]
rel4 = [Y for Y in allrel(4)]
wr = [Y for Y in rel + rel4 if W(Y)]
iset = [Y for Y in rel + rel4 if inj(Y)]
J(all(W(Y) for Y in iset) and len(wr) > len(iset), f"D2->D2W: W holds for all {len(iset)} relations on 1-4 things with one x for each u; {len(wr)} have W")
fin = [Y for Y in rel + rel4 if tot(Y) and ((irr(Y) and tra(Y)) or (non(Y) and (W(Y) or inj(Y))))]
J(not fin, "none of D1, D2, D2W has a model with 1-4 things (all 66066 relations)")
bad = 0
for Y in wr:
    E, N, Q, Jr, K, L = build(Y); m = len(Y); R = range(m); h = lambda A, a, b: A[a] >> b & 1
    ok = irr(L) and tra(L) and tra(K) and all(Y[x] & ~Jr[x] == 0 for x in R)
    ok &= all(Jr[x] == Jr[y] and pred(Jr)[x] == pred(Jr)[y] for x in R for y in R if h(Q, x, y))
    ok &= all(h(Q, x, y) for x in R for y in R for u in R if h(Jr, x, u) and h(Jr, y, u))
    ok &= all(any(h(Jr, w, v) and (h(Q, w, x) or h(K, x, w)) for w in R) for x in R for v in R if h(K, x, v))
    ok &= not any(N >> x & 1 and h(K, x, x) for x in R)
    ok &= all(Y[x] & ~L[x] == 0 for x in R if N >> x & 1)
    bad += not ok
J(bad == 0, "steps 2.1-2.6 hold for every relation with W on 1-4 things")

# 4-6: step 2.5 from exactly what it cites (K, J, = as arbitrary relations with only the cited properties)
def eqrels(m):
    for f in itertools.product(range(m), repeat=m):
        if all(f[i] <= i and f[f[i]] == f[i] for i in range(m)): yield [sum(1 << j for j in range(m) if f[i] == f[j]) for i in range(m)]
def step5(m, need2=True, needtr=True):
    seen = 0; R = range(m); Ks = [K for K in allrel(m) if not needtr or tra(K)]
    for Q in eqrels(m):
        for Jr in allrel(m):
            PJ = pred(Jr)
            if need2 and not (all(Jr[x] == Jr[y] and PJ[x] == PJ[y] for x in R for y in R if Q[x] >> y & 1)
                    and all(Q[x] >> y & 1 for u in R for x in R for y in R if PJ[u] >> x & 1 and PJ[u] >> y & 1)): continue
            for K in Ks:
                if any(Jr[x] & ~K[x] for x in R): continue
                if any(K[x] >> v & 1 and not PJ[v] & (Q[x] | K[x]) for x in R for v in R): continue
                seen += 1
                for x in R:
                    if not K[x] >> x & 1 and any(Jr[x] >> u & 1 and K[u] >> u & 1 for u in R): return seen, (Q, Jr, K)
    return seen, None
a, b = step5(2), step5(3)
J(a[1] is None and b[1] is None, f"step 2.5 from lines 2 and 3 alone: no counter-situation with 2 or 3 things ({a[0]}+{b[0]} situations)")
J(step5(2, need2=False)[1] is not None or step5(3, need2=False)[1] is not None, "control: without line 2 (that is, without W) step 2.5 fails")
# step 2.6, transitivity: N closed under K is named; K transitive (line 3) is needed as well
def step6(m, needtr):
    for K in allrel(m):
        if needtr and not tra(K): continue
        for N in range(1 << m):
            if any(N >> x & 1 and K[x] & ~N for x in range(m)): continue
            if not tra([K[x] if N >> x & 1 else N for x in range(m)]): return False
    return True
J(step6(3, True) and step6(4, True) and not step6(3, False), "step 2.6: < is transitive from N closed under K and K transitive (line 3); without the latter it can fail")

# 7: the levels of section 5 are pairwise disjoint
ok = True
for Y in wr:
    E, N, Q, Jr, K, L = build(Y); lev = E; union = 0; steps = 0
    while lev and steps < 9:
        ok &= not lev & union; union |= lev; steps += 1
        lev = sum({1 << u for x in range(len(Y)) if lev >> x & 1 for u in range(len(Y)) if Jr[x] >> u & 1})
    ok &= steps <= len(Y) and union == N
J(ok, "section 5, second model: the levels L0, L1, ... are pairwise disjoint and exhaust N, for every relation with W on 1-4 things")

# 8: infinite models of D2W built from blocks, cut to a window; pieces off the chain included
import random
random.seed(5); good = 0; TR = 200
for _ in range(TR):
    pts = []; Yp = set(); levels = 7; blocks = [[(0, i, j) for j in range(random.randint(1, 3))] for i in range(levels)]
    for i in range(levels - 1): Yp |= {(a, b) for a in blocks[i] for b in blocks[i + 1]}
    pts = [p for b in blocks for p in b]
    for c in range(1, 1 + random.randint(0, 2)):                       # block cycles outside the chain
        ln = random.randint(1, 3); bl = [[(c, i, j) for j in range(random.randint(1, 2))] for i in range(ln)]
        for i in range(ln): Yp |= {(a, b) for a in bl[i] for b in bl[(i + 1) % ln]}
        pts += [p for b in bl for p in b]
    ix = {p: i for i, p in enumerate(pts)}; Y = [0] * len(pts)
    for a, b in Yp: Y[ix[a]] |= 1 << ix[b]
    E, N, Q, Jr, K, L = build(Y)
    good += W(Y) and irr(L) and tra(L) and all(L[ix[p]] for p in pts if p[:2] != (0, levels - 1))
J(good == TR, f"{TR} random infinite D2W structures of blocks with cycles beside the chain (window of 7 levels): < satisfies D1 up to the edge")

# 9: the remark after 2.6 about one-one Y
Y = [1 << 2, 1 << 3, 1 << 2 << 2, 1 << 5, 1 << 6, 1 << 7, 0, 0]          # two starts 0, 1: 0->2->4->6, 1->3->5->7
E, N, Q, Jr, K, L = build(Y)
J(inj(Y) and fun(Y) and Jr[0] == (1 << 2 | 1 << 3) and L[0] >> 3 & 1, "remark after 2.6: for one-one Y with two starts J is not Y; 0 comes before the successor of 1 (more than Dedekind's chain)")

# 10-12: permutation models, by types
def orbrel(pts, gens):
    par = {(a, b): (a, b) for a in pts for b in pts}
    def f(x):
        while par[x] != x: x = par[x]
        return x
    for g in gens:
        for a, b in list(par): par[f((a, b))] = f((g.get(a, a), g.get(b, b)))
    cl = {}
    for x in par: cl.setdefault(f(x), []).append(x)
    cl = list(cl.values())
    for bits in range(1 << len(cl)): yield {p for i, c in enumerate(cl) if bits >> i & 1 for p in c}
ok = True; c = 0
for k in (0, 1, 2):
    pts = range(k + 3); gens = [{i: i + 1, i + 1: i} for i in range(k, k + 2)]
    for Y in orbrel(pts, gens):
        T = all((x, z) in Y for x, y in Y for y2, z in Y if y == y2)
        if T and not any((x, x) in Y for x in pts):
            c += 1; ok &= not any(x >= k and y >= k for x, y in Y)      # nothing outside F has a successor outside F
J(ok and c, f"section 5, first model: in all {c} irreflexive transitive symmetric relations (0-2 fixed atoms) successors of outside things lie in F")
ok = True; c = 0; pts = range(8); pair = lambda x: x // 2
gens = [{2 * i: 2 * i + 1, 2 * i + 1: 2 * i} for i in (1, 2, 3)]          # pair 0 = F, pairs 1-3 free
for Y in orbrel(range(6), gens[:2]):
    if len({u for _, u in Y}) != len(Y): continue                       # one x for each u only (weaker than one-one)
    c += 1
    ok &= all(pair(u) == pair(x) for x, u in Y if x >= 2)
    if all(any((x, y) in Y for y in range(6)) for x in range(6)):
        ok &= all(u < 2 for x, u in Y if x < 2) and {u for _, u in Y} == set(range(6))
J(ok and c, f"section 5, third model: {c} symmetric relations with one x for each u: free pairs stay in themselves; if total, every thing is a value (even if one x may have several u)")
S = [(m, i) for m in range(5) for i in (0, 1)]; ix = {p: i for i, p in enumerate(S)}
Y = [sum(1 << ix[q] for q in S if q[0] == p[0] + 1) for p in S]
J(W(Y) and not inj(Y) and non(Y) and all(Y[:8]), "section 5, third model: pairs joined to the next pair satisfy W, have a first thing, are not one-one")

# 13-14: structures given by rules, on a window
M = 40; R = range(M)
rules = {"<": lambda x, y: x < y, "+1": lambda x, y: y == x + 1, "2x": lambda x, y: y == 2 * x}
res = {}
for nm, r in rules.items():
    Y = [sum(1 << y for y in R if r(x, y)) for x in R]; res[nm] = (irr(Y), tra(Y), W(Y), inj(Y) and fun(Y), non(Y))
J(res == {"<": (True, True, False, False, True), "+1": (True, False, True, True, True), "2x": (False, False, True, True, True)},
  "section 6 on the numbers below 40: x<y, x+1, 2x behave as stated; 2x is not transitive (1,2,4), which K08 does not test")
# 14: section 4: joining one-one sequences of length 1, 2, 3, ... gives x0, x1, ... without repetition, successor map is D2
ok = True
for _ in range(100):
    out = []
    for k in range(1, 9):
        for x in random.sample(range(30), k):
            if x not in out: out.append(x)
        ok &= len(out) >= k
    f = {x: x for x in range(30)}; f.update(zip(out, out[1:])); del f[out[-1]]
    ok &= len(set(f.values())) == len(f) and out[0] not in f.values()
J(ok, "section 4: after k chosen sequences at least k different things; the map is one-one and x0 is no value (100 samples)")
