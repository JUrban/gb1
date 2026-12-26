"""Ledger checks for pages 30-33.  Run in the folder n04:  python -I -B checks/run_all.py"""
import os, sys
from itertools import product, permutations
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from logic import valid_upto

CH = []
def claim(i):
    def d(f): CH.append((i, f)); return f
    return d

def rels(n):
    """every two-place relation on range(n), as a tuple of rows (sets)"""
    for bits in range(1 << (n * n)):
        yield [frozenset(j for j in range(n) if bits >> (i * n + j) & 1) for i in range(n)]
def refl(R): return all(i in R[i] for i in range(len(R)))
def sym(R): return all(i in R[j] for i in range(len(R)) for j in R[i])
def trans(R): return all(R[j] <= R[i] for i in range(len(R)) for j in R[i])
def exclusive(R):   # kinds A(x0,.) that are not equal have nothing in common
    return all(p == q or not (p & q) for p in R for q in R)
def agree(R):       # A(x,y) iff x and y fall under a common kind A(.,u)
    n = len(R)
    return all((y in R[x]) == any(u in R[x] and u in R[y] for u in range(n)) for x in range(n) for y in range(n))
def covers(R):      # everything falls under some kind A(.,u)
    return all(R[x] for x in range(len(R)))
ST = "(all x. all y. (A(x,y) -> A(y,x))) & (all x. all y. all z. (A(x,y) & A(y,z) -> A(x,z)))"

# ---------------------------------------------------------------- page 30
@claim("L01")
def _():
    D = range(1, 31)
    return all({x for x in D if x < c} == {n for n in D if n in range(1, c)} for c in D), "A(.,c) for x<y is 'less than c', numbers 1..30"
def fixed(var, c, D):           # predicate got from x<y by giving var the value c
    return {t for t in D if (c < t if var == "x" else t < c)}
@claim("L02")
def _():
    D = range(1, 11)
    ok = {v: all(fixed(v, c, D) == {t for t in D if t < c} for c in D) for v in "xy"}
    return ok["x"], f"fixing x gives A(x,c): {ok['x']}; fixing y: {ok['y']}"
@claim("L03")
def _():
    n = 0
    for k in range(1, 5):
        for f in product(range(k), repeat=k):      # f = the characteristic; kind of x0 = things like x0
            R = [frozenset(y for y in range(k) if f[y] == f[x]) for x in range(k)]; n += 1
            if not exclusive(R): return False, str(f)
    return True, f"kinds of a characteristic are equal or disjoint, {n} characteristics on 1-4 things"
@claim("L04")
def _():
    s = ("(all u. all v. ((all z. (A(u,z) <-> A(v,z))) | ~(ex z. (A(u,z) & A(v,z))))) -> "
         "(A(p,y) & A(q,y) -> (all z. (A(p,z) <-> A(q,z))))")
    c = valid_upto(s, 3); return c is None, "both hold for one y -> equivalent; no countermodel up to 3"
@claim("L05")
def _():
    c = valid_upto(ST + " -> (A(p,y) & A(q,y) -> (all z. (A(p,z) <-> A(q,z))))", 3)
    m = all(exclusive(R) for R in rels(4) if sym(R) and trans(R))
    return c is None and m, "sym+trans -> kinds exclusive; no countermodel up to 4"
@claim("L06")
def _():
    c = valid_upto(ST + " -> (A(x,y) <-> (ex u. (A(x,u) & A(y,u))))", 3)
    m = all(agree(R) for R in rels(4) if sym(R) and trans(R))
    return c is None and m, "sym+trans -> (A(x,y) iff a common kind); no countermodel up to 4"
@claim("L07")
def _():
    v1 = [R for n in (1, 2, 3) for R in rels(n) if sym(R) and trans(R) and not covers(R)]
    def cov2(R): return all(R[x] or not any(x in r for r in R) for x in range(len(R)))
    v2 = all(cov2(R) and all(x in R[x] for x in range(len(R)) if R[x]) for n in (1, 2, 3, 4) for R in rels(n) if sym(R) and trans(R))
    return v2, f"1st version (every thing has a kind) has {len(v1)} countermodels; 2nd (every thing standing in A to something) none up to 4"
