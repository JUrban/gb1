"""Referee's own checks (no code of the first reader).  python -I -B checks/run_all.py"""
import itertools, random

Z = ("0",)
def S(t): return ("s", t)
def num(n): return Z if n == 0 else S(num(n - 1))
def eq(a, b): return ("eq", a, b)
def NOT(a): return ("not", a)
def IMP(a, *r): return a if not r else ("imp", a, IMP(*r))
def AND(a, b): return NOT(IMP(a, NOT(b)))
def OR(a, b): return IMP(NOT(a), b)
def EX(x, B): return ("E", x, B)
def V(x): return ("v", x)
FALSE = eq(Z, S(Z))

# ---------- propositional consequence; equations and (Ex)B are the prime formulas
def simp(F, a, v):
    if F is True or F is False: return F
    if F == a: return v
    if F[0] == "not":
        g = simp(F[1], a, v)
        return (not g) if g is True or g is False else NOT(g)
    if F[0] == "imp":
        p, q = simp(F[1], a, v), simp(F[2], a, v)
        if p is False or q is True: return True
        if p is True: return q
        if q is False: return NOT(p)
        return ("imp", p, q)
    return F
def first(F):
    return first(F[1]) if F[0] in ("not", "imp") else F
def sat(fs):
    out = []
    for f in fs:
        if f is False: return False
        if f is not True: out.append(f)
    if not out: return True
    for f in out:
        if f[0] not in ("not", "imp"): return sat([simp(g, f, True) for g in out])
        if f[0] == "not" and f[1][0] not in ("not", "imp"): return sat([simp(g, f[1], False) for g in out])
    a = first(min(out, key=lambda f: len(repr(f))))
    return sat([simp(g, a, True) for g in out]) or sat([simp(g, a, False) for g in out])
def follows(P, c): return not sat(list(P) + [NOT(c)])

# ---------- E6: five places of A, A = (a) a' not 0
def G6(a2, a3, F, E): return AND(IMP(F, a2), OR(AND(F, E), NOT(a3)))
L = lambda n: eq(V(n), V(n))                      # a letter
Ba, Ba1 = L("Ba"), L("Ba1")
def three(a, F, E): return IMP(IMP(a[0], Ba1), IMP(E, Ba1, Ba), IMP(NOT(F), Ba), G6(a[1], a[2], F, E), Ba)
def seven(a, F, N): return IMP(IMP(G6(a[1], a[2], F, F_E[1]), a[3]), IMP(F, N), IMP(a[4], N), N)
F_E = [None, None]
def partitions(k):
    if k == 0: yield (); return
    for q in partitions(k - 1):
        for c in range(max(q, default=-1) + 2): yield q + (c,)
def good_splits(F, E, N):
    F_E[:] = [F, E]
    res = []
    for q in partitions(5):
        a = [L("A%d" % c) for c in q]
        if follows([], three(a, F, E)) and follows([], seven(a, F, N)): res.append(q)
    return res
def forced(res): return all(q[0] == q[1] == q[2] == q[3] for q in res)

def run_E6(F, E, N, cls, rounds=30):
    """lists for the classes of cls over the numerical E6; returns (ended, lists, wrong formulas)"""
    ls = {c: {0} for c in cls}                     # an empty list counts as {0}
    got = {c: set() for c in cls}
    for _ in range(rounds):
        rule = ls[cls[3]]                          # the eigenvariable a runs over the list of the rule's A
        got[cls[0]] |= {a + 1 for a in rule}
        new = {c: (set(got[c]) or {0}) for c in cls}
        if new == ls: break
        ls = new
    else:
        return False, ls, None
    def A(i):
        f = None
        for z in sorted(ls[cls[i]]):
            g = NOT(eq(num(z + 1), Z)); f = g if f is None else AND(f, g)
        return f
    def val(F_):
        if F_[0] == "eq": return F_[1] == F_[2]
        if F_[0] == "not": return not val(F_[1])
        return (not val(F_[1])) or val(F_[2])
    bad = []
    for z in sorted(ls[cls[3]]):
        B, B1 = NOT(eq(num(z + 1), Z)), NOT(eq(num(z + 2), Z))
        G = G6(A(1), A(2), F, E)
        for name, f in (("1", IMP(A(0), B1)), ("2a", IMP(E, B1, B)), ("2b", IMP(NOT(F), B)),
                        ("3", IMP(IMP(A(0), B1), IMP(E, B1, B), IMP(NOT(F), B), G, B))):
            if not val(f): bad.append(name)
    for name, f in (("6a", IMP(F, N)), ("6b", IMP(A(4), N)), ("7", IMP(IMP(G6(A(1), A(2), F, E), A(3)), IMP(F, N), IMP(A(4), N), N))):
        if not val(f): bad.append(name)
    return True, ls, bad

