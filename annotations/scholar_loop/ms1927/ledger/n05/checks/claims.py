"""Claims of pages 34-38.  Each function returns (ok, what was computed)."""
import sys, os, itertools as it
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import parse, holds, valid_upto, satisfiable_upto, follows

# ---------- helpers: subsets as bitmasks ----------
def bits(s): return [i for i in range(s.bit_length()) if s >> i & 1]
def maps(n): return it.product(range(n), repeat=n)
def pmaps(n): return it.product([None] + list(range(n)), repeat=n)          # partial maps
def closed(f, s): return all(f[x] is None or s >> f[x] & 1 for x in bits(s))
def chain(f, a):                                                            # intersection of all chains containing a
    k = (1 << len(f)) - 1
    for s in range(1 << len(f)):
        if s >> a & 1 and closed(f, s): k &= s
    return k
def inj(f):
    v = [y for y in f if y is not None]; return len(v) == len(set(v))
def F_all(n):                                                               # every relation F, as successor masks
    return it.product(range(1 << n), repeat=n)
def phi_rows(F):
    """Phi(m,.) by the definition of p. 37: n has every P that m has and that F hands on (all P tried)."""
    n = len(F); full = (1 << n) - 1; rows = [full] * n
    for P in range(1 << n):
        if all(not (F[a] & ~P) for a in range(n) if P >> a & 1):
            for m in range(n):
                if P >> m & 1: rows[m] &= P
    return rows
def closure(F, m):                                                          # reached from m by steps F, m included
    s = 1 << m
    while True:
        t = s
        for a in bits(s): t |= F[a]
        if t == s: return s
        s = t
def transpose(F): return tuple(sum(1 << a for a in range(len(F)) if F[a] >> b & 1) for b in range(len(F)))
_c = {}
def RELS():
    if not _c: _c["r"] = [(F, phi_rows(F)) for n in (1, 2, 3, 4) for F in F_all(n)]
    return _c["r"]
def equinum(A, B):                                                          # a one-one map of A onto B exists (searched)
    a, b = bits(A), bits(B)
    return any(set(p) == set(b) for p in it.permutations(b, len(a))) if len(a) <= len(b) else False
def step(P, Q):                                                             # p. 36 r16-r17, literally
    n = max(P.bit_length(), Q.bit_length(), 1)
    return any(Q >> x & 1 and all((P >> y & 1) == (y != x and Q >> y & 1) for y in range(n)) for x in range(n))
def frege(N):
    """Things 0..N; numbers are kinds of predicates over the things (0..N+1); F by p. 36 r19-r21, over all P, Q."""
    size = [len(bits(s)) for s in range(1 << (N + 1))]; F = set()
    for Q in range(1 << (N + 1)):
        for P in range(1 << (N + 1)):
            if size[Q] - size[P] in (0, 1, 2) and step(P, Q): F.add((size[P], size[Q]))
    return F
_f = {}
def FREGE(N=5):
    if N not in _f:
        F = frege(N); succ = tuple(sum(1 << b for (a, b) in F if a == m) for m in range(N + 2))
        _f[N] = (F, phi_rows(succ))
    return _f[N]
def none(x): return x is None

# ---------- page 34 ----------
def L01():
    return all(closed(f, (1 << n) - 1) for n in range(1, 5) for f in maps(n)), "all maps on 1-4 things: the whole system is closed"
def L02():
    for n in range(1, 5):
        for f in maps(n):
            ch = [s for s in range(1 << n) if closed(f, s)]
            if any(s & t not in ch for s in ch for t in ch): return False, f"{f}"
            for a in range(n):
                k = chain(f, a)
                if not (k in ch and k >> a & 1 and k == closure(tuple(1 << y for y in f), a)): return False, f"{f},{a}"
    return True, "all maps on 1-4 things: chain of a = least chain with a = {a, f(a), ...}"
def L03():
    c = [f for n in range(1, 6) for f in maps(n) if inj(f) and len(set(f)) < n]
    return not c, "no map on 1-5 things is one-one onto a proper part"
def L04():
    ok = all(any(all(a != f[b] for b in range(n)) for a in range(n)) == (len(set(f)) < n) for n in range(1, 6) for f in maps(n))
    return ok, "maps on 1-5 things: such an a exists exactly when the image is a proper part"