@claim("L08")
def _():
    P = {"refl": refl, "sym": sym, "trans": trans}; good = []
    for a, b in (("refl", "sym"), ("refl", "trans"), ("sym", "trans")):
        if all(exclusive(R) and agree(R) for n in (1, 2, 3) for R in rels(n) if P[a](R) and P[b](R)): good.append(a + "+" + b)
    one = [a for a in P if all(exclusive(R) and agree(R) for n in (1, 2, 3) for R in rels(n) if P[a](R))]
    return good == ["sym+trans"] and not one, f"pairs that suffice: {good}; single properties that suffice: {one}"
@claim("L09")
def _():
    for k in range(1, 6):
        for f in product(range(k), repeat=k):
            R = [frozenset(y for y in range(k) if f[y] == f[x]) for x in range(k)]
            if not (sym(R) and trans(R) and agree(R)): return False, str(f)
    return True, "agreement in a given characteristic is sym, trans, for all characteristics on 1-5 things"
@claim("L10")
def _():
    ok = all(R[u] == frozenset(x for x in range(len(R)) if u in R[x]) for n in (1, 2, 3, 4) for R in rels(n) if sym(R) and trans(R) for u in range(n))
    lt = [frozenset(y for y in range(4) if x < y) for x in range(4)]
    d = lt[2] == frozenset(x for x in range(4) if 2 in lt[x])
    return ok and not d, "A(x,u) as predicate of x = A(u,y) as predicate of y under symmetry (up to 4); differs for <"
def lines(p):
    L = set()
    for m in range(p):
        for b in range(p): L.add(frozenset((x, (m * x + b) % p) for x in range(p)))
    for a in range(p): L.add(frozenset((a, y) for y in range(p)))
    return sorted(L, key=sorted)
@claim("L11")
def _():
    out = []
    for p in (2, 3, 5):
        L = lines(p)
        R = [frozenset(j for j, m in enumerate(L) if m == l or not (l & m)) for l in L]
        if not (sym(R) and trans(R) and exclusive(R) and agree(R)) or len(set(R)) != p + 1: return False, f"p={p}"
        out.append(len(set(R)))
        S = [r - {i} for i, r in enumerate(R)]
        if trans(S): return False, "strict parallelism unexpectedly transitive"
    return True, f"planes over 2,3,5 elements: classes of parallels = directions {out}; needs a line parallel to itself"
@claim("L12")
def _():
    n = 4; S = [frozenset(i for i in range(n) if b >> i & 1) for b in range(1 << n)]
    def eq(a, b):   # one-one correspondence sought by trial, no counting used
        a, b = sorted(a), sorted(b)
        return any(set(t) == set(b) and len(set(t)) == len(t) for t in product(b, repeat=len(a))) if a else not b
    R = [frozenset(j for j, b in enumerate(S) if eq(a, b)) for a in S]
    return sym(R) and trans(R) and exclusive(R) and agree(R) and len(set(R)) == n + 1, "equinumerosity on the 16 subsets of 4 things: 5 kinds = the numbers 0-4"

# ---------------------------------------------------------------- page 31
N = 12
def induct(use1, use2, P):
    a = P[0] if use1 else True
    b = all(P[i + 1] for i in range(N - 1) if P[i]) if use2 else True
    return a and b
@claim("L14")
def _():
    allP = list(product((0, 1), repeat=N))
    ok = all(all(P) for P in allP if induct(1, 1, P))
    no1 = all(all(P) for P in allP if induct(0, 1, P)); no2 = all(all(P) for P in allP if induct(1, 0, P))
    return ok and not no1 and not no2, f"all {len(allP)} predicates on 1..1^12; neither condition can be dropped"
@claim("L15")
def _():
    for n in range(1, 301):
        z = "1" * n; have = "1"; used = 0
        while have != z: have += "1"; used += 1
        if used != n - 1: return False, z
    return True, "numeral of n strokes reached from 1 by n-1 appendings, n to 300"
@claim("L16")
def _():
    def reach(app): 
        s, z = set(), "1"
        while len(z) <= 12 and z not in s: s.add(z); z += app
        return s
    full = {"1" * n for n in range(1, 13)}
    r = {a: reach(a) == full for a in ("1", "11", "")}
    return r == {"1": True, "11": False, "": False}, f"appending x reaches every numeral: {r}"
def count(order):
    num, z = {}, ""
    for t in order: z += "1"; num[t] = z
    return num, z
