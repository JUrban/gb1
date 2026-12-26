"""Ledger checks for pages 99-102.  Run in the folder:  python -I -B checks/run_all.py
Formulas are put in as read; bound a is written x.  Numbers 0..N; a' is a+1.
Pages 101/102: values in V, b any table V x {0..T-1} -> V, f any function {0..T} -> V  (T small; no number > T occurs)."""
import os, sys, itertools as it
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "tools"))
import logic as L

def valid(s, n): return L.valid_upto(s, n) is None      # None: no countermodel with 1..n elements
C = []
def claim(name):
    def d(f): C.append((name, f)); return f
    return d
def preds(n): return it.product((False, True), repeat=n)
def least(A):                          # least number with A, else 0
    return next((z for z in range(len(A)) if A[z]), 0)
def pred(a): return a - 1 if a else 0  # delta a (pages 82, 115)
def delta(a, b):                       # page 116: d(a,0)=a, d(a,b')=dd(a,b)
    return a if b == 0 else pred(delta(a, b - 1))
def lt(a, b): return delta(b, a) != 0  # page 116
def imp(p, q): return (not p) or q
N = 7

# ---------------- page 99
@claim("L01")
def _(): return valid("(all b. A(b) -> A(e)) -> (A(e) <-> (ex a. A(a)))", 4), "choice axiom gives the equivalence; no countermodel up to 4"
@claim("L02")
def _(): return valid("(all b. ~A(b) -> ~A(d)) -> (A(d) <-> (all a. A(a)))", 4), "choice axiom for not-A gives the equivalence; no countermodel up to 4"
@claim("L03")
def _():
    a = L.follows(["Ab -> Ae", "Ae <-> E"], "Ab -> E")
    b = L.follows(["~Ab -> ~Ad", "Ad <-> G"], "G -> Ab")
    # rules: put the epsilon term for b in B -> A(b), and in A(b) -> B
    c = L.follows(["B -> Ad", "Ad <-> G"], "B -> G") and L.follows(["Ae -> B", "Ae <-> E"], "E -> B")
    return a and b and c, "both axioms and both rules for (a),(Ea) follow propositionally"
@claim("L04")
def _(): return valid("((all b. A(b) -> A(e)) & (ex a. A(a) & (all b. A(b) -> b = a))) -> (A(e) & (all b. A(b) -> b = e))", 4), "if exactly one thing has A, the chosen one is it; up to 4"
@claim("L05")
def _():
    for A in preds(N):
        sols = [e for e in range(N) if all(imp(A[t], A[e]) and imp(A[t], delta(e, t) == 0) for t in range(N)) and imp(e != 0, A[e])]
        if sols != [least(A)]: return False, f"{A}: {sols}"
    return True, "three axioms satisfiable for every A on 0..6, and only by the least number (else 0)"
@claim("L06")
def _():
    ok = all(imp(0 != 0, A[0]) and imp(A[t], delta(0, t) == 0) for A in preds(N) for t in range(N))
    return ok, "with 0 for epsilon kinds 2 and 3 are true for all A, all terms"
@claim("L07")
def _():
    ok = all((not imp(A[t], A[0])) == (A[t] and not A[0]) for A in preds(N) for t in range(N))
    some = any(not imp(A[t], A[0]) for A in preds(N) for t in range(N))
    return ok and some, "kind 1 false exactly if A(z) true, A(0) false; the case occurs"
@claim("L08")
def _():
    for A in preds(N):
        for z in range(N):
            if A[z] and not A[0]:
                r = [k for k in range(z + 1) if A[k]]
                if not r or r[0] == 0 or r[0] != least(A): return False, str((A, z))
    return True, "search 0..z always succeeds, z0 != 0, same z0 whichever false formula one starts from"
@claim("L09")
def _():
    ok = all(imp(A[t], A[least(A)]) and imp(least(A) != 0, A[least(A)]) for A in preds(N) if any(A) and not A[0] for t in range(N))
    return ok, "with z0 for epsilon kinds 1 and 2 all true"