def _peano(want):
    seen = 0
    for n in range(1, 6 if want != 4 else 5):
        for f in pmaps(n):
            if not inj(f): continue
            for a in range(n):
                if a in f: continue
                seen += 1; k = chain(f, a); K = bits(k)
                img = [f[x] for x in K if f[x] is not None]
                if want == 3 and len(img) != len(set(img)): return False, (f, a)
                if want == 2 and [x for x in K if x not in img] != [a]: return False, (f, a)
                if want == 4 and any(s & k == s and s >> a & 1 and closed(f, s) and s != k for s in range(1 << n)): return False, (f, a)
    return True, seen
def L05():
    ok, c = _peano(3)
    need = any(len({f[x] for x in bits(chain(f, a))}) < len(bits(chain(f, a))) and a not in f for f in maps(3) for a in range(3))
    g = follows(["Bmn & Bxm & Byn -> E", "~E"], "~(Bxm & Byn & Bmn)")       # ground form: equal images, one-one, different things
    return ok and need and g, f"partial one-one maps on 1-5 things ({c} cases) and ground deduction; fails without one-one"
def L06():
    """as first written: from 'a is no f(b)' alone, for any chain with a: exactly one member of it follows on none"""
    for n in range(1, 5):
        for f in pmaps(n):
            for a in range(n):
                if inj(f) and a not in f:
                    for s in range(1 << n):
                        if s >> a & 1 and closed(f, s):
                            img = [f[x] for x in bits(s)]
                            if [x for x in bits(s) if x not in img] != [a]: return False, f"chain {bits(s)}, map {f}, a={a}: a second thing without predecessor"
    return True, ""
def L39():
    ok, c = _peano(2); return ok, f"with K least chain: a is the only thing in K without predecessor ({c} cases, 1-5 things)"
def L07():
    ok, c = _peano(4)
    tot = all(not (s & k == s and s >> a & 1 and closed(f, s) and s != k) for n in range(1, 5) for f in maps(n) for a in range(n) for k in [chain(f, a)] for s in range(1 << n))
    return ok and tot, "all maps on 1-4 things: a closed part of K with a is K (neither one-one nor a outside the image is needed)"
def L08():
    w = "(all x. ex y. R(x,y) & T(y)) -> ex x. all y. ~R(y,x)"
    s1 = "(all x. all y. (R(x,y) -> T(y))) & (ex x. ~T(x)) -> ex x. all y. ~R(y,x)"
    return none(valid_upto(s1, 3)) and not none(valid_upto(w, 3)), \
        "values are thoughts, some thing is no thought => some thing is no value: no countermodel up to 3; fails without the second premise"
def _dedekind(direction):
    """things = chain of a non-thought, cut off at N: thing i+1 is the thought of thing i.  Letters as on the row."""
    N = 8; thought_of = {i: i + 1 for i in range(N)}                        # object -> thought of it
    phi = thought_of if direction == "object a" else {t: o for o, t in thought_of.items()}
    objects = set(range(N)); everywhere = all(o in phi for o in objects)
    values_are_thoughts = all(v in thought_of.values() for v in phi.values())
    return everywhere and values_are_thoughts
def L09():
    lit = _dedekind("thought a")
    return lit, "a a thought, f(a) its object: f is not defined on every object and takes a value that is no thought"
def L10():
    return _dedekind("object a") and not _dedekind("thought a"), "a the object, f(a) the thought: defined on all objects, all values thoughts; the literal reading fails"

# ---------- page 35 ----------
def L11():
    two = [("even prime", lambda x: x % 2 == 0 and x > 1 and all(x % d for d in range(2, x))), ("x+x=xx, x not 0", lambda x: x and x + x == x * x), ("successor of 1", lambda x: x == 2)]
    e = [[x for x in range(0, 400) if p(x)] for _, p in two]
    pts = list(it.product(range(4), repeat=2)); ok = True; cnt = 0
    cr = lambda u, v: u[0] * v[1] - u[1] * v[0]; d = lambda p, q: (q[0] - p[0], q[1] - p[1])
    for A, B, C, D in it.permutations(pts, 4):
        if any(cr(d(p, q), d(p, r)) == 0 for p, q, r in it.combinations((A, B, C, D), 3)): continue
        p1 = cr(d(A, B), d(D, C)) == 0 and cr(d(B, C), d(A, D)) == 0
        p2 = (A[0] + C[0], A[1] + C[1]) == (B[0] + D[0], B[1] + D[1])
        p3 = d(A, B) == d(D, C)
        cnt += p1; ok &= p1 == p2 == p3
    return ok and e[0] == e[1] == e[2] == [2], f"3 definitions of 2 agree below 400; 3 of the parallelogram agree on a 4x4 grid ({cnt} cases)"