@claim("L17")
def _():
    for k in range(1, 8):
        for o in permutations(range(k)):
            num, z = count(o)
            if len(z) != k or len(set(num.values())) != k: return False, str(o)
    return True, "last numeral used has as many strokes as there are things; all orders of 1-7 things"
@claim("L18")
def _():
    for k in range(1, 8):
        if len({count(o)[1] for o in permutations(range(k))}) != 1: return False, str(k)
    return True, "same last numeral for every order, 1-7 things (with a thing counted twice it fails: %s)" % (count([0, 1])[1] != count([0, 1, 0])[1])
@claim("L19")
def _():
    num, _z = count(["p", "q", "r"])
    return num["q"] == "11" and len(num["q"]) == 2 and num["p"] == "1", "second thing gets 11, which is the 2 of page 32"
@claim("L20")
def _():
    n = 0
    for k in range(1, 5):
        for m in range(1, 6):
            for b in product(range(k), repeat=m):
                if set(b) == set(range(k)) and len(set(b)) == m: 
                    n += 1
                    if m != k: return False, str(b)
    return n == sum((1, 2, 6, 24)), "two counts of one totality without repetition: k=m always (1-4 things), so writing m begs nothing"

# ---------------------------------------------------------------- page 32
def procedure(a, b):
    """the text's procedure; returns list of numberings (thing -> number) and number of interchanges"""
    num = {t: i + 1 for i, t in enumerate(a)}; hist = [dict(num)]; sw = 0
    for i, t in enumerate(b, 1):
        there = next((x for x in num if num[x] == i), None)      # the thing which NOW has number i
        if there is None: return hist, sw, False
        if there != t: num[there], num[t] = num[t], num[there]; sw += 1
        hist.append(dict(num))
    return hist, sw, True
def pairs(K):
    for k in range(1, K + 1):
        for b in permutations(range(k)): yield tuple(range(k)), b
@claim("L21")
def _():
    for a, b in pairs(7):
        h, _s, ok = procedure(a, b)
        if not ok or sorted(b, key=h[-1].get) != list(b): return False, str(b)
    return True, "every arrangement of 1-7 things reached from any other by successive interchanges"
TOK = {"r01.13": "a1", "r01.18": "b1", "r02.4": "b1", "r02.10": "b1", "r02.17": "a1", "r04.5": "b1", "r03.10": 2, "r05.4": "b2", "r05.8": "b2"}
def steps(T, a, b):
    nm = {"a1": a[0], "a2": a[1], "b1": b[0], "b2": b[1]}
    num = {t: i + 1 for i, t in enumerate(a)}; old = dict(num)
    x = nm[T["r01.13"]]
    if x != nm[T["r01.18"]]:
        y = nm[T["r02.4"]]; num[x], num[y] = num[y], num[x]
        if num[nm[T["r02.10"]]] != 1 or num[nm[T["r02.17"]]] != old[nm[T["r04.5"]]]: return False
    x = next(t for t in num if num[t] == T["r03.10"])
    if x != nm[T["r05.4"]]:
        y = nm[T["r05.8"]]; num[x], num[y] = num[y], num[x]
    return num[b[0]] == 1 and num[b[1]] == 2
def good(T): return all(steps(T, tuple(range(k)), b) for k in (3, 4) for b in permutations(range(k)))
@claim("L22")
def _():
    n, surv = 0, []
    for t, v in TOK.items():
        for w in ((1, 2, 3) if v == 2 else ("a1", "a2", "b1", "b2")):
            if w != v:
                n += 1
                if good({**TOK, t: w}): surv.append(f"{t}->{w}")
    return good(TOK), f"steps 1 and 2 as read do what is said; of {n} one-letter changes {n - len(surv)} fail, harmless: {surv}"
@claim("L23")
def _():
    bad = None
    for b in permutations(range(3)):               # wrong variant: 'a2' instead of 'the thing which now has 2'
        num = {0: 1, 1: 2, 2: 3}
        for i in range(3):
            x, y = i, b[i]; num[x], num[y] = num[y], num[x]
        if sorted(b, key=num.get) != list(b): bad = b
    for a, b in pairs(6):
        h, _s, _o = procedure(a, b)
        if any(h[j][b[i]] != i + 1 for i in range(len(b)) for j in range(i + 1, len(h))): return False, str(b)
    return bad is not None, f"b_i keeps number i afterwards (1-6 things); with the original a_i instead it fails, e.g. target {bad}"
