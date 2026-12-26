"""Ledger checks for pages 98-101.  python -I -B checks/run_all.py   -> Lnn<TAB>PASS|FAIL<TAB>what was computed"""
import sys, os, itertools, random, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import *
P2 = itertools.product
R = []
def claim(f): R.append(f); return f
def cm(x): return "no countermodel" if x is None else f"countermodel with {x[0]} element(s): " + "; ".join(f"{k}={sorted(v)}" for k, v in sorted(x[1].items()))

# ---------- page 98: Darii
F2 = "((all x. (M(x) -> P(x))) & (ex x. (S(x) & M(x)))) -> (ex x. (S(x) & P(x)))"
F3 = "(ex x. (M(x) & ~P(x))) | (all x. (~S(x) | ~M(x))) | (ex x. (S(x) & P(x)))"
F4 = "all x. ex y. (~S(x) | ~M(x) | (M(y) & ~P(y)) | (S(y) & P(y)))"
R5, G5 = "~S | ~M | (P & ~P) | (S & P)", "~S | ~M | (M & ~P) | (S & P)"          # as read / repaired
R6, G6 = "~S | ~S | ((M | S) & (~P | S) & (M | P))", "~S | ~M | ((M | S) & (~P | S) & (M | P))"
def monadic(s, preds="MPS"):
    """Without equality a one-place sentence only sees WHICH of the 2^k kinds of thing occur: running through all
    non-empty sets of kinds decides it for every domain (a proof, not a sample)."""
    f = parse(s); kinds = list(P2((0, 1), repeat=len(preds)))
    for r in range(1, len(kinds) + 1):
        for T in itertools.combinations(kinds, r):
            if not holds(f, list(range(r)), {p: {(i,) for i, t in enumerate(T) if t[j]} for j, p in enumerate(preds)}, {}):
                return T
    return None
@claim
def L01(): x = monadic(F2); return x is None, "row 2 true for all 255 sets of kinds (decides every domain)"
@claim
def L02(): x = monadic(f"({F2}) <-> ({F3})"); return x is None, "row 2 <-> row 3 for all 255 sets of kinds"
@claim
def L03(): x = monadic(f"({F3}) <-> ({F4})"); return x is None, "row 3 <-> row 4 for all 255 sets of kinds"
ONE = "~S | ~M | (M & ~P) | (S & P)"   # row 4 with y the same thing as x, brackets (x),(y) dropped
@claim
def L04(): return equiv(R5, ONE), f"row 5 as read against row 4 for one thing; {counter(f'({R5}) <-> ({ONE})')}"
@claim
def L05(): return taut(R5), f"row 5 as read identical? counter {counter(R5)}; one-letter repairs that make it identical: {search5()}; letter for letter row 4 without its arguments: {[c for c in search5() if show(parse(rep5(c))) == show(parse(ONE))]}"
@claim
def L06(): return equiv(G5, ONE) and taut(G5), "row 5 with M & ~P: equals row 4 for one thing, and is identical"
def rep5(c):
    t = ["~S", "~M", "P", "~P", "S", "P"]; t[c[0] - 1] = c[1]
    return "{} | {} | ({} & {}) | ({} & {})".format(*t)
def search5():
    lits = ["S", "M", "P", "~S", "~M", "~P"]; out = []
    slots = ["~S", "~M", "P", "~P", "S", "P"]
    for i in range(6):
        for l in lits:
            t = slots[:]; t[i] = l
            if l != slots[i] and taut("{} | {} | ({} & {}) | ({} & {})".format(*t)): out.append((i + 1, l))
    return out
def search6():
    return [(i + 1, l) for i in (0, 1) for l in ("S", "M", "P", "~M", "~P")
            if taut(" | ".join(l if j == i else "~S" for j in (0, 1)) + " | ((M | S) & (~P | S) & (M | P))")]