def L12():
    S = range(16); R = {(a, b) for a in S for b in S if equinum(a, b)}
    ok = all((a, a) in R for a in S) and all((b, a) in R for a, b in R) and all((a, c) in R for a, b in R for c in S if (b, c) in R)
    return ok, "all predicates on 4 things, one-one maps searched: reflexive, symmetric, transitive"
def _ext(): return {B: frozenset(C for C in range(16) if equinum(C, B)) for B in range(16)}
def L13():
    E = _ext(); return all(B in E[B] for B in E) and all((C in E[B]) == (E[C] == E[B]) for B in E for C in E), "4 things: 'equinumerous with B' holds of B and of exactly the concepts of the same number"
def L14():
    E = _ext(); return any(B != G and E[B] == E[G] for B in E for G in E) and all((E[B] == E[G]) == equinum(B, G) for B in E for G in E), \
        "4 things: 'equinumerous with B' and 'with G' have one extension exactly when B, G are equinumerous, also for B other than G"

# ---------- page 36 ----------
def L15():
    E = _ext(); return len(set(E.values())) == 5 and all((E[B] == E[C]) == equinum(B, C) for B in E for C in E), "4 things: 16 concepts give 5 extensions, equal exactly for equinumerous concepts"
def _sat(s, size):
    f = parse(s)
    for n in range(1, 5):
        for P in range(1 << n):
            if holds(f, list(range(n)), {"P": {(i,) for i in bits(P)}}, {}) != size(len(bits(P))): return False
    return True
def L16(): return _sat("~(ex x. P(x))", lambda k: k == 0) and all(equinum(P, 0) == (P == 0) for P in range(16)), "1-4 things: true exactly of predicates with 0 things (= equinumerous with the empty set, the struck wording)"
def L17():
    s = "ex x. all y. ((P(y) -> y = x) & (y = x -> P(y)))"
    return _sat(s, lambda k: k == 1) and not _sat("ex x. ((P(x) -> x = x) & (x = x -> P(x)))", lambda k: k == 1) and not _sat("ex x. all y. (P(y) -> y = x)", lambda k: k == 1), \
        "1-4 things: true exactly of predicates with 1 thing; the struck x for y, or 'nur dann' alone, fails"
def _L18_first():
    for P in range(16):
        for Q in range(16):
            if step(P, Q) != (len(bits(Q)) == len(bits(P)) + 1): return False, f"P={bits(P)}, Q={bits(Q)}: numbers {len(bits(P))},{len(bits(Q))} but P is not Q less one thing"
    return True, ""
def L18():
    ok = all((len(bits(Q)) == len(bits(P)) + 1) == any(step(p, q) for p in range(16) if equinum(p, P) for q in range(16) if equinum(q, Q)) for P in range(16) for Q in range(16))
    d = all(len(bits(Q)) == len(bits(P)) + 1 for P in range(16) for Q in range(16) if step(P, Q))
    first = _L18_first()[1]
    return ok and d, f"(first version, P and Q themselves: {first}) 4 things: for some predicates of these numbers <=> number of Q = number of P + 1; the condition on P, Q themselves is sufficient"
def L19():
    def z(k, P, n):
        if k == 0: return P == 0
        return any(step(p, P) and z(k - 1, p, n) for p in range(1 << n))
    ok = all(z(k, P, 4) == (len(bits(P)) == k) for k in range(5) for P in range(16))
    one = parse("ex x. all y. ((P(y) -> y = x) & (y = x -> P(y)))")
    ok1 = all(z(1, P, 4) == holds(one, list(range(4)), {"P": {(i,) for i in bits(P)}}, {}) for P in range(16))
    return ok and ok1, "4 things: 0-numbered and 'next' give k-numbered = k things for k up to 4; 1-numbered agrees with its own definition"
def L20():
    r = [all(not any(step((1 << n) - 1, Q) for Q in range(1 << n)) for _ in [0]) for n in range(1, 6)]
    F = {(len(bits(P)), len(bits(Q))) for P in range(16) for Q in range(16) if step(P, Q)}
    return all(r) and 4 not in {a for a, b in F}, "countermodel to 'every number has a next one': 1-5 things, the number of all things has none"