@claim("L24")
def _():
    for a, b in pairs(6):
        h, _s, _o = procedure(a, b)
        if any(sorted(x.values()) != sorted(h[0].values()) for x in h): return False, str(b)
    return True, "stock of numbers the same after every interchange, 1-6 things"
@claim("L25")
def _():
    mx = {}
    for a, b in pairs(7):
        h, s, ok = procedure(a, b)
        if not ok or len(h) - 1 != len(b): return False, str(b)
        mx[len(b)] = max(mx.get(len(b), 0), s)
    return all(mx[k] == k - 1 for k in mx), f"ends after k steps; most interchanges for k=1..7: {[mx[k] for k in sorted(mx)]}"
@claim("L26")
def _():
    n = 0
    for k in range(1, 6):
        for m in range(1, 6):
            for b in permutations(range(5), m):
                if set(b) != set(range(k)): continue
                h, _s, ok = procedure(tuple(range(k)), b); n += 1
                if not ok or set(h[-1].values()) != set(range(1, k + 1)) or h[-1][b[-1]] != m or max(h[-1].values()) != k or m != k: return False, str(b)
    return True, f"at the end b_m has number m and the stock is 1..k, so m=k; {n} cases"
@claim("L27")
def _():
    for a, b in pairs(6):
        h, _s, _o = procedure(a, b)
        settled = [min(j for j in range(i + 1, len(h)) if h[j][t] == i + 1) for i, t in enumerate(b)]
        if settled != list(range(1, len(b) + 1)): return False, str(b)
    return True, "step i settles b_i, so the things are run through in the order b_1, b_2, b_3 (1-6 things)"

# ---------------------------------------------------------------- page 33
def onto_proper(f, n): return len(set(f)) < n
@claim("L28")
def _():
    t = open(os.path.join(HERE, "..", "page033", "text.md"), encoding="utf-8").read().split("r17 |")[1].split("r19 |")[0]
    names = [w for w in ("frege", "dedekind") if w in t]
    return len(names) == 2, f"different authors named in r17-r18: {len(names)}"
@claim("L29")
def _():
    for n in range(0, 7):
        for f in product(range(n), repeat=n):
            if len(set(f)) == n and onto_proper(f, n): return False, str(f)
    return True, "no one-one map onto a proper part on 0-6 things: finite sets are not 'unendlich'"
@claim("L30")
def _():
    a = any(onto_proper(f, 3) for f in product(range(3), repeat=3))                         # without 'umkehrbar'
    b = any(len(set(f)) == 3 for f in product(range(3), repeat=3))                          # without 'echte'
    return a and b, "each of the words umkehrbar, echte is needed: without it a set of 3 things would be infinite"
@claim("L31")
def _():
    M = 2000; f = [n + 1 for n in range(1, M)]
    return len(set(f)) == len(f) and 1 not in f and all(v >= 1 for v in f), "a'=a+1 one-one and misses 1, checked for a<2000 (evidence for the infinite case)"
def is_chain(K, f): return all(f[a] in K for a in K)
@claim("L32")
def _():
    noninv = 0
    for n in range(1, 5):
        for f in product(range(n), repeat=n):
            noninv += len(set(f)) < n
            C = [s for s in (frozenset(i for i in range(n) if b >> i & 1) for b in range(1 << n)) if is_chain(s, f)]
            if frozenset(range(n)) not in C or any(s & t not in C for s in C for t in C): return False, str(f)
    return True, f"all maps on 1-4 things ({noninv} not one-one): the system is a chain, common parts of chains are chains"
@claim("L33")
def _():
    M = 10; f = {a: min(a + 1, M) for a in range(1, M + 1)}
    def ch(a, rel):
        K = {a}
        while True:
            new = {f[x] for x in K} if rel == "read" else {x for x in f if f[x] in K}
            if new <= K: return K
            K |= new
    r, s = ch(3, "read"), ch(3, "swapped")
    return r == set(range(3, M + 1)) and s == {1, 2, 3}, "with successor the chain of 3 is 3,4,5,...; with a and phi(a) exchanged it is 1,2,3"

if __name__ == "__main__":
    for i, f in CH:
        ok, what = f()
        print(f"{i}\t{'PASS' if ok else 'FAIL'}\t{what}")