T0 = eq(Z, Z); T1 = eq(S(Z), S(Z)); T2 = eq(num(2), num(2))
SPLIT = (0, 0, 1, 1, 1)

def J01():
    r = good_splits(T0, T0, T0)
    return SPLIT in r and not forced(r), "E6 as written (F, E, N all 0=0): %d splittings keep (3) and (7); A1,A2 apart from A3,A4,A5 is one (so the claim 'A1 to A4 are one' is false there)" % len(r)
def J02():
    ended, ls, bad = run_E6(T0, T0, T0, SPLIT)
    return ended and bad == [], "E6 as written with that splitting: the lists close (%s, %s), no wrong starting formula" % (sorted(ls[0]), sorted(ls[1]))
def J03():
    r = good_splits(T0, T1, T2)
    ended = run_E6(T0, T1, T2, (0,) * 5)[0]
    return forced(r) and not ended, "E6 mended (F: 0=0, E: 0'=0', N: 0''=0''): all %d surviving splittings have A1-A4 one; lists do not close in 30 rounds" % len(r)
def J04():
    a, b = good_splits(T0, T0, T1), good_splits(T0, T1, T1)
    return (not forced(a)) and forced(b), "which formulas must differ: E=F (N other) leaves a splitting; E other than F (N=E) forces A1-A4 one"

# ---------- E2 with one list for (x), one for (Ew) and the rule's (Ew)
def J05():
    sets = [set(c) for r in range(1, 9) for c in itertools.combinations(range(8), r)]
    n = 0
    for X in sets[::1]:
        for Y in sets:
            first_ = all(x + 1 in Y for x in X)
            A = all(any(w == x + 1 for w in Y) for x in X)
            third = all((not A) or y + 1 in Y for y in Y)
            if first_ and third: return False, "E2 has a solution %s %s" % (X, Y)
            n += 1
    return True, "E2, lines 1 and 3 expanded by hand: no non-empty X, Y inside {0..7} make both right (%d pairs)" % n

# ---------- Lemma 2, own implementation
def sub(e, x, t):
    if e[0] == "v": return t if e[1] == x else e
    if e[0] == "0" or e[0] == "c": return e
    if e[0] == "E": return e if e[1] == x else ("E", e[1], sub(e[2], x, t))
    return (e[0],) + tuple(sub(y, x, t) for y in e[1:])
def const(E): return ("c", E)
def rank(F):
    if F[0] == "E": return 1 + rank(F[2])
    if F[0] == "not": return rank(F[1])
    if F[0] == "imp": return max(rank(F[1]), rank(F[2]))
    return 0
def occurs(c, e):
    return any(y == c or (isinstance(y, tuple) and occurs(c, y)) for y in e)
def rep(e, c, t):
    if e == c: return t
    return tuple(rep(y, c, t) if isinstance(y, tuple) else y for y in e)
def form(d):
    if d[0] == "N": return d[1]
    E = d[1]
    if d[0] == "S": return IMP(E, sub(E[2], E[1], const(E)))
    return IMP(sub(E[2], E[1], d[2]), E)
def lines(D): return {d[1] for d in D if d[0] != "N"}
def top(D):
    n = max(rank(E) for E in lines(D))
    return n, {E for E in lines(D) if rank(E) == n}