@claim
def L07(): return taut(R6), f"row 6 as read identical? counter {counter(R6)}; one-letter repairs of the first two terms: {search6()}"
@claim
def L08(): return equiv(R5, R6), f"row 5 as read <-> row 6 as read; counter {counter(f'({R5}) <-> ({R6})')}"
@claim
def L09(): return equiv(G5, G6) and taut(G6) and equiv("(M & ~P) | (S & P)", "(M | S) & (~P | S) & (M | P)"), "both rows repaired: equivalent, identical; the bracket of row 6 is the product without the factor ~P | P"
@claim
def L10():  # rule used: (x)(Ey) one-place formula valid iff identical for one thing
    ks = list(P2((0, 1), repeat=2)); bad = n = 0
    for m in range(1 << 16):                       # all matrices over two predicates, x and y separate
        if bin(m).count("1") in (5, 11) or m % 7 == 0:   # a sample of about a third
            n += 1
            one = all(m >> (i * 4 + i) & 1 for i in range(4))
            allT = all(any(m >> (x * 4 + y) & 1 for y in T) for r in range(1, 5) for T in itertools.combinations(range(4), r) for x in T)
            bad += one != allT
    return bad == 0, f"{n} matrices over two predicates: valid everywhere iff identical for one thing; exceptions {bad}"

# ---------- pages 98-100: naming the things
key = lambda t: (max(t), t)
@claim
def L11(): return key((1, 1, 4)) > key((1, 3, 1)), "greatest number first, then first differing place: (1,1,4) comes after (1,3,1)"
@claim
def L12(): return key((1, 2, 3)) < key((1, 3, 1)), "(1,2,3) comes before (1,3,1)"
@claim
def L13():
    ex = lambda k: (k((1, 1, 4)) > k((1, 3, 1)) and k((1, 2, 3)) < k((1, 3, 1)))
    v = {"greatest,smaller": ex(key), "least,smaller": ex(lambda t: (min(t), t)), "greatest,larger": ex(lambda t: (max(t), tuple(-a for a in t))), "no first rule": ex(lambda t: t)}
    return v["greatest,smaller"] and sum(v.values()) == 1, f"rule variants meeting both examples: {[k for k in v if v[k]]}"
def model(n, rnd):
    """random relation A on n things with a pair (u,v) chosen for every triple"""
    ch = {t: (rnd.randrange(n), rnd.randrange(n)) for t in P2(range(n), repeat=3)}
    A = {t + w for t, w in ch.items()} | {tuple(rnd.randrange(n) for _ in range(5)) for _ in range(n ** 3)}
    return ch, A
def sat(A, D): return all(any(t + (u, v) in A for u in D for v in D) for t in P2(D, repeat=3))
def closed_check(m, trials=1500):
    rnd = random.Random(m); hit = bad = 0
    while hit < trials:
        n = m + rnd.randrange(1, 3); ch, A = model(n, rnd)
        for t in P2(range(m), repeat=3):               # force the hypothesis: pairs of the first m things stay inside
            w = (rnd.randrange(m), rnd.randrange(m)); A.add(t + w)
        hit += 1; bad += not sat(A, range(m))
    return bad, hit
@claim
def L14(): b, h = closed_check(1); return b == 0, f"pair of (1,1,1) equal to (1,1): formula true on the one thing alone, {h} random models, exceptions {b}"
@claim
def L15():
    s = set()
    for u, v in P2("abc", repeat=2):   # a is thing 1
        num = {"a": 1}
        for d in (u, v): num.setdefault(d, len(num) + 1)
        if v != "a" and v != u: s.add(num[v])
        if u != "a" and num[u] != 2: s.add("u")
    return s == {2, 3}, f"u not 1 always gets 2; a new v gets one of {sorted(s)}"
T = lambda k: sorted(P2(range(1, k + 1), repeat=3), key=key)
@claim
def L16():
    a = [t for t in T(6) if key((1, 1, 2)) <= key(t) <= key((3, 3, 3))]
    return set(a) == set(T(3)) - {(1, 1, 1)}, f"from 112 to 333 lie {len(a)} triples, all those of 1,2,3 except 111"
@claim
def L17(): b, h = closed_check(3, 200); return b == 0, f"only 1,2,3 used up to 333: formula true on three things, {h} random models, exceptions {b}"
@claim
def L18():
    ok = all([t for t in T(k + 2) if key((1, 1, 4)) <= key(t) <= key((k, k, k))] == [t for t in T(k) if max(t) >= 4] for k in range(4, 9)) and T(5)[27] == (1, 1, 4)
    return ok, "from 114 to kkk: exactly the triples with greatest number 4..k (k = 4..8); 114 follows 333 directly"