@claim("L10")
def _():
    ok = True; bad = 0
    for A in preds(N):
        if not any(A) or A[0]: continue
        z0 = least(A)
        for z1 in range(N):
            if A[z1]: ok &= z1 >= z0 and delta(z0, z1) == 0
        bad += any(A[z] and any(A[t] and delta(z, t) for t in range(N)) for z in range(z0 + 1, N))
    conv = all((delta(a, b) == 0) == (a <= b) for a in range(12) for b in range(12))
    return ok and conv and bad > 0, "delta(z0,z1)=0 whenever A(z1); a later z instead of the first fails kind 3; delta(a,b)=0 iff a<=b to 11"
@claim("L11")
def _():
    # A(x) may depend on what stands for epsilon: A(x,e).  Is the procedure still right?
    n = 3; w = None
    for T in it.product((False, True), repeat=n * n):
        A = lambda x, e: T[x * n + e]
        z = [t for t in range(n) if A(t, 0)]
        if not z or A(0, 0): continue
        z0 = z[0]
        if not all(imp(A(t, z0), A(z0, z0)) for t in range(n)): w = T; break
    return w is not None, "independence is needed: with A(x,e) depending on e a table is found where kind 1 is false after the second replacement"

# ---------------- page 100
FS = list(it.product((0, 1), repeat=2))          # functions {0,1}->{0,1}
FS3 = list(it.product((0, 1), repeat=3))
@claim("L12")
def _():
    ok = all(imp(A[g], A[next((i for i in range(8) if A[i]), 0)]) for A in preds(8) for g in range(8))
    return ok, "a choice operator exists for all 256 predicates of the 8 functions {0,1,2}->{0,1}"
@claim("L13")
def _():
    # operator on extensions: axiom holds; operator on expressions: r01 does not give r03
    ext = {A: next((i for i in range(4) if A[i]), 0) for A in preds(4)}
    ok = all(imp(A == B, FS[ext[A]] == FS[ext[B]]) for A in preds(4) for B in preds(4))
    indep = not valid("((all g. A(g) <-> B(g)) & (all g. A(g) -> A(p)) & (all g. B(g) -> B(q))) -> p = q", 2)
    return ok and indep, "satisfiable together with r01; not a consequence of r01 (countermodel with 2 things): a genuine axiom"
@claim("L14")
def _():
    for A in preds(N):
        S = [e for e in range(N) if all(imp(A[t], A[e] and delta(e, t) == 0) for t in range(N)) and imp(e != 0, A[e])]
        if len(S) != 1: return False, str(A)
    return True, "the three number axioms fix epsilon by the extension of A (0..6), so equality of choice follows"

def orders(M):
    """all codes f on M with f(a,a)=1, f(a,b) in 2,3 and f(a,b)=2 iff f(b,a)=3 (transitivity not required)"""
    P = list(it.combinations(M, 2))
    for v in it.product((2, 3), repeat=len(P)):
        f = {(a, a): 1 for a in M}
        for (a, b), x in zip(P, v): f[a, b] = x; f[b, a] = 5 - x
        yield f
def full(f, D): return {(a, b): f.get((a, b), 0) for a in D for b in D}
def seg(h, f, D):
    return (all(imp(h[a] == 1, f[a, a] == 1) for a in D)
            and all(imp(h[a] == 1 and f[a, b] == 3, h[b] == 1) for a in D for b in D)
            and all(h[a] == 0 or h[a] == 1 for a in D))
def wo(f, D, proper=True, two=2):
    for h in it.product((0, 1), repeat=len(D)):
        if not seg(h, f, D): continue
        if proper and not any(h[a] == 0 and f[a, a] == 1 for a in D): continue
        if not any(all((h[b] == 0 and f[b, b] == 1) == (f[a, b] == 1 or f[a, b] == two) for b in D) for a in D): return False
    return True
def subsets(D): return [M for k in range(len(D) + 1) for M in it.combinations(D, k)]
def transitive(f, M): return all(imp(f[a, b] == 2 and f[b, c] == 2, f[a, c] == 2) for a in M for b in M for c in M)
D4 = range(4)
@claim("L15")
def _():
    n = 0
    for M in subsets(D4):
        for p in it.permutations(M):
            pos = {a: i for i, a in enumerate(p)}; n += 1
            for a in D4:
                for b in D4:
                    cl = [v for v, c in ((0, a not in pos or b not in pos), (1, a == b and a in pos),
                          (2, a in pos and b in pos and pos[a] < pos[b]), (3, a in pos and b in pos and pos[a] > pos[b])) if c]
                    if len(cl) != 1: return False, str((p, a, b))
    return True, f"the clauses give exactly one value for every pair, for all {n} ordered subsets of 4 numbers"