def step(D):
    n, T = top(D)
    E = sorted((E for E in T if not any(occurs(const(E), F) for F in T if F != E)), key=repr)[0]
    c = const(E)
    D0 = {d for d in D if d[0] == "N" or d[1] != E}
    new = set(D0)
    for d in D:
        if d[0] == "K" and d[1] == E:
            new |= {tuple(rep(y, c, d[2]) if isinstance(y, tuple) else y for y in e) for e in D0}
    return new, n, T, E

def random_set(r):
    terms = [Z, S(Z)]; D = set(); atoms_ = []
    y, x, w = V("y"), V("x"), V("w")
    def leaf(v):
        t = r.choice(terms)
        return r.choice([eq(v, t), NOT(eq(v, t)), IMP(eq(v, Z), eq(t, Z)), eq(S(v), t)])
    for _ in range(r.randint(2, 3)):
        k = r.choice([1, 2, 2, 3])
        if k == 1: E = EX("y", leaf(y))
        elif k == 2: E = EX("x", r.choice([lambda z: z, NOT])(EX("y", r.choice([eq(y, x), NOT(eq(y, S(x))), IMP(eq(y, Z), eq(x, Z))]))))
        else: E = EX("w", NOT(EX("x", NOT(EX("y", r.choice([eq(y, x), IMP(eq(y, w), eq(x, Z)), eq(S(y), w)]))))))
        queue = [E];
        while queue:
            E = queue.pop(); c = const(E); D.add(("S", E))
            ts = r.sample(terms + [c], r.randint(0, 2))
            for t in ts: D.add(("K", E, t))
            terms.append(c)
            for t in ts + [c]:
                B = sub(E[2], E[1], t)
                G = B[1] if B[0] == "not" else B
                if G[0] == "E":
                    if r.random() < .8 and len(D) < 14: queue.append(G)
                else: atoms_.append(B)
    if not atoms_: return None
    for _ in range(9):
        lit = lambda: r.choice([lambda f: f, NOT])(r.choice(atoms_))
        D.add(("N", lit() if r.random() < .6 else IMP(lit(), lit())))
    return D

def J06():
    r = random.Random(20261226); found = rounds = tried = top3 = 0
    import time
    t0 = time.time()
    while found < 150 and tried < 20000 and time.time() - t0 < 30:
        D = random_set(r); tried += 1
        if D is None or sat([form(d) for d in D]): continue
        for d in sorted(D, key=lambda d: (d[0] != "N", repr(d))):
            if not sat([form(e) for e in D - {d}]): D = D - {d}
        if not lines(D): continue
        found += 1; top3 += top(D)[0] >= 2
        k = 0
        while lines(D):
            new, n, T, E = step(D); k += 1; rounds += 1
            left = {F for F in lines(new) if rank(F) >= n} if lines(new) else set()
            if left != T - {E}: return False, "measure wrong"
            if sat([form(d) for d in new]): return False, "consequence lost"
            D = new
            if k > 60 or len(D) > 4000: return False, "bound exceeded"
    return found > 20, "Lemma 2 (own code): %d contradictory sets of S, K, quantifier-free lines (%d of rank 2 or more), %d rounds: consequence kept, count of top-rank lines falls by 1" % (found, top3, rounds)

# ---------- Lemma 1, equality axiom with a quantified formula
def equality_set(A, t, u, D):
    """lines from which t=u -> (A(t)->A(u)) and the converse direction are to follow; A has the free variable x"""
    if A[0] in ("not", "imp"):
        for B in A[1:]: equality_set(B, t, u, D)
    elif A[0] == "eq":
        a, b = sub(A, "x", t), sub(A, "x", u)
        D |= {("N", IMP(eq(t, u), a, b)), ("N", IMP(eq(t, u), b, a)), ("N", IMP(eq(u, t), b, a))}
    else:
        for p, q in ((t, u), (u, t)):
            E, E2 = sub(A, "x", p), sub(A, "x", q); c = const(E)
            D |= {("S", E), ("K", E2, c)}
            equality_set(sub(A[2], A[1], c), t, u, D)
