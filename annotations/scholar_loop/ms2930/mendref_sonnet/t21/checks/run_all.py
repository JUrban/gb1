"""Referee's own checks; no code of the first reader is used."""
import itertools, random
import numpy as np

n = [0]
def J_(ok, text):
    n[0] += 1
    print(f"J{n[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

# relations on m things as predecessor bit sets P[u] = {v : Y(v,u)}
def all_P(m):
    """all relations on m things, in blocks: array (count, m) of predecessor bit sets"""
    total = 1 << (m * m)
    step = 1 << 20
    for lo in range(0, total, step):
        a = np.arange(lo, min(total, lo + step), dtype=np.int64)
        yield np.stack([(a >> (m * u)) & ((1 << m) - 1) for u in range(m)], 1)

def wmask(P, m):
    ok = np.ones(len(P), bool)
    for u in range(m):
        for x in range(m):
            for y in range(x + 1, m):
                ok &= ~((((P[:, u] >> x) & (P[:, u] >> y) & 1) == 1) & (P[:, x] != P[:, y]))
    return ok

def closure(J, m):
    C = [set(J[x]) for x in range(m)]
    for x in range(m):
        stack = list(C[x])
        while stack:
            a = stack.pop()
            for b in J[a]:
                if b not in C[x]:
                    C[x].add(b); stack.append(b)
    return C

def construction(P):
    """the order of section 2; returns the list of properties that fail"""
    m = len(P); R = range(m)
    Y = [{u for u in R if P[u] >> x & 1} for x in R]
    J = [set().union(*[Y[w] for w in R if P[w] == P[x]]) for x in R]
    K = closure(J, m)
    E = {x for x in R if P[x] == 0}
    N = set(E).union(*[K[e] for e in E])
    L = [set(K[x]) if x in N else set(N) for x in R]
    bad = []
    if any(x in L[x] for x in R): bad.append("irr")
    if any(not L[y] <= L[x] for x in R for y in L[x]): bad.append("tra")
    if any(not Y[x] <= L[x] for x in N): bad.append("ext")
    if any(x in K[x] for x in N): bad.append("cyc")
    if any(x not in N and E and not (L[x] & E) for x in R): bad.append("low")
    if any(Y[x] and x in N and not L[x] for x in R): bad.append("succ")
    return bad

seen = 0; bad = 0; fin2w = 0
for m in (1, 2, 3, 4, 5):
    for P in all_P(m):
        for row in P[wmask(P, m)].tolist():
            seen += 1; bad += bool(construction(row))
            total = all(any(p >> x & 1 for p in row) for x in range(m))
            fin2w += total and 0 in row
J_(bad == 0, f"all {seen} relations with W on 1-5 things: the order of section 2 is irreflexive, transitive, extends Y on N, puts the rest below E ({bad} failures)")
J_(fin2w == 0, f"no relation on 1-5 things is total, has a thing without predecessor and satisfies W ({fin2w} found)")

d1 = 0; d2 = 0; d2w_from_d2 = True; inj_seen = 0
for m in (1, 2, 3, 4, 5):
    for P in all_P(m):
        inj = np.ones(len(P), bool)          # Y(x,u) & Y(y,u) -> x = y
        for u in range(m):
            inj &= (P[:, u] & (P[:, u] - 1)) == 0
        inj_seen += int(inj.sum())
        d2w_from_d2 &= bool(wmask(P[inj], m).all())
        anyP = np.bitwise_or.reduce(P, axis=1)
        tot = anyP == (1 << m) - 1
        non = (P == 0).any(1)
        d2 += int((inj & tot & non).sum())
        tra = np.ones(len(P), bool); irr = np.ones(len(P), bool)
        for z in range(m):
            irr &= ((P[:, z] >> z) & 1) == 0
            for y in range(m):
                tra &= ~((((P[:, z] >> y) & 1) == 1) & ((P[:, y] & ~P[:, z]) != 0))
        d1 += int((irr & tra & tot).sum())
J_(d2w_from_d2, f"D2 to W on all {inj_seen} relations with one-one converse on 1-5 things")
J_(d1 == 0 and d2 == 0, f"no model on 1-5 things of D1 ({d1}) or of one-one, total, non-surjective ({d2}; functionality not even asked)")

# larger random W relations: quotient graph with at most one predecessor class per class
rng = random.Random(1); cnt = 0; bad = 0
while cnt < 20000:
    k = rng.randint(2, 7)
    cls = []
    for c in range(k):
        cls += [c] * rng.randint(1, 3)
    m = len(cls)
    pred = [rng.choice([None] + list(range(k))) for _ in range(k)]
    P = [0] * m
    for c in range(k):
        if pred[c] is None: continue
        mem = [x for x in range(m) if cls[x] == c]
        src = [x for x in range(m) if cls[x] == pred[c]]
        S = rng.sample(src, rng.randint(1, len(src)))
        for u in mem:
            P[u] = sum(1 << x for x in S)
    okW = all(P[x] == P[y] for u in range(m) for x in range(m) for y in range(m) if P[u] >> x & 1 and P[u] >> y & 1)
    if not okW: continue
    cnt += 1; bad += bool(construction(P))
J_(bad == 0, f"{cnt} random relations with W on up to 21 things: same properties ({bad} failures)")

# atoms with equality only, up to 3 fixed atoms: no invariant irreflexive transitive total relation
found = 0; tried = 0
for k in range(4):
    pts = range(k + 4)
    typ = lambda a, b: (a if a < k else -1, b if b < k else -1, a == b)
    ts = sorted({typ(a, b) for a in pts for b in pts})
    free = [t for t in ts if not (t[2])]          # irreflexive: all diagonal types are off
    bits = np.arange(1 << len(free), dtype=np.int64)
    col = {t: ((bits >> i) & 1).astype(bool) for i, t in enumerate(free)}
    Y = {(a, b): col.get(typ(a, b)) for a in pts for b in pts}
    ok = np.ones(len(bits), bool)
    for a in pts:
        any_ = np.zeros(len(bits), bool)
        for b in pts:
            if Y[a, b] is not None: any_ |= Y[a, b]
        ok &= any_
    for a, b, c in itertools.product(pts, repeat=3):
        if Y[a, b] is not None and Y[b, c] is not None:
            bad_ = Y[a, b] & Y[b, c]
            if Y[a, c] is not None: bad_ &= ~Y[a, c]
            ok &= ~bad_
    found += int(ok.sum()); tried += len(bits)
J_(found == 0, f"atoms with equality only, up to 3 fixed atoms, {tried} irreflexive invariant relations: none is transitive and total ({found})")

# pairs model, finite picture: fixed pair F plus 3 unfixed pairs; invariant relations with one-one converse and total
# every unfixed atom's successors must be one atom of its own pair (so nothing outside F is left without predecessor)
pairs = 4; pts = range(8); sw = [(2, 3), (4, 5), (6, 7)]
def act(s, a):
    return s[1] if a == s[0] else s[0] if a == s[1] else a
orb = {};
for a in pts:
    for b in pts:
        o = {(a, b)}
        while True:
            new = {(act(s, x), act(s, y)) for x, y in o for s in sw} - o
            if not new: break
            o |= new
        orb[frozenset(o)] = 1
orb = list(orb)
# backtrack over orbits, keeping the converse single-valued
sols = []
def rec(i, rel, preds):
    if i == len(orb):
        if all(any((a, b) in rel for b in pts) for a in pts): sols.append(rel)
        return
    rec(i + 1, rel, preds)
    np_ = dict(preds)
    for a, b in orb[i]:
        if np_.get(b, a) != a: return
        np_[b] = a
    rec(i + 1, rel | orb[i], np_)
rec(0, frozenset(), {})
nonsur = sum(any(all((a, b) not in r for a in pts) for b in pts) for r in sols)
J_(len(sols) > 0 and nonsur == 0, f"pairs of atoms, pair {{0,1}} fixed, 3 pairs moved: {len(sols)} invariant total relations with one-one converse, {nonsur} leave a thing without predecessor")

# section 6 and K11 by plain arithmetic on a window
M = 30; R = range(M)
pr = lambda x, y: y // 2 == x // 2 + 1
W_ok = all(pr(v, y) for x in R for y in R for u in R if pr(x, u) and pr(y, u) for v in R if pr(v, x))
J_(W_ok and all(pr(x, 2 * (x // 2) + 2) for x in R) and not any(pr(x, 0) for x in R) and pr(0, 2) and pr(1, 2),
   "pairs rule below 30: W, successor, 0 without predecessor, 0 and 1 both joined to 2")
mix = lambda x, y: (y == x + 2) if x % 2 == 0 else y == x
L = lambda x, y: (y % 2 == 0 and x < y) if x % 2 == 0 else y % 2 == 0
J_(not any(L(x, x) for x in R) and all(L(x, z) for x in R for y in R for z in R if L(x, y) and L(y, z))
   and all(any(L(x, y) for y in range(M + 3)) for x in R) and mix(1, 1),
   "even x to x+2, odd fixed: the order with odd things below is irreflexive, transitive, has no last thing (window 30)")
