"""Referee's own checks.  A relation is a tuple S of successor bit masks: bit y of S[x] is Y(x,y).
Only J12 loads a file of the first reader (his satisfiability search, to test it against truth tables)."""
import itertools, random, os, sys, importlib.util
N_ = [0]
def J(ok, text):
    N_[0] += 1; print(f"J{N_[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

def bits(m):
    while m:
        b = m & -m; yield b.bit_length() - 1; m ^= b
def preds(S):
    P = [0] * len(S)
    for x, m in enumerate(S):
        for y in bits(m): P[y] |= 1 << x
    return P
def isW(S):
    P = preds(S)
    return all(P[x] == P[y] for u in range(len(S)) for x in bits(P[u]) for y in bits(P[u]))
def total(S): return all(S)
def source(S): return 0 in preds(S)
def irr(S): return not any(S[x] >> x & 1 for x in range(len(S)))
def tra(S): return all(not (S[y] & ~S[x]) for x in range(len(S)) for y in bits(S[x]))
def umk(S):
    return all(bin(a).count("1") <= 1 for a in S) and all(bin(a).count("1") <= 1 for a in preds(S))
def rels(n):
    return itertools.product(range(1 << n), repeat=n)

# 1. the statement on finite domains
cnt = [0, 0, 0]; seen = 0
for n in (1, 2, 3, 4):
    for S in rels(n):
        seen += 1
        if total(S):
            cnt[0] += irr(S) and tra(S)
            if source(S):
                cnt[1] += umk(S); cnt[2] += isW(S)
J(cnt == [0, 0, 0], f"D1, D2, D2W have no model among all {seen} relations on 1-4 things {cnt}")

# 2. section 2 carried out with the second-order definitions taken literally (intersection over ALL subsets)
def data(S):
    n = len(S); P = preds(S)
    Jm = [0] * n
    for x in range(n):
        for w in range(n):
            if P[w] == P[x]: Jm[x] |= S[w]
    E = sum(1 << u for u in range(n) if not P[u])
    return P, Jm, E
def least(n, base, Jm, subsets):
    if subsets:
        out = (1 << n) - 1
        for Z in range(1 << n):
            if not base & ~Z and all(not Jm[p] & ~Z for p in bits(Z)): out &= Z
        return out
    Z = base
    while True:
        new = Z
        for p in bits(Z): new |= Jm[p]
        if new == Z: return Z
        Z = new
def construct(S, subsets):
    n = len(S); P, Jm, E = data(S)
    K = [least(n, Jm[x], Jm, subsets) for x in range(n)]
    Nn = least(n, E, Jm, subsets)
    L = tuple(K[x] if Nn >> x & 1 else Nn for x in range(n))
    return P, Jm, E, K, Nn, L
def lemmas(S, subsets=False):
    n = len(S); P, Jm, E, K, Nn, L = construct(S, subsets); R = range(n)
    bad = []
    if any(P[x] != P[y] for x in R for y in R for u in bits(Jm[x] & Jm[y])): bad.append("J-unique")
    if any(P[x] == P[y] and K[x] != K[y] for x in R for y in R): bad.append("K-inv1")
    if any(P[u] == P[v] and (K[x] >> u & 1) != (K[x] >> v & 1) for x in R for u in R for v in R): bad.append("K-inv2")
    if any(K[x] >> x & 1 for x in bits(Nn)): bad.append("cycle-on-N")
    if not irr(L): bad.append("irr")
    if not tra(L): bad.append("tra")
    if any(S[x] & ~L[x] for x in bits(Nn)): bad.append("Y-in-<")
    # levels of section 5
    lv = [E]
    for _ in range(n + 1):
        m = 0
        for x in bits(lv[-1]): m |= Jm[x]
        lv.append(m)
    if any(a & b for a, b in itertools.combinations(lv, 2)): bad.append("levels")
    # every thing outside N has a later one as soon as E is inhabited; every thing of N with a successor too
    if E and any(not L[x] for x in R if not (Nn >> x & 1) or S[x]): bad.append("last")
    return bad
def W_rels(n):
    def go(S):
        if len(S) == n: yield tuple(S); return
        for m in range(1 << n):
            T = S + [m]; P = [0] * n
            for x, a in enumerate(T):
                for y in bits(a): P[y] |= 1 << x
            # necessary already on the rows chosen: two predecessors of one thing agree on the chosen rows as predecessors
            k = len(T); low = (1 << k) - 1; ok = True
            for u in range(n):
                q = [x for x in bits(P[u])]
                if len({P[x] & low for x in q if True}) > 1: ok = False; break
            if ok: yield from go(T)
    for S in go([]):
        if isW(S): yield S
full = [S for n in (1, 2, 3) for S in rels(n) if isW(S)]
pruned = [S for n in (1, 2, 3) for S in W_rels(n)]
w4 = [S for S in rels(4) if isW(S)]
bad = [b for S in full + w4 for b in lemmas(S, True)]
J(not bad and sorted(full) == sorted(pruned), f"section 2 literally (all subsets Z) on all {len(full)+len(w4)} W-relations on 1-4 things: J unique, K invariant, no cycle on N, < irreflexive, transitive, levels disjoint; bad {sorted(set(bad))}")
m = 0; bad = []
for S in W_rels(5):
    m += 1; bad += lemmas(S)
J(not bad and m > 0, f"the same (fixpoint form) on all {m} W-relations on 5 things; bad {sorted(set(bad))}")

# 3. random larger W-relations with cycles, several sources and branching
def random_W(rng, n):
    order = list(range(n)); rng.shuffle(order)
    cls, i = [], 0
    while i < n:
        k = rng.randint(1, 3); cls.append(order[i:i + k]); i += k
    # class 0 plays E; every other class c gets as predecessors a non-empty part of one class d
    part = {}
    P = [0] * n
    for c in range(1, len(cls)):
        d = rng.randrange(len(cls))
        while True:
            s = sum(1 << x for x in cls[d] if rng.random() < .7)
            if s: break
        s = part.setdefault((c), s)
        for u in cls[c]: P[u] = s
    S = [0] * n
    for u in range(n):
        for x in bits(P[u]): S[x] |= 1 << u
    return tuple(S)
rng = random.Random(7); got = cyc = 0; bad = []
for _ in range(60000):
    S = random_W(rng, rng.randint(6, 12))
    if not isW(S): continue
    got += 1; bad += lemmas(S)
    _, Jm, _, K, _, _ = construct(S, False); cyc += any(K[x] >> x & 1 for x in range(len(S)))
J(not bad and got > 1000 and cyc > 100, f"random W-relations on 6-12 things: {got} tested, {cyc} with a cycle outside N; bad {sorted(set(bad))}")

# 4. control: what goes wrong without W
ex = [S for S in rels(3) if not irr(construct(S, False)[5])]
J(bool(ex), f"control: without W the constructed relation is reflexive somewhere for {len(ex)} relations on 3 things")

# 5. section 3, the induction step, on every irreflexive transitive relation and every subset (1-4 things)
ok = True; m = 0
for n in (1, 2, 3, 4):
    for S in rels(n):
        if not (irr(S) and tra(S)): continue
        for sub in range(1, 1 << n):
            m += 1; ok &= any(not S[x] & sub for x in bits(sub))
J(ok, f"section 3: every non-empty set has a last thing in all {m} cases (1-4 things)")

# 6. section 4: the relation x_n -> x_(n+1), others fixed, on a window of the numbers
xs = lambda t: t % 3 == 1                       # the chosen sequence: 1, 4, 7, ...
f = lambda t: t + 3 if xs(t) else t
vals = [f(t) for t in range(300)]
J(len(set(vals)) == 300 and 1 not in vals, "section 4: the mapping built from a sequence is one-one on a window and misses x0")

# 7. section 2, closing remark: 'for a one-one Y this is Dedekind's <'.  Y: x -> x+2, two things are no values
M = 40; Y = lambda a, b: b == a + 2
P = [frozenset(a for a in range(M) if Y(a, b)) for b in range(M)]
Jr = lambda x, u: any(P[w] == P[x] and Y(w, u) for w in range(M))
def chain_from(x, rel):
    out = {u for u in range(M) if rel(x, u)}
    for u in range(M):
        if any(rel(p, u) for p in out): out.add(u)
    return out
J(Jr(0, 3) and 3 in chain_from(0, Jr) and 3 not in chain_from(0, Y),
  "the remark fails when two things are no values (x -> x+2): the order of section 2 has 0<3, Dedekind's chain of 0 does not reach 3")

# 8. section 5, first model: atoms with equality, F fixed; transitive irreflexive invariant relations are never total
def typ(F, a, b): return (a if a in F else "o", b if b in F else "o", a == b)
m = 0; ok = True
for k in (0, 1, 2):
    F = set(range(k)); pts = range(k + 3)
    ts = sorted({typ(F, a, b) for a in pts for b in pts}, key=str)
    for mask in range(1 << len(ts)):
        on = {t for i, t in enumerate(ts) if mask >> i & 1}
        S = tuple(sum(1 << b for b in pts if typ(F, a, b) in on) for a in pts)
        if irr(S) and tra(S):
            m += 1
            ok &= not total(S) and all(not (typ(F, a, b) in on) for a in pts for b in pts if a not in F and b not in F)
J(ok, f"section 5, atoms with equality, |F|<=2: {m} irreflexive transitive invariant relations, none total, none joins two outside atoms (|F|=0 included)")

# 9. section 5, third model: one-one maps commuting with the exchanges in the unfixed pairs
def injections(F, npairs):
    n = 2 * npairs
    swaps = [{2 * p: 2 * p + 1, 2 * p + 1: 2 * p} for p in range(npairs) if p not in F]
    sw = lambda s, a: s.get(a, a)
    def go(g):
        a = len(g)
        if a == n: yield g; return
        for b in range(n):
            if b in g: continue
            h = g + [b]
            if all(sw(s, a) >= len(h) or h[sw(s, a)] == sw(s, h[a]) for s in swaps): yield from go(h)
    return go([])
ok = True; m = 0
for npairs, F in ((3, {0}), (4, {0}), (4, {0, 1}), (5, {1, 3}), (4, set())):
    for g in injections(F, npairs):
        m += 1
        ok &= all({g[2 * p], g[2 * p + 1]} == {2 * p, 2 * p + 1} for p in range(npairs) if p not in F)
J(ok and m > 0, f"section 5, pairs: all {m} invariant one-one maps (3-5 pairs) carry every unfixed pair onto itself")

# 10. section 5, second model: n -> n+1, n+2 and the levels named in the text
lv = [{0}]
for _ in range(2): lv.append({v for u in lv[-1] for v in (u + 1, u + 2)})
J(lv == [{0}, {1, 2}, {2, 3, 4}], "the text's example without W: L1={1,2}, L2={2,3,4}")

# 11. section 6 by brute force on windows, without the first reader's decision procedure
pairs = lambda a, b: b // 2 == a // 2 + 1
rules = {"lt": lambda a, b: a < b, "succ": lambda a, b: b == a + 1, "dbl": lambda a, b: b == 2 * a,
         "pairs": pairs, "mix": lambda a, b: b == a + 2 if a % 2 == 0 else b == a,
         "chain": lambda a, b: (a % 2 == 0 and b % 2 == 0 and a < b) or (a % 2 == 1 and a == b),
         "mixL": lambda a, b: (a % 2 == 0 and b % 2 == 0 and a < b) or (a % 2 == 1 and b % 2 == 0),
         "pairL": lambda a, b: b // 2 > a // 2 if a % 2 == 0 else a < b}
def window(R, M=14):
    r = range(M); big = range(4 * M)
    S = [[b for b in big if R(a, b)] for a in big]
    res = set()
    if not any(R(a, a) for a in r): res.add("irr")
    if all(R(a, c) for a in r for b in S[a] for c in S[b] if c < 4 * M and b < 2 * M and c < 2 * M): res.add("tra")
    if all(S[a] for a in r): res.add("tot")
    if any(not any(R(y, x) for y in big) for x in r): res.add("non")
    if all(x == y for u in r for x in r for y in r if R(x, u) and R(y, u)): res.add("inj")
    if all(u == v for x in r for u in big for v in big if R(x, u) and R(x, v)): res.add("fun")
    if all(R(v, y) for u in r for x in big for y in big if R(x, u) and R(y, u) for v in big if R(v, x)): res.add("W")
    return res
w = {k: window(v) for k, v in rules.items()}
D1 = {"irr", "tra", "tot"}; D2 = {"inj", "fun", "tot", "non"}; D2W = {"W", "tot", "non"}
J(D1 <= w["lt"] and "W" not in w["lt"] and all(D2 <= w[k] and D2W <= w[k] and "tra" not in w[k] for k in ("succ", "dbl"))
  and D2W <= w["pairs"] and not w["pairs"] & {"inj", "fun"} and D1 <= w["pairL"] and D2 <= w["mix"]
  and "irr" not in w["chain"] and D1 <= w["mixL"], "section 6 and the mixed example: all named properties agree with brute force on windows")

# 12. the first reader's satisfiability search against truth tables
here = os.path.dirname(os.path.abspath(__file__)); pc = os.path.join(here, "..", "proof", "checks")
sys.dont_write_bytecode = True
sys.path.append(pc)
import herbrand
def brute(cl, nv):
    return any(all(any((v >> (abs(l) - 1) & 1) == (l > 0) for l in c) for c in cl) for v in range(1 << nv))
rng = random.Random(3); wrong = 0; uns = 0
for _ in range(4000):
    nv = rng.randint(3, 9)
    cl = [frozenset(rng.choice((1, -1)) * v for v in rng.sample(range(1, nv + 1), rng.randint(1, 3))) for _ in range(rng.randint(2, 40))]
    t = brute(cl, nv); uns += not t; wrong += herbrand.sat(cl) != t
J(wrong == 0 and uns > 500, f"his satisfiability search agrees with truth tables on 4000 random clause sets ({uns} unsatisfiable, {wrong} differ)")