def J07():
    x, y, w = V("x"), V("y"), V("w")
    atoms0 = [eq(x, Z), eq(S(y), x), eq(y, w)]
    one = [EX("y", a) for a in atoms0[:2]] + [EX("y", NOT(a)) for a in atoms0[:2]]
    two = [EX("w", b) for b in (EX("y", eq(y, w)), NOT(EX("y", IMP(eq(y, w), eq(x, Z)))), IMP(EX("y", eq(S(y), x)), eq(w, x)))]
    base = [eq(x, Z)] + one + two
    forms = base + [NOT(a) for a in base] + [IMP(a, b) for a in base for b in base]
    n = 0
    for A in forms:
        for t, u in ((Z, S(Z)), (S(Z), Z), (num(2), S(S(Z)))):
            D = set(); equality_set(A, t, u, D)
            if not follows([form(d) for d in D], IMP(eq(t, u), sub(A, "x", t), sub(A, "x", u))): return False, "fails for %r" % (A,)
            n += 1
    return True, "Lemma 1, equality axiom: t=u -> (At -> Au) follows from the S, K, quantifier-free lines in %d cases" % n

# ---------- E3 as written: C and the end formula are both 0=0, one letter K = M in the main identity
def T3(p, q, K, M):
    return IMP(IMP(NOT(IMP(p[0], K)), q[0]), IMP(NOT(IMP(q[1], NOT(K))), p[1]), IMP(NOT(p[2]), NOT(K), M), IMP(NOT(q[2]), K, M), IMP(q[3], p[3], M), M)
P4, Q4 = (0, 1, 0, 0), (0, 0, 0, 0)     # the D that the second rule concludes is told apart from the D of the first axiom
def J08():
    K = L("K")
    if not follows([], T3([L("D%d" % b) for b in P4], [L("B%d" % b) for b in Q4], K, K)): return False, "no identity"
    dR, B, dA = {0}, {0}, {0}
    for _ in range(20):
        new = ({y + 1 for y in dR}, {a + 1 for a in B})       # B takes y' (y over dR), D of the axiom takes a' (a over B)
        if new == (B, dA): break
        B, dA = new
    else: return False, "lists do not close"
    def val(f):
        if f[0] == "eq": return f[1] == f[2]
        if f[0] == "not": return not val(f[1])
        return (not val(f[1])) or val(f[2])
    def big(zs, k):
        f = None
        for z in sorted(zs):
            g = NOT(eq(num(z + k), Z)); f = g if f is None else AND(f, g)
        return f
    D0, D1, Bq, C = big(dA, 1), big(dR, 1), big(B, 2), T0
    fs = [IMP(D0, NOT(eq(num(a + 2), Z))) for a in B]                      # first quantifier axiom, D at a'
    fs += [IMP(Bq, NOT(eq(num(y + 3), Z))) for y in dR]                    # B at y'
    fs += [T3([D0, D1, D0, D0], [Bq, Bq, Bq, Bq], C, C)]                  # main identity, expanded
    fs += [IMP(NOT(D0), NOT(C), C), IMP(NOT(Bq), C), IMP(Bq, D0, C)]
    return all(map(val, fs)), "E3 as written: with that marking the identity stays one and the lists close (D axiom %s, B %s, D rule %s), starting formulas right; so E3 does not show endlessness" % (sorted(dA), sorted(B), sorted(dR))
def J09():
    K, M = L("K"), L("M"); res = []
    for bits in itertools.product((0, 1), repeat=8):
        if bits[0] or bits[4]: continue
        if follows([], T3([L("D%d" % b) for b in bits[:4]], [L("B%d" % b) for b in bits[4:]], K, M)): res.append(bits)
    return res == [(0,) * 8], "E3 mended (end formula a right formula other than C): no place of D or B can be told apart (128 markings tried)"

if __name__ == "__main__":
    for i, f in enumerate((J01, J02, J03, J04, J05, J06, J07, J08, J09), 1):
        try: ok, msg = f()
        except Exception as e: ok, msg = False, repr(e)[:150]
        print("J%02d %s %s" % (i, "PASS" if ok else "FAIL", msg))