@claim("L16")
def _():
    for M in subsets(D4):
        for f0 in orders(M):
            f = full(f0, D4)
            if not transitive(f, M): continue
            for h in it.product((0, 1), repeat=4):
                S = {a for a in D4 if h[a]}
                down = S <= set(M) and all(b in S for a in S for b in M if f[b, a] == 2)
                if seg(h, f, D4) != down: return False, str((M, h))
    return True, "r15-r17 hold exactly for the initial segments of f, all ordered subsets of 4 numbers"
@claim("L17")
def _():
    y = n = 0
    for M in subsets(D4):
        for f0 in orders(M):
            f = full(f0, D4); n += 1
            least_ = all(any(all(f[a, b] in (1, 2) for b in S) for a in S) for S in subsets(M) if S)
            if not (wo(f, D4) == least_ == transitive(f, M)): return False, str((M, f0))
            y += least_
    return True, f"{n} connected codes on subsets of 4 numbers: formula true iff every non-empty subset has a first element ({y})"
@claim("L18")
def _():
    # omega reversed: a precedes b iff a > b.  h = 0 (empty segment) is a proper segment; for each a the thing b=a+1 breaks the equivalence
    f = lambda a, b: 1 if a == b else (2 if a > b else 3)
    ok = all(not ((True) == (f(a, a + 1) in (1, 2))) for a in range(200))
    return ok, "the descending order of all numbers is rejected (b=a+1 refutes every a; computed to 200, evident beyond)"
@claim("L19")
def _():
    # first version: "without r20 no order of a non-empty set passes": wrong, a non-member a satisfies the matrix when h is the whole set
    first = all(not wo(full(f0, D4), D4, proper=False) for M in subsets(D4) if M for f0 in orders(M))
    whole = all(not wo(full(f0, D4), D4, proper=False) for f0 in orders(D4))
    part = all(wo(full(f0, D4), D4, proper=False) == wo(full(f0, D4), D4) for M in subsets(D4) if len(M) < 4 for f0 in orders(M))
    return whole and part and not first, "without r20 every order of ALL numbers is rejected (h = whole set); if some number is not in the set, r20 changes nothing (a = a non-member)"
@claim("L20")
def _():
    for M in subsets(D4):
        for f0 in orders(M):
            f = full(f0, D4)
            if not transitive(f, M): continue
            for h in it.product((0, 1), repeat=4):
                if not seg(h, f, D4): continue
                R = [b for b in M if h[b] == 0]
                for a in D4:
                    lhs = all((h[b] == 0 and f[b, b] == 1) == (f[a, b] in (1, 2)) for b in D4)
                    rhs = a in R and all(f[a, b] in (1, 2) for b in R)
                    if R and lhs != rhs: return False, str((M, h, a))
    return True, "for proper segments the matrix says exactly: a is the first element after h"

# ---------------- pages 101, 102
def phi(a, b, u, v): return u if a == b else v
@claim("L21")
def _():
    n = 3; cnt = 0
    for a, b, u, v in it.product(range(n), repeat=4):
        s = [w for w in range(n) if imp(a == b, w == u) and imp(a != b, w == v)]
        if s != [phi(a, b, u, v)]: return False, "no or several values"
        cnt += 1
    return True, f"the two axioms fix exactly one value for each of {cnt} quadruples: consistent"

T = 3
def tables(V, T=T):
    for t in it.product(range(V), repeat=V * T): yield (lambda u, x, t=t: t[u * T + x])
def funs(V, T=T): return list(it.product(range(V), repeat=T + 1))
def A(f, n, a0, b, le=False, T=T):       # German A(f,n); matters only for n <= T
    return f[0] == a0 and all(imp((x <= n) if le else lt(x, n), f[x + 1] == b(f[x], x)) for x in range(T))
def gstep(f, n, b, T=T): return tuple(phi(x, n + 1, b(f[n], n), f[x]) for x in range(T + 1))
def sweep(test, V=2):
    """test(f,n,x,a0,b,g): the formula with free f, n, a (=x); n, x <= T-1"""
    k = 0
    for b in tables(V):
        for a0 in range(V):
            for f in funs(V):
                for n in range(T):
                    g = gstep(f, n, b)
                    for x in range(T):
                        k += 1
                        if not test(f, n, x, a0, b, g): return False, f"fails at a={a0} f={f} n={n} x={x}"
    return True, f"all b-tables, a, f, n, x: {k} cases (values 0,1; numbers 0..{T})"
