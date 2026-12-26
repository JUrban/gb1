"""Referee's own checks; nothing is taken from proof/checks.  Relations are lists of successor bit masks or sets of pairs."""
import itertools, random
random.seed(5)
cnt = [0]
def J(ok, text):
    cnt[0] += 1; print(f"J{cnt[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

def allrel(m):
    r = range(m)
    for rows in itertools.product(range(1 << m), repeat=m): yield list(rows)
def preds(Y):
    m = len(Y); return [sum(1 << x for x in range(m) if Y[x] >> u & 1) for u in range(m)]
def total(Y): return all(Y)
def first(Y): return 0 in preds(Y)
def W(Y):
    P = preds(Y); m = len(Y)
    return all(P[x] & ~P[y] == 0 for u in range(m) for x in range(m) if P[u] >> x & 1 for y in range(m) if P[u] >> y & 1)
def irr(Y): return not any(Y[x] >> x & 1 for x in range(len(Y)))
def tra(Y): return all(Y[y] & ~Y[x] == 0 for x in range(len(Y)) for y in range(len(Y)) if Y[x] >> y & 1)
def inj(Y): return all(bin(p).count("1") <= 1 for p in preds(Y))
def fun(Y): return all(bin(p).count("1") <= 1 for p in Y)

# 1 the statement on all small domains
n = d1 = d2w = notW = 0
for m in (1, 2, 3, 4):
    for Y in allrel(m):
        n += 1; w = W(Y)
        notW += inj(Y) and not w
        if total(Y): d1 += irr(Y) and tra(Y); d2w += w and first(Y)
J(d1 == d2w == notW == 0, f"all {n} relations on 1-4 things: one-one always gives W, no model of D1, none of D2W")

# 2 every sentence of section 2, steps 1-6, with the chain got by walking (own construction)
def lemmas(Y):
    m = len(Y); R = range(m); P = preds(Y); Q = [[P[a] == P[b] for b in R] for a in R]
    Jr = [0] * m
    for x in R:
        for w in R:
            if Q[w][x]: Jr[x] |= Y[w]
    K = []
    for x in R:
        s = Jr[x]
        while True:
            t = s
            for y in R:
                if s >> y & 1: t |= Jr[y]
            if t == s: break
            s = t
        K.append(s)
    j = lambda a, b: Jr[a] >> b & 1
    k = lambda a, b: K[a] >> b & 1
    E = [P[x] == 0 for x in R]; N = [E[x] or any(E[e] and k(e, x) for e in R) for x in R]
    ok = [all(not (Y[x] >> u & 1) or j(x, u) for x in R for u in R),
          all(j(x, u) == j(y, v) for x in R for y in R if Q[x][y] for u in R for v in R if Q[u][v]),
          all(Q[x][y] for u in R for x in R if j(x, u) for y in R if j(y, u)),
          tra(K),
          all(any(j(w, v) and (Q[w][x] or k(x, w)) for w in R) for x in R for v in R if k(x, v)),
          all(not k(x, v) for v in R if E[v] for x in R),
          all(k(x, x) for u in R if k(u, u) for x in R if j(x, u)),
          all(not k(x, x) for x in R if N[x])]
    L = [sum(1 << y for y in R if (N[x] and k(x, y)) or (not N[x] and N[y])) for x in R]
    ok += [irr(L), tra(L), all(not (N[x] and Y[x] >> y & 1) or L[x] >> y & 1 for x in R for y in R),
           all(N[x] or L[x] or not any(E) for x in R)]
    return ok
seen = 0; bad = set()
for m in (1, 2, 3, 4):
    for Y in allrel(m):
        if W(Y):
            seen += 1; bad |= {i for i, o in enumerate(lemmas(Y)) if not o}
J(not bad, f"all {seen} relations with W on 1-4 things: twelve claims of section 2, steps 2-6, hold")
big = 0; bad = set()
while big < 1500:       # larger W relations: classes, each thing's predecessors lie in one class and depend on its class
    m = random.randint(5, 11); c = [random.randrange(random.randint(2, m)) for _ in range(m)]; Y = [0] * m
    g = {}
    for k in set(c):
        t = random.choice(sorted(set(c)) + [None]); mem = [x for x in range(m) if c[x] == t and random.random() < .8]
        if t is not None: g[k] = mem
    for u in range(m):
        for x in g.get(c[u], []): Y[x] |= 1 << u
    if W(Y): big += 1; bad |= {i for i, o in enumerate(lemmas(Y)) if not o}
J(not bad, f"the same twelve claims on {big} random relations with W on 5-11 things")

# 3 does step 5 follow from what it cites?  Q, J, K abstract, only what steps 2 and 3 state (K is not taken as a chain)
def abstract(m, uniq=True):
    R = range(m); res = [0, 0, 0]
    for c in itertools.product(R, repeat=m):
        if any(c[i] > max(c[:i], default=-1) + 1 for i in R): continue
        cl = sorted(set(c))
        for Jc in itertools.product((0, 1), repeat=len(cl) ** 2):
            j = lambda a, b: Jc[c[a] * len(cl) + c[b]]
            if uniq and any(j(x, u) and j(y, u) and c[x] != c[y] for x in R for y in R for u in R): continue
            Jr = [sum(1 << u for u in R if j(x, u)) for x in R]
            for K in itertools.product(range(1 << m), repeat=m):
                if any(Jr[x] & ~K[x] for x in R) or not tra(K): continue
                if not all(any(j(w, v) and (c[w] == c[x] or K[x] >> w & 1) for w in R) for x in R for v in R if K[x] >> v & 1): continue
                res[0] += 1
                res[1] += any(K[u] >> u & 1 and not K[x] >> x & 1 for x in R for u in R if j(x, u))
                res[2] += any((K[x] >> u & 1) != (K[x] >> v & 1) for x in R for u in R for v in R if c[u] == c[v])
    return res
a = [abstract(m) for m in (1, 2, 3)]
J(all(x[1] == 0 for x in a), f"step 5: in all {sum(x[0] for x in a)} abstract systems (1-3 things) with just the facts of steps 2 and 3, K(u,u) and J(x,u) give K(x,x)")
J(all(x[2] == 0 for x in a), "the unspoken lemma of step 5 (K(x,u), u=v in predecessors, so K(x,v)) follows from steps 2 and 3 in the same systems")
b = [abstract(m, False) for m in (2, 3)]
J(any(x[1] for x in b), f"control: without 'one predecessor class' step 5 fails in {sum(x[1] for x in b)} systems")

# 4 section 3: the induction step, for every strict order
c1 = 0; ok = True
for m in (1, 2, 3, 4):
    for Y in allrel(m):
        if irr(Y) and tra(Y):
            c1 += 1; last = 0
            for a_ in range(1, m):
                if Y[last] >> a_ & 1: last = a_
                ok &= not any(Y[last] >> z & 1 for z in range(a_ + 1))
J(ok, f"section 3: the rule 'take a if Y(m,a), else keep m' always holds a last thing, on all {c1} strict orders of 1-4 things")

# 5 section 4: joined sequences without repetitions grow, and the relation has the three properties
ok = True
for _ in range(400):
    out = []
    for n_ in range(1, 9):
        out += [x for x in random.sample(range(12), n_) if x not in out]
        ok &= len(out) >= n_ and len(set(out)) == len(out)
    nx = {x: x for x in range(12)}; nx.update(zip(out, out[1:])); del nx[out[-1]]
    ok &= len(set(nx.values())) == len(nx) and out[0] not in nx.values()
J(ok, "section 4: after n chosen sequences at least n different things; the map (up to the cut) is one-one and misses the first")

# 6 section 5, relations fixed by a group: given by their set of types
def typed(stretch, order):
    """stretch: list of 'p' (a fixed atom) and 's' (a stretch of free atoms); four sample atoms a stretch"""
    pts = [(i, k) for i, s in enumerate(stretch) for k in range(4 if s == "s" else 1)]
    ty = lambda a, b: (a[0], b[0], ((a > b) - (a < b) if order else int(a != b)) if a[0] == b[0] else 0)
    ts = sorted({ty(a, b) for a in pts for b in pts}); ix = {p: i for i, p in enumerate(pts)}
    masks = []
    for t in ts:
        r = [0] * len(pts)
        for a in pts:
            for b in pts:
                if ty(a, b) == t: r[ix[a]] |= 1 << ix[b]
        masks.append(r)
    for bits in range(1 << len(ts)):
        on = [i for i in range(len(ts)) if bits >> i & 1]
        tot = {ts[i][0] for i in on} == set(range(len(stretch))); non = {ts[i][1] for i in on} != set(range(len(stretch)))
        yield on, ts, masks, tot, non, len(pts)
def build(on, masks, m):
    Y = [0] * m
    for i in on: Y = [y | z for y, z in zip(Y, masks[i])]
    return Y
c1 = tot_ = out = 0
for st in ("s", "ps", "pps"):
    for on, ts, masks, tot, non, m in typed(st, False):
        tot_ += 1; Y = build(on, masks, m); fr = st.index("s")
        if irr(Y) and tra(Y): c1 += tot; out += any(ts[i][:2] == (fr, fr) for i in on)
J(c1 == 0 and out == 0, f"atoms with equality, 0-2 fixed: of {tot_} relations no strict order has a free thing after a free thing, none is a model of D1")
c1 = cw = tot_ = lev = 0
for st in ("s", "sps"):
    for on, ts, masks, tot, non, m in typed(st, True):
        tot_ += 1
        if not tot: continue
        Y = build(on, masks, m); c1 += irr(Y) and tra(Y); cw += non and W(Y)
J(c1 > 0 and cw == 0, f"dense order, 0-1 fixed: of {tot_} relations {c1} are models of D1, none of D2W")

# 7 third model: one-one maps from three pairs into four, pair 0 fixed: not vacuous, since a shift to the next pair would fit in
sw = [{2 * q: 2 * q + 1, 2 * q + 1: 2 * q} for q in (1, 2, 3)]; c1 = 0; ok = True; raw = 0
for f in itertools.permutations(range(8), 6):
    raw += 1
    if all(f[s.get(i, i)] == s.get(f[i], f[i]) for s in sw for i in range(6)):
        c1 += 1; ok &= all(f[i] // 2 == i // 2 for i in range(6))
J(c1 > 0 and ok, f"pairs: of {raw} one-one maps of 3 pairs into 4, the {c1} symmetric ones send every pair onto itself")

# 8 rules on numbers: the constructed order got by walking, compared with the rules the first reader typed in
M = 60; CUT = 40
def built(succ):
    P = {u: frozenset(x for x in range(M) if u in succ(x)) for u in range(M)}
    Jr = {x: {u for w in range(M) if P[w] == P[x] for u in succ(w) if u < M} for x in range(M)}
    K = {}
    for x in range(M):
        s = set(Jr[x]); todo = list(s)
        while todo:
            for u in Jr[todo.pop()]:
                if u not in s: s.add(u); todo.append(u)
        K[x] = s
    N = {x for x in range(M) if not P[x]}
    for e in list(N): N |= K[e]
    return K, {(x, y) for x in range(CUT) for y in range(CUT) if (x in N and y in K[x]) or (x not in N and y in N)}
pr = lambda x: {x + 2, x + 3} if x % 2 == 0 else {x + 1, x + 2}
K, L = built(pr)
J(L == {(x, y) for x in range(CUT) for y in range(CUT) if (x % 2 == 0 and x + 1 < y) or (x % 2 and x < y)},
  "pairs: the constructed order is the rule used in K10 (which K10 does not compare)")
K, L = built(lambda x: {x + 2} if x % 2 == 0 else {x})
J(L == {(x, y) for x in range(CUT) for y in range(CUT) if y % 2 == 0 and (x % 2 or x < y)} and all(x in K[x] for x in range(1, CUT, 2)),
  "even x to x+2, odd x fixed: the constructed order is the rule used in K11; the bare chain holds of (x,x) for odd x")
B = range(24)
def breaks_tra(r): return [(x, y, z) for x in B for y in B if r(x, y) for z in B if r(y, z) and not r(x, z)][:1]
def breaks_W(r): return [(x, y, u, v) for u in B for x in B if r(x, u) for y in B if r(y, u) for v in B if r(v, x) and not r(v, y)][:1]
t, w, o = breaks_tra(lambda x, y: y == 2 * x), breaks_W(lambda x, y: x < y), breaks_W(lambda x, y: y == 2 * x)
J(t and w and not o, f"numbers below 24: y=2x breaks transitivity at {t}, which K08 does not test; x<y breaks W at (x,y,u,v) = {w}; y=2x keeps W there")