def L21():
    F, _ = FREGE(5)
    return F == {(k, k + 1) for k in range(6)} and (1, 0) not in F, "6 things, all P, Q tried: F = {(m,n): n = m+1}: n follows m, not m n; one next number, one preceding, 0 follows none"
def L22():
    # removing one thing from equinumerous predicates leaves equinumerous ones
    ok = all(equinum(P & ~(1 << x), Q & ~(1 << y)) for P in range(32) for Q in range(32) if equinum(P, Q) for x in bits(P) for y in bits(Q))
    ok2 = all(equinum(P | 1 << x, Q | 1 << y) for P in range(16) for Q in range(16) if equinum(P, Q) for x in range(5) if not P >> x & 1 for y in range(5) if not Q >> y & 1)
    return ok and ok2, "5 things: taking away (adding) one thing on both sides keeps equinumerosity, so F is one-one and one-valued"

# ---------- page 37 ----------
def L23():
    return all(r[m] == closure(F, m) for F, r in RELS() for m in range(len(F))), "all relations F on 1-4 things, all P: Phi(m,n) <=> n is m or is reached from m by steps F"
def _neg_rows(F):       # 'P -' taken as a negated P in the premise of the hereditary clause
    n = len(F); full = (1 << n) - 1; rows = [full] * n
    for P in range(1 << n):
        if all(not (F[a] & ~P) for a in range(n) if not P >> a & 1):
            for m in range(n):
                if P >> m & 1: rows[m] &= P
    return rows
def L24():
    bad = next(((F, r, _neg_rows(F)) for F, r in RELS() if _neg_rows(F) != r), None)
    return bad is None, f"with the minus as a negation of P the relation is not that of p. 37: F={bad[0]} gives rows {bad[2]} for {bad[1]}"
def L40():
    return L23()[0] and L25()[0], "without the minus: Phi is the chain relation of F and agrees with the converse wording of r07-r08"
def L25():
    for F, r in RELS():
        T = transpose(F)
        for n in range(len(F)):
            if sum(1 << m for m in range(len(F)) if r[m] >> n & 1) != closure(T, n): return False, f"{F}"
    return True, "all F on 1-4 things: 'm in the series ending with n' (backwards from n) = 'n in the series beginning with m'"
def L26():
    F, r = FREGE(5)
    return r[0] == (1 << 7) - 1 and OMEGA()[0], "Frege's model with 6 things: Phi(0,n) for 0..6; not for a number w with F(w,w) only (infinite)"
def OMEGA():
    k = 5; w = k + 1                                                        # 0..5 and w; less one thing, w stays w
    F = tuple([1 << (i + 1) for i in range(k)] + [0, 1 << w]); r = phi_rows(F)
    below = [m for m in range(k + 2) if r[m] >> w & 1]
    return (not r[0] >> w & 1), below, F
def theorem(N, rel="F(n,a)", start=0, of="m"):
    F, r = FREGE(N); out = []
    for n in range(N + 1):
        if not r[start] >> n & 1: continue
        s = [m for m in range(N + 1) if (r[m] >> n & 1 if of == "m" else r[n] >> m & 1)]; a = len(s)
        out.append((n, a) in F if rel == "F(n,a)" else (a, n) in F)
    return all(out) and len(out) > 0
def L27():
    ok = all(theorem(N) for N in range(1, 6)); alt = [theorem(5, rel="F(a,n)"), theorem(5, of="n")]
    _, below, F = OMEGA(); hyp = not (F[6] >> len(below) & 1)
    return ok and not any(alt) and hyp, "Frege's model with 2-6 things, F and Phi computed from their definitions: F(n,a) for every finite n; F(a,n) fails; fails for infinite n"
def L28():
    k = 0
    for F, r in RELS():
        n = len(F); T = transpose(F)
        if any(len(bits(t)) > 1 for t in T): continue                       # F one-one
        k += 1
        for a in range(n):
            for b in bits(F[a]):
                if any((r[m] >> b & 1) != ((r[m] >> a & 1) or m == b) for m in range(n)): return False, f"{F}"
    bad = any((r[m] >> b & 1) != ((r[m] >> a & 1) or m == b) for F, r in RELS() for a in range(len(F)) for b in bits(F[a]) for m in range(len(F)))
    return bad and k > 0, f"{k} one-one relations on 1-4 things: Phi(m,b) <=> Phi(m,a) or m=b when F(a,b); fails if F is not one-one"