@claim("L22")
def _():
    for V, TT in ((2, 4), (3, 2)):
        for b in tables(V, TT):
            for a0 in range(V):
                s = [f for f in funs(V, TT) if f[0] == a0 and all(f[x + 1] == b(f[x], x) for x in range(TT))]
                if len(s) != 1: return False, "not exactly one"
    return True, "exactly one f on every initial piece tried (2 values to 4, 3 values to 2, all b); no countermodel, infinite domain not covered"
def g0(a0, T=T): return tuple(phi(x, 0, a0, 0) for x in range(T + 1))
@claim("L23")
def _(): return all(g0(a0)[0] == a0 for a0 in range(9)), "phi(0,0,a,0)=a for a=0..8"
@claim("L24")
def _(): return all(A(g0(a0), 0, a0, b) for b in tables(2) for a0 in range(2)), "A(g0,0) for all b-tables with values 0,1; clause x<0 is empty"
@claim("L25")
def _():
    bad = sum(not A(g0(a0), 0, a0, b, le=True) for b in tables(2) for a0 in range(2))
    st = sum(A(f, n, a0, b, True) and not A(gstep(f, n, b), n + 1, a0, b, True) for b in tables(2) for a0 in range(2) for f in funs(2) for n in range(T - 1))
    return bad > 0 and st > 0, f"with <= in place of <: start fails in {bad} cases, step in {st}; the correction to < is needed"
@claim("L26")
def _(): return valid("A(g,c) -> (ex f. A(f,c))", 3), "existential axiom; up to 3"
@claim("L27")
def _(): return sweep(lambda f, n, x, a0, b, g: all(imp(y != n + 1, g[y] == f[y]) for y in range(T + 1)))
@claim("L28")
def _(): return sweep(lambda f, n, x, a0, b, g: g[0] == f[0])
@claim("L29")
def _(): return sweep(lambda f, n, x, a0, b, g: g[n + 1] == b(f[n], n) == b(g[n], n))
@claim("L30")
def _(): return sweep(lambda f, n, x, a0, b, g: imp(f[0] == a0, g[0] == a0))
@claim("L31")
def _(): return all(imp(lt(a, n), lt(a + 1, n + 1)) for a in range(15) for n in range(15)), "a, n to 14, < computed from delta as on page 116"
@claim("L32")
def _(): return sweep(lambda f, n, x, a0, b, g: imp(lt(x + 1, n + 1), g[x + 1] == f[x + 1] and g[x] == f[x]))
@claim("L33")
def _(): return sweep(lambda f, n, x, a0, b, g: imp(lt(x, n), imp(f[x + 1] == b(f[x], x), g[x + 1] == b(g[x], x))))
@claim("L34")
def _():
    t = L.taut("(P -> (Q -> R)) -> ((P -> Q) -> (P -> R))")
    s = sweep(lambda f, n, x, a0, b, g: imp(imp(lt(x, n), f[x + 1] == b(f[x], x)), imp(lt(x, n), g[x + 1] == b(g[x], x))))
    return t and s[0], "follows from r05 propositionally; also " + s[1]
@claim("L35")
def _():
    s = sweep(lambda f, n, x, a0, b, g: imp(imp(lt(x, n), f[x + 1] == b(f[x], x)), imp(lt(x, n + 1), g[x + 1] == b(g[x], x))))
    p = L.follows(["(P -> F) -> (P -> G)", "S -> (P | E)", "E -> G"], "(P -> F) -> (S -> G)")
    q = L.follows(["(P -> F) -> (P -> G)", "S -> (P | E)"], "(P -> F) -> (S -> G)")
    return s[0] and p and not q, "follows from r06, r09 and p101 r27 (not without r27); " + s[1]