@claim
def L19():  # as read: otherwise the formula would be k-zaehlig IDENTICAL.  Test k=2: pairs stay inside, yet another table on the 2 things refutes it
    A = {t + (0, 0) for t in P2(range(2), repeat=3)}
    return not (sat(A, range(2)) and not sat(set(), range(2))), "k=2: the named table satisfies the formula, another table (A nowhere true) refutes it: satisfiable, not identical"
@claim
def L20(): b, h = closed_check(4, 100); return b == 0, f"same step with 'erfuellbar': k=4, {h} random models, exceptions {b}"
def naming(pair, first, stop):
    num = {first: 1}; inv = {1: first}; done = set(); used = [1]
    while len(num) < stop:
        nxt = [t for t in sorted(P2(range(1, len(num) + 1), repeat=3), key=key) if t not in done]
        if not nxt: break
        t = nxt[0]; done.add(t)
        for d in pair(*(inv[i] for i in t)):
            if d not in num: num[d] = len(num) + 1; inv[num[d]] = d; used.append(num[d])
    return num, used
@claim
def L21():
    EX = "all x. all y. all z. ex u. ex v. (R(x,u) & R(u,v) & ~R(x,x) & (R(x,y) & R(y,z) -> R(x,z)))"
    fin = satisfiable_upto(EX, 3)
    num, used = naming(lambda x, y, z: (max(x, y, z) + 2, max(x, y, z) + 5), 10, 14)
    return fin is None and used == list(range(1, 15)), "example: order without last thing, no model up to 3; naming in the whole numbers uses 1..14 without a gap"
@claim
def L22():
    rnd = random.Random(5); bad = 0; tot = 60; sizes = set()
    for _ in range(tot):
        n = rnd.randrange(3, 7); ch, A = model(n, rnd)
        num, _u = naming(lambda x, y, z: ch[(x, y, z)], 0, 99); inv = {v: k for k, v in num.items()}; m = len(num); sizes.add(m)
        A1 = {t for t in P2(range(1, m + 1), repeat=5) if tuple(inv[i] for i in t) in A}
        bad += not sat(A1, range(1, m + 1))
    return bad == 0, f"{tot} random finite models: the functions carried over to the numbers satisfy the formula, exceptions {bad} (numbers used {sorted(sizes)}); infinite case by the same argument"

# ---------- page 100: one-place formulas
def rsent(rnd, vars_, d):
    if d == 0 or (vars_ and rnd.random() < .25): return f"{rnd.choice('PQ')}({rnd.choice(vars_)})" if vars_ else f"(ex x0. {rnd.choice('PQ')}(x0))"
    r = rnd.random()
    if r < .45: v = f"x{len(vars_)}"; return f"({rnd.choice(['all', 'ex'])} {v}. {rsent(rnd, vars_ + [v], d - 1)})"
    if r < .55: return f"~({rsent(rnd, vars_, d - 1)})"
    return f"({rsent(rnd, vars_, d - 1)} {rnd.choice(['&', '|', '->', '<->'])} {rsent(rnd, vars_, d - 1)})"
@claim
def L23():
    rnd = random.Random(3); bad = 0; N = 1500
    for _ in range(N):
        s = parse(rsent(rnd, [], 6)); n = rnd.randrange(5, 8); ty = [rnd.randrange(4) for _ in range(n)]; cl = sorted(set(ty))
        I = lambda L: {"P": {(i,) for i, t in enumerate(L) if t & 1}, "Q": {(i,) for i, t in enumerate(L) if t & 2}}
        bad += holds(s, range(n), I(ty), {}) != holds(s, range(len(cl)), I(cl), {})
    return bad == 0, f"{N} random sentences in P,Q on 5-7 things: same value on the classes (at most 4 things); exceptions {bad}"