def L29():
    k = 0; dropped = False
    for F, r in RELS():
        T = transpose(F); one = all(len(bits(t)) <= 1 for t in T)
        for z in range(len(F)):
            loop = any(r[p] >> n & 1 and r[n] >> p & 1 and F[p] >> n & 1 for n in bits(r[z]) for p in range(len(F)))
            if one and not T[z]:
                k += 1
                if loop: return False, f"{F},{z}"
            elif loop: dropped = True
    return dropped, f"{k} cases on 1-4 things: F one-one, 0 follows none => no finite n has F(p,n) and Phi(n,p); fails without the premises"
def L30():
    F, r = FREGE(5)
    def ok(of):
        for n in range(5):
            s = sum(1 << m for m in range(6) if (r[m] >> n & 1 if of == "m" else r[n] >> m & 1))
            e = [C for C in range(64) if len(bits(C)) == len(bits(s))]
            if len(bits(s)) != n + 1 or not any(step(P, C) and len(bits(P)) == n for C in e for P in range(64)): return False
        return True
    return ok("m") and not ok("n"), "6 things: the predicate Phi(.,n) of m has the number after n; as a predicate of n (Phi(m,.)) it has not"
def L31():
    return all(len(set(range(0, n + 1))) == n + 1 for n in range(500)) and all(step((1 << n) - 1, (1 << (n + 1)) - 1) for n in range(60)), "count for n < 500; {0..n} is next after {0..n-1} for n < 60, starting with the empty set"
def L32():
    F, r = FREGE(5); have = all(any((n, a) in F for a in range(7)) for n in range(6)); top = not any((6, a) in F for a in range(8))
    return have and top, "6 things: every number that is a thing (0-5) has a next one; the number of all things has none, so it is used that numbers are things"
def L33():
    a = b = 0
    for F, r in RELS():
        n = len(F)
        for E in range(1 << n):
            if all(not (F[x] & ~E) for x in bits(E)):
                for z in bits(E):
                    if r[z] & ~E: return False, f"{F}"
                    if E != (1 << n) - 1: b += 1
    return b > 0, "all F on 1-4 things, all E: E(0), E handed on by F => E(n) for every n with Phi(0,n); not for all n without 'finite'"
def L34():
    ok = all(phi_rows(tuple(1 << y for y in f))[m] == chain(f, m) for n in range(1, 5) for f in maps(n) for m in range(n))
    no = all(transpose(tuple(phi_rows(tuple(1 << y for y in f))))[m] == chain(f, m) for n in range(1, 4) for f in maps(n) for m in range(n))
    return ok and not no, "all maps on 1-4 things, F(a,b) := b is the image of a: {n: Phi(m,n)} = chain of m; {n: Phi(n,m)} is not"

# ---------- page 38 ----------
def _orbit_distinct(f, a):
    seen = []; x = a
    while x is not None:
        if x in seen: return False
        seen.append(x); x = f[x]
    return True
def L35():
    ok = all(_orbit_distinct(f, a) for n in range(1, 6) for f in pmaps(n) if inj(f) for a in range(n) if a not in f)
    n1 = any(not _orbit_distinct(f, a) for f in pmaps(3) if inj(f) for a in range(3))
    n2 = any(not _orbit_distinct(f, a) for f in pmaps(3) for a in range(3) if a not in f)
    return ok and n1 and n2, "one-one (partial) maps on 1-5 things, a no value: a, f(a), f(f(a)), ... all different; fails if a is a value or f not one-one"
def L36():
    nums = [0]
    for k in range(1, 40):
        new = len(set(nums))                                                # number of the set of the numbers so far
        if new in nums or new != k: return False, f"{k}"
        nums.append(new)
    return equinum(0, 0) and not equinum(1, 0) and not equinum(3, 1), "{0} has 1, {0,1} has 2, ...: 40 steps, each number new; 0, 1, 2 different because not equinumerous"
def L37():
    s = "(ex n. all m. G(n,m)) & (all x. ~G(x,x))"
    return none(satisfiable_upto(s, 4)) and follows(["Gnn", "~Gnn"], "A & ~A") and not none(satisfiable_upto("(ex n. all m. (m = n | G(n,m))) & (all x. ~G(x,x))", 3)), \
        "a number exceeding all numbers would exceed itself: no model with 1-4 numbers, and by instance; 'all others' would be consistent"
def L38():
    fin, below, F = OMEGA(); return fin, "in the model with an infinite number w (F(w,w) only) Phi(0,w) fails: the number of all finite numbers is not finite"