@claim("L36")
def _(): return all(imp(lt(a, n + 1), lt(a, n) or a == n) for a in range(15) for n in range(15)), "a, n to 14"
@claim("L37")
def _(): return valid("(all a. P(a) -> Q(a)) -> ((all a. P(a)) -> (all a. Q(a)))", 4), "generalising both sides of an implication; up to 4"
@claim("L38")
def _(): return sweep(lambda f, n, x, a0, b, g: imp(A(f, n, a0, b), A(g, n + 1, a0, b)))
def r12(right):
    for b in tables(2):
        for a0 in range(2):
            F = funs(2)
            for n in range(T):
                sat = [f for f in F if A(f, n, a0, b)]
                for free in F:
                    if sat and not right(F, free, sat, n, a0, b): return False, f"fails at a={a0} n={n} free f={free}, a satisfying f being {sat[0]}"
    return True, "all cases"
@claim("L39")
def _(): return r12(lambda F, free, sat, n, a0, b: A(gstep(free, n, b), n + 1, a0, b))
@claim("L40")
def _():
    a = r12(lambda F, free, sat, n, a0, b: any(A(gstep(f, n, b), n + 1, a0, b) for f in F))[0]    # (Ef) on the right as well
    e = r12(lambda F, free, sat, n, a0, b: A(gstep(sat[-1], n, b), n + 1, a0, b))[0]              # eps_f A(f,n) for f on the right
    c = sweep(lambda f, n, x, a0, b, g: imp(A(f, n, a0, b), A(g, n + 1, a0, b)))[0]               # no (Ef) on the left (= r11)
    return a and e and c, "three repairs hold: no (Ef) on the left; (Ef) also on the right; the chosen f in the index"
@claim("L41")
def _():
    s = r12(lambda F, free, sat, n, a0, b: any(A(gstep(f, n, b), n + 1, a0, b) for f in F))
    return s[0] and valid("A(g,c) -> (ex f. A(f,c))", 3), "existential axiom with free g, and its instance for the step function"
@claim("L42")
def _():
    s = r12(lambda F, free, sat, n, a0, b: any(A(f, n + 1, a0, b) for f in F))[0]
    p = valid("((all f. P(f) -> S(f)) & (all f. S(f) -> (ex h. Q(h)))) -> ((ex f. P(f)) -> (ex h. Q(h)))", 3)
    return s and p, "from r11 and r15 by the rule for (Ef), without r12; and in all tables"
@claim("L43")
def _():
    ok = all(any(A(f, n, a0, b) for f in funs(2)) for b in tables(2) for a0 in range(2) for n in range(T + 1))
    return ok, "(Ef)A(f,n) for n=0..3, all b-tables, both a; base L24/L26, step L42"
@claim("L44")
def _(): return all(lt(a, a + 1) for a in range(200)), "a=0..199, < from delta"
@claim("L45")
def _():
    # The step: from (Ef){f(0)=k & (x)(x<n -> S(f(x'),f(x)))} for every n, by n := x' and x<x', to (Ef){f(0)=k & (x) S(f(x'),f(x))}.
    # Same form with S(u,v): u<v.  k may be chosen too (f(0)=f(0)).  Premise true for every n, conclusion false: no endless descent.
    prem = all(all(lt(n - x - 1, n - x) for x in range(n)) for n in range(1, 40))
    def longest(v): return 0 if v == 0 else 1 + max(longest(u) for u in range(v))
    concl_false = all(longest(v) == v for v in range(12))
    # pure logic: R(x,n) for x<n, s(x) for x' (as relation S), 2 things
    D = (0, 1); sc = {0: 1, 1: 0}; R = {(x, n): sc[x] == n for x in D for n in D}; P = lambda f, x: f == x
    fin = all(R[x, sc[x]] for x in D) and all(any(all(imp(R[x, n], P(f, x)) for x in D) for f in D) for n in D) and not any(all(P(f, x) for x in D) for f in D)
    return not (prem and concl_false) and not fin, "countermodels to the step: descending sequences (true for each n, no f for all); and a structure with 2 things"
@claim("L46")
def _():
    # correct substitution: bound letter renamed c, n := a'
    ok = all(any(f[0] == a0 and all(imp(lt(c, a + 1), f[c + 1] == b(f[c], c)) for c in range(T)) for f in funs(2)) for b in tables(2) for a0 in range(2) for a in range(T))
    drop = any(A(f, a + 1, a0, b) and not all(f[c + 1] == b(f[c], c) for c in range(T)) for b in tables(2) for a0 in range(2) for f in funs(2) for a in range(T - 1))
    return ok and drop, "with the bound letter renamed the result holds, but its premise c<a' is not always true and cannot be dropped"