@claim
def L24():
    pairs = [(a, 7 ^ a) for a in range(4)]; bad = 0      # toy: two finite and one infinite domain; a formula = set of (domain)s where true
    for r in range(5):
        for fam in itertools.combinations(pairs, r):
            fs = [f for p in fam for f in p]
            bad += all(not f or f & 3 for f in fs) != all(f & 3 != 3 or f == 7 for f in fs)
    return bad == 0, f"the two forms of the theorem agree for all 16 families closed under negation; exceptions {bad}"
@claim
def L25(): 
    c = [len(set(P2((0, 1), repeat=k))) for k in range(1, 9)]; return c == [2 ** k for k in range(1, 9)], f"distributions of values for k=1..8: {c}"
@claim
def L26():
    s = "(ex x. (P(x) & Q(x))) & (ex x. (P(x) & ~Q(x))) & (ex x. (~P(x) & Q(x))) & (ex x. (~P(x) & ~Q(x)))"
    return satisfiable_upto(s, 3) is None and satisfiable_upto(s, 4)[0] == 4, "k=2: a formula satisfiable with 4 = 2^k things and not with 3: 2^k as bound suffices (L23) and cannot be lowered"

# ---------- page 101: Ackermann, (Ex)(y)
# one predicate A; row index = bits (A(x,x), A(y,y), A(x,y), A(y,x)); a matrix = set of rows where it is true (16 bits)
def rowsets(n):
    out = set()
    for bits in range(1 << (n * n)):
        g = lambda i, j: bits >> (i * n + j) & 1
        ms = set()
        for x in range(n):
            m = 0
            for y in range(n): m |= 1 << (g(x, x) | g(y, y) << 1 | g(x, y) << 2 | g(y, x) << 3)
            ms.add(m)
        out.add(frozenset(a for a in ms if not any(b != a and b & a == b for b in ms)))
    return out
def reduced(M):
    r = 0
    for d in range(4):
        rows = [d | e << 2 for e in range(4)]
        if all(M >> q & 1 for q in rows): r |= sum(1 << q for q in rows)
    return r
CACHE = {}
def compare(n):
    if n not in CACHE:
        rs = rowsets(n); val = [all(any(m & M == m for m in s) for s in rs) for M in range(1 << 16)]
        CACHE[n] = (sum(val), [M for M in range(1 << 16) if val[M] and not val[reduced(M)]], sum(1 for M in range(1 << 16) if val[reduced(M)] and not val[M]))
    return CACHE[n]
@claim
def L27(): v, b, c = compare(4); return not b and not c, f"all 65536 matrices in one predicate, 4 things: {v} valid; reduced one not valid in {len(b)} cases; converse exceptions {c}"
@claim
def L28():
    # step of the general proof: in a table of partners y(x) != x every 2-cycle can be opened when there are 4 or more things
    def ok(n):  # two kinds s,t, each needing the other as partner; want n unordered pairs {x,y(x)} all different
        for k in range(1, n):
            ty = [0] * k + [1] * (n - k)
            for y in P2(range(n), repeat=n):
                if all(ty[y[x]] != ty[x] for x in range(n)) and len({frozenset((x, y[x])) for x in range(n)}) == n: return True
        return False
    r = {n: ok(n) for n in (2, 3, 4, 5)}; return r == {2: False, 3: False, 4: True, 5: True}, f"two alternating kinds can be refuted without conflict for n: {r} - why 4 is the bound"
@claim
def L29():
    r = {n: len(compare(n)[1]) for n in (1, 2, 3)}; return all(r.values()), f"one predicate, matrices valid there whose reduced formula is not: {r}"