@claim("L47")
def _():
    # repaired proof: uniqueness, then F(x)=f_x(x) for ANY choice of f_x
    k = 0; T2 = 3
    for b in tables(2):
        for a0 in range(2):
            S = [[f for f in funs(2) if A(f, n, a0, b)] for n in range(T2 + 1)]
            for n in range(T2 + 1):
                for m in range(T2 + 1):
                    for f in S[n]:
                        for h in S[m]:
                            if any(f[x] != h[x] for x in range(min(n, m) + 1)): return False, "uniqueness fails"
            for ch in it.product(*S):
                F = [ch[x][x] for x in range(T2 + 1)]; k += 1
                if F[0] != a0 or any(F[x + 1] != b(F[x], x) for x in range(T2)): return False, "diagonal fails"
    return True, f"two f agree up to the smaller n; F(x)=f_x(x) satisfies the recursion for all {k} ways to choose the f_n"
@claim("L48")
def _():
    # any f with B(f) is the function computed by the recursion (up to 3 / 4)
    for b in tables(2, 4):
        for a0 in range(2):
            v = [a0]
            for x in range(4): v.append(b(v[x], x))
            if [f for f in funs(2, 4) if f[0] == a0 and all(f[x + 1] == b(f[x], x) for x in range(4))] != [tuple(v)]: return False, "other solution"
    return True, "the only f with B(f) is the one computed step by step, so whatever epsilon picks is it (numbers 0..4)"
@claim("L49")
def _():
    n = 3; X = range(8)
    ok = True
    for order in ([0, 1, 2, 3, 4, 5, 6, 7], [5, 0, 7, 2, 1, 6, 3, 4]):
        for A_ in preds(8):
            fst = [i for i in order if A_[i]]
            if fst: ok &= len([i for i in fst if all(order.index(i) <= order.index(j) for j in fst)]) == 1
    return ok, "first function with A is unique and depends only on the extension of A (8 functions, 2 orders): equality of choice follows"
@claim("L50")
def _():
    lf = lambda f, g: all(x <= y for x, y in zip(f, g)) and f != g
    two = [S for S in it.combinations(FS3, 2) if not lf(*S) and not lf(S[1], S[0])]
    return len(two) > 0, f"the number relation < carried over to functions place by place orders not even all pairs ({len(two)} of 28 incomparable): a new relation is needed; the calculation cannot see which sign was written"
@claim("L51")
def _():
    # brackets of every formula token that is meant complete; p100 r19+r20+r23+r24 together
    import re
    base = os.path.join(H, ".."); toks = {}
    for p in ("099", "100", "101", "102"):
        for ln in open(f"{base}/page{p}/text.md", encoding="utf8"):
            m = re.match(r"(r\d+) \| (.*)", ln)
            if m: toks.setdefault((p, m[1]), []).extend(re.findall(r"\$([^$]*)\$", re.sub(r"~~.*?~~", "", m[2])))
    def bal(s):
        s = re.sub(r"_\{[^{}]*(\{[^{}]*\}[^{}]*)*\}", "", s)
        s = re.sub(r"\\mathfrak\{(\w)\}|\\overline\{(\w)\}", "x", s)
        s = re.sub(r"\\underbrace\{(.*)\}$", r"\1", s)
        st = []
        for c in s.replace("\\{", "[").replace("\\}", "]"):
            if c in "([": st.append(c)
            if c in ")]" and (not st or st.pop() != {")": "(", "]": "["}[c]): return False
        return not st
    bad = []; j = "".join("".join(toks["100", r]) for r in ("r19", "r20", "r23", "r24"))
    for (p, r), v in toks.items():
        if p == "100" and r in ("r19", "r23", "r24"): continue
        bad += [f"{p} {r}" for s in v if not bal(s)]
    return not bad and bal(j), "all formulas balance, p100 r19-r24 as one formula" + (" except " + ", ".join(bad) if bad else "")

if __name__ == "__main__":
    for name, f in C:
        try: ok, what = f()
        except Exception as e: ok, what = False, "ERROR " + repr(e)
        print(f"{name}\t{'PASS' if ok else 'FAIL'}\t{what}")