F9 = "ex x. all y. (F(x,y) | ~F(y,x))"
@claim
def L30(): return valid_upto(F9, 2) is None and valid_upto(F9, 3) is not None, "valid for 1 and 2 things; 3 things: " + cm(valid_upto(F9, 3))
@claim
def L31(): x = valid_upto("ex x. all y. (~F(x,y) | ~F(y,x))", 2); return x is not None, "alternative (bar on the first F too) refuted: " + cm(x)
def two(n, p, q, tight=False):
    """(Ex)(y)[(Axx v -Ayy v Axy v -Ayx) & (Bxx v -Byy v pxy v -qyx)], every table; tight: & binds before v"""
    cells = list(P2(range(n), repeat=2)); D = range(n); N = 1 << (n * n); pos = lambda i, j: i * n + j
    for a in range(N):
        for b in range(N):
            t = {"A": a, "B": b}; g = lambda Z, i, j: t[Z] >> pos(i, j) & 1
            for x in D:
                for y in D:
                    l = g("A", x, x) or not g("A", y, y) or g("A", x, y); m = not g("A", y, x)
                    r = not g("B", y, y) or g(p, x, y) or not g(q, y, x); k = g("B", x, x)
                    if not ((l or (m and k) or r) if tight else ((l or m) and (k or r))): break
                else: break
            else: return {Z: [c for c in cells if g(Z, *c)] for Z in "AB"}
    return None
def cyc4(p, q):
    e = {(0, 1), (1, 2), (2, 3), (3, 0)}; A = {(j, i) for i, j in e} | {(0, 0), (2, 2)}; B = {(j, i) for i, j in e} | {(1, 1), (3, 3)}; t = {"A": A, "B": B}
    return any(all(((x, x) in A or (y, y) not in A or (x, y) in A or (y, x) not in A) and ((x, x) in B or (y, y) not in B or (x, y) in t[p] or (y, x) not in t[q]) for y in range(4)) for x in range(4))
@claim
def L32():
    c = [two(n, "A", "A") for n in (1, 2, 3)]; four = cyc4("A", "A")
    return c == [None] * 3 and not four, "valid for 1, 2, 3 things (all tables); 4 things: countermodel (4-cycle, kinds alternating)"
@claim
def L33(): c = {n: two(n, "B", "B") for n in (2, 3)}; return any(c.values()), f"alternative row 11 with B(x,y), -B(y,x) refuted, by size of domain: {c}"
@claim
def L34(): c = {pq: next((n for n in (1, 2, 3) if two(n, *pq)), None) for pq in ("AB", "BA")}; return not any(c.values()), f"row 11 with only one of the two letters A: smallest refuting domain {c}"
@claim
def L35():
    x = valid_upto("ex x. all y. ((A(x,x) | ~A(y,y)) & (B(x,x) | ~B(y,y)))", 2); return x is not None, "reduced formula of rows 10-11 not valid: " + cm(x) + " - so the formula is a counterexample for 3 things"
@claim
def L36(): return two(3, "A", "A", True) is None and not cyc4("A", "A"), "with & binding before v also valid for 3 things: the bracketing is not decided by this claim"
F13 = "ex x. ex y. (~(x = y) & all z. (A(x) & A(y) -> A(z)))"
F14 = "(ex x. ex y. (A(x) & A(y) & ~(x = y))) -> (all z. A(z))"
v = lambda f, n: next((0 for dom, I, e in __import__("logic")._structures(parse(f), n, 10 ** 6) if not holds(f, dom, I, e)), 1)
@claim
def L37(): r = [v(F13, n) for n in range(1, 9)]; return r == [0] + [1] * 7, f"row 13 valid (1) or not (0) for 1..8 things: {r}"
@claim
def L38(): r = [v(F14, n) for n in range(1, 9)]; return r == [1, 1] + [0] * 6, f"row 14 valid or not for 1..8 things: {r}"
@claim
def L39():
    # first formalisation: row 14 alone is meant, for every domain of at least and also of at most two things -> refuted at 3
    first = all(v(F14, n) for n in range(1, 7))
    second = all(v(F13, n) for n in range(2, 7)) and all(v(F14, n) for n in (1, 2))   # each formula with its own bound
    return second, f"first formalisation (row 14 for both bounds) {'PASS' if first else 'FAIL at 3 things'}; second (row 13: at least 2, row 14: at most 2) {'PASS' if second else 'FAIL'}; for exactly 2 things both hold"

if __name__ == "__main__":
    for f in R:
        t = time.time(); ok, note = f()
        print(f"{f.__name__}\t{'PASS' if ok else 'FAIL'}\t{note}", flush=True)
        if len(sys.argv) > 1: print(f"   {time.time() - t:.1f}s")
