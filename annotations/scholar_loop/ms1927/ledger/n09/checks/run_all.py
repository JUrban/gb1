"""Ledger checks for pages 54-57.  Run in the reader's folder: python -I -B checks/run_all.py"""
import sys, os, itertools as I
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import valid_upto
F = frozenset; E = F()
def subsets(s):
    s = list(s); return [F(c) for k in range(len(s)+1) for c in I.combinations(s, k)]
def union(M): return F(x for m in M for x in m)
def V(n):                      # V(0)=empty, V(n+1)=set of subsets of V(n)
    s = E
    for _ in range(n): s = F(subsets(s))
    return s
def disjoint(M): return all(not (a & b) for a, b in I.combinations(M, 2))
def reps(M, exact=True):       # r16-r19: those subsets of the union that meet every element of M in exactly one thing
    return [t for t in subsets(union(M)) if all((len(t & m) == 1) if exact else (len(t & m) >= 1) for m in M)]
def ok(b, good, bad=None): return ("PASS", good) if b else ("FAIL", bad or good)
FAM = lambda k: subsets(subsets(range(k)))          # all sets of subsets of k things
def choices(k, empty=None):    # every V on the subsets of k things with V(M) in M; V(empty)=empty
    ne = [s for s in subsets(range(k)) if s]
    for c in I.product(*[sorted(s) for s in ne]):
        d = dict(zip(ne, c)); d[E] = empty; yield d
C = {}
def claim(n):
    def deco(f): C[n] = f; return f
    return deco

# ---- page 54
@claim("L01")
def null_set():
    f = "(ex a. a=a) & (all a. ex s. all x. (El(x,s) <-> El(x,a) & (El(x,a) & ~El(x,a)))) -> ex s. all x. ~El(x,s)"
    r = valid_upto(f, 4); return ok(r is None, "1a) + the instance of 2) for a contradictory P give an empty set; no countermodel up to 4", str(r)[:80])
def finite_1b(sep, nmax=3):    # finite structures (n, El) with 1a, 1b [and 2]
    out = 0
    for n in range(1, nmax+1):
        for ext in I.product(subsets(range(n)), repeat=n):
            es = set(ext)
            if all(x in e or (e | {x}) in es for e in es for x in range(n)) and (not sep or all(t in es for e in es for t in subsets(e))): out += 1
    return out
@claim("L02")
def finite_sets():
    pool = sorted(V(4), key=lambda s: (len(s), str(s)))[:7]; n = 0
    for t in subsets(pool):
        for order in I.permutations(t):
            a = E
            for x in order:
                if x in a: return "FAIL", "adjunction not applicable"
                a = a | F([x])
            n += 1
            if a != t: return "FAIL", "wrong set"
            if len(t) > 5: break
    return "PASS", f"adjunction from the empty set gives each of the {2**7} subsets of 7 things, in {n} orders tried"
@claim("L03")
def no_finite_model():
    a, b = finite_1b(False), finite_1b(True)
    return ok(b == 0, f"structures with 1 to 3 things: {a} satisfy 1b), {b} satisfy 1b) and 2): the finite sets come without an infinite set but not without infinitely many things")
def inductive(s, null=True): return (E in s or not null) and all((x | F([x])) in s for x in s)
@claim("L04")
def infinity():
    c = [s for s in V(5) if inductive(s)]; d = [s for s in V(5) if inductive(s, False)]
    return ok(not c and d == [E], f"of {len(V(5))} sets of finite rank < 5 none satisfies 5); without the clause on the null set exactly the empty set does")
@claim("L05")
def analysis_without_5():
    v3, v4 = V(3), V(4)
    closed = all(t in v4 for s in v4 for t in subsets(s)) and all(union(s) in v4 for s in v4) and all(F(subsets(s)) in v4 for s in v3)
    inf = [s for s in V(5) if inductive(s)]
    return ok(bool(inf) or not closed, "", "sets of finite rank are closed under 2),3),4) (checked up to rank 4) and none satisfies 5): no number set without 5)")
@claim("L06")
def wellorder():
    n = 0
    for k in range(5):
        for v in choices(k):
            rest = F(range(k)); lst = []
            while rest: lst.append(v[rest]); rest -= {v[rest]}
            n += 1
            if sorted(lst) != list(range(k)): return "FAIL", str(lst)
    return "PASS", f"repeated choice from the rest counts every set of 0 to 4 things, {n} choice functions (finite sets only)"
@claim("L07")
def axiom6_as_read():
    bad = [M for M in FAM(4) if disjoint(M) and not reps(M)]
    return ok(not bad, "every disjoint family over 4 things has representatives", f"{len(bad)} disjoint families have none, e.g. the family whose only element is the null set; all contain the null set: {all(E in M for M in bad)}")
@claim("L08")
def axiom6_repaired():
    fam = [M for M in FAM(4) if disjoint(M) and E not in M]; return ok(all(reps(M) for M in fam), f"with 'not empty' added: all {len(fam)} disjoint families over 4 things have a set of representatives")
@claim("L09")
def disjoint_needed():
    bad = [M for M in FAM(3) if E not in M and not disjoint(M) and not reps(M)]
    return ok(len(bad) > 0, f"without 'elementfremd' {len(bad)} families of non-empty sets over 3 things have no set of representatives")
@claim("L10")
def reps_subset():
    n = 0
    for M in FAM(3):
        if E in M or not disjoint(M): continue
        for t in reps(M):                       # every selection is an element of T(V(M))
            n += 1
            if t not in subsets(union(M)): return "FAIL", str(t)
        sel = {F(p) for p in I.product(*M)}      # selections made directly, one from each element
        if sel != set(reps(M)): return "FAIL", str(M)
    return "PASS", f"the selections made one by one are exactly the subsets of V(M) with exactly one common element ({n} over 3 things)"
@claim("L11")
def product_zero():
    n = 0
    for sz in I.product(range(4), repeat=3):
        off = 0; M = []
        for s in sz: M.append(F(range(off, off+s))); off += s
        r = len(list(I.product(*M))); n += 1
        if (len(reps(M)) == 0) != (0 in sz) or (len(reps(M)) != r): return "FAIL", str(sz)
    return "PASS", f"set of representative sets empty exactly when a factor is empty ({n} families of 3 sets with 0 to 3 elements)"
@claim("L12")
def count_reps():
    n = 0
    for k in (2, 3):
        for sz in I.product(range(1, 4), repeat=k):
            off = 0; M = []; p = 1
            for s in sz: M.append(F(range(off, off+s))); off += s; p *= s
            n += 1
            if len(reps(M)) != p: return "FAIL", str(sz)
    M = [F([0, 1, 2]), F([3, 4, 5])]
    return "PASS", f"number = m*n*...*s in {n} families of 2 or 3 rows; with 'at least one' for 'exactly one' it would be {len(reps(M, False))} instead of 9 for m=n=3"
@claim("L13")
def strengthening():
    n = 0
    for M in FAM(3):
        if E in M or not disjoint(M): continue
        for v in choices(3):
            n += 1
            if F(v[m] for m in M) not in reps(M): return "FAIL", str(M)
    return "PASS", f"a representative for every non-empty set yields axiom 6: its values on M are a set of representatives ({n} cases)"
@claim("L14")
def strengthening_not_empty():
    has = [s for s in subsets(range(3)) if not s]; good = all(any(x in s for x in s) for s in subsets(range(3)) if s)
    return ok(len(has) == 1 and good, "with 'nicht leer' every subset of 3 things can be represented by an element; without it the null set refutes the sentence")
@claim("L15")
def reading_element():         # V(M) any thing instead of an element of M: does r16 of p. 55 still hold?
    fail = sum(1 for s in subsets(range(3)) if s for x in range(3) if x not in s)
    good = all(v[s] in s for v in choices(3) for s in v if s)
    return ok(good and fail > 0, f"'durch ein element': p.55 r16 holds for all choices; representative not required to be an element: {fail} counterexamples on 3 things")
@claim("L16")
def reading_derjenigen():      # set of THOSE subsets that ... = set of representatives; the standing 'durch teilmengen' names no set
    M = F([F([0, 1]), F([2])]); s = set(reps(M)); return ok(s == {F([0, 2]), F([1, 2])}, "the set of those subsets, computed for one family, is the set of all sets of representatives")

# ---- page 55
def forall_eps(test, kmax=4, twopred=False):
    n = 0
    for k in range(1, kmax+1):
        S = subsets(range(k))
        for v in choices(k, "null"):
            for P in S:
                for Q in (S if twopred else [None]):
                    n += 1
                    if not test(k, v, P, Q): return False, (k, P, Q)
    return True, n
@claim("L17")
def eps_from_V():
    r, n = forall_eps(lambda k, v, P, Q: not P or v[P] in P); return ok(r, f"the representative of a non-empty extent has P ({n} cases); for the empty extent there is none, so the condition is needed")
@claim("L18")
def one_thing():
    r, n = forall_eps(lambda k, v, P, Q: len(P) != 1 or P == {v[P]}); return ok(r, f"if P holds of one thing only, that thing is eps_x P(x) ({n} cases)")
@claim("L19")
def null_repr():
    r, n = forall_eps(lambda k, v, P, Q: (v[P] in P) == bool(P)); return ok(r, f"with V(null set) = null set both formulas remain true and P(eps_x P(x)) holds just when P holds of something ({n} cases)")
@claim("L20")
def eps_equal():
    ext = lambda k, v, P, Q: not all((x in P) == (x in Q) for x in range(k)) or v[P] == v[Q]
    r, n = forall_eps(ext, 3, True); return ok(r, f"holds for every representative function on 1 to 3 things ({n} cases)", str(n))
@claim("L21")
def eps_axiom():
    r, n = forall_eps(lambda k, v, P, Q: all(y not in P or v[P] in P for y in range(k))); return ok(r, f"holds for every representative function on 1 to 4 things, every P and y ({n} cases)")
@claim("L22")
def eps_words():               # r14/r16 in words: (Ey)P(y) -> P(e); formula: P(y) -> P(e), y free
    a = valid_upto("(all y. (P(y) -> P(e))) <-> ((ex y. P(y)) -> P(e))", 4); return ok(a is None, "sentence and formula are equivalent (no countermodel up to 4)")
@claim("L23")
def logical_choice():          # r17-r21: no set in the formula, P arbitrary, also P(x): x=x
    s = "P(y) -> P(eps_x P(x))"; r, n = forall_eps(lambda k, v, P, Q: len(P) < k or v[P] in P)
    full = [s1 for s1 in V(4) if all(x in s1 for x in V(4))]
    return ok("El" not in s and r and not full, "formula without El; satisfiable also for P true of everything, whose extent is no set in the model V(4)")
@claim("L24")
def equality_extra():          # two predicate letters with equal extent {0,1}, eps chosen separately for each
    P = Q = {0, 1}; bad = [(p, q) for p in (0, 1) for q in (0, 1) if p in P and q in Q and p != q]
    return ok(len(bad) > 0, "r21 does not imply r26: P and Q both true of 0 and 1, eps P = 0, eps Q = 1; so it is an axiom in its own right")
@claim("L26")
def reading_eps_bracket():     # r13/r26 with the quantifier reaching over the arrow, or over the first member only
    def b1(k, v, P, Q): return all(((x in P) != (x in Q)) or v[P] == v[Q] for x in range(k))
    def b2(k, v, P, Q): return any((all(z in P for z in range(k))) != (x in Q) for x in range(k)) or v[P] == v[Q]
    r1, r2 = forall_eps(b1, 3, True)[0], forall_eps(b2, 3, True)[0]
    return ok(not r1 and not r2, "bracketing as on the page is required: both other scopes of (x) are refuted on 2 or 3 things")

# ---- page 56
@claim("L27")
def cantor():
    n = 0
    for k in range(1, 5):
        S = subsets(range(k))
        for f in I.product(S, repeat=k):
            n += 1
            if F(x for x in range(k) if x not in f[x]) in f: return "FAIL", str(f)
    return "PASS", f"diagonal subset is missed by every map of a set of 1 to 4 things into its subsets ({n} maps): finite kernel only"
def solutions(a0, B, n, D):
    return [p for p in I.product(range(D), repeat=n+1) if p[0] == a0 and all(p[i+1] == B[p[i]] for i in range(n))]
def unwind(a0, B, n):          # use the second formula n times downwards, then the first
    used = 0
    def phi(m):
        nonlocal used; used += 1
        return a0 if m == 0 else B[phi(m-1)]
    return phi(n), used
@claim("L28")
def recursion():
    c = 0
    for D in (1, 2, 3):
        for B in I.product(range(D), repeat=D):
            for a0 in range(D):
                for n in range(6 if D < 3 else 5):
                    s = solutions(a0, B, n, D); v, u = unwind(a0, B, n); c += 1
                    if len(s) != 1 or s[0][-1] != v or u != n+1: return "FAIL", str((D, B, a0, n))
    return "PASS", f"for a given n the two formulas fix phi(n) uniquely and n+1 uses of them compute it ({c} cases)"
@claim("L29")
def recursion_both():
    D = 2; r1 = max(len([p for p in I.product(range(D), repeat=4) if all(p[i+1] == B[p[i]] for i in range(3))]) for B in I.product(range(D), repeat=D))
    r2 = len([p for p in I.product(range(D), repeat=4) if p[0] == 0]); return ok(r1 > 1 and r2 > 1, f"both formulas are needed: without the first {r1}, without the second {r2} solutions for n=3 over 2 values")

# ---- page 57 (numerals are strings of 1)
N = ["1"*k for k in range(1, 8)]
num = lambda s: len(s) > 0 and set(s) == {"1"}
add = lambda a, b: a + b
mul = lambda a, b: "".join(a for _ in b)     # every sign of b replaced by a
W = ["".join(p) for k in (1, 2, 3) for p in I.product("xy", repeat=k)]   # figures in general, not only numerals
def law(f, U): return next((t for t in I.product(U, repeat=f.__code__.co_argcount) if not f(*t)), None)
@claim("L30")
def sum_numeral():
    def onebyone(a, b):
        for _ in b: a = a + "1"
        return a
    return ok(all(num(add(a, b)) and add(a, b) == onebyone(a, b) and len(add(a, b)) == len(a)+len(b) for a in N for b in N), "a+b is a numeral, the same as by appending 1 as often as b has 1s (1 to 7)")
@claim("L31")
def prod_numeral(): return ok(all(num(mul(a, b)) and len(mul(a, b)) == len(a)*len(b) for a in N for b in N), "a.b by replacing every 1 in b is a numeral with a*b strokes (1 to 7)")
assoc = lambda a, b, c: add(a, add(b, c)) == add(add(a, b), c)
dl = lambda a, b, c: mul(a, add(b, c)) == add(mul(a, b), mul(a, c))
am = lambda a, b, c: mul(a, mul(b, c)) == mul(mul(a, b), c)
@claim("L32")
def l_assoc(): return ok(law(assoc, N) is None and law(assoc, W) is None, "holds for numerals 1 to 7 and for all figures of up to 3 signs x, y")
@claim("L33")
def words_formula():           # r13-r14: b+c appended to a ; c appended to a+b
    app = lambda what, to: to + what
    f = lambda a, b, c: app(app(c, b), a) == add(a, add(b, c)) and app(c, app(b, a)) == add(add(a, b), c) and app(app(c, b), a) == app(c, app(b, a))
    return ok(law(f, W) is None, "the sentence in the bracket says side by side what the two sides of r12.9 say, and is true")
@claim("L34")
def l_dist(): return ok(law(dl, N) is None and law(dl, W) is None, "holds for numerals 1 to 7 and for figures in general")
@claim("L35")
def l_assocm(): return ok(law(am, N) is None and law(am, W) is None, "holds for numerals 1 to 7 and for figures in general")
@claim("L36")
def further_laws():
    r = {"a+b=b+a": lambda a, b: add(a, b) == add(b, a), "ab=ba": lambda a, b: mul(a, b) == mul(b, a), "(a+b)c=ac+bc": lambda a, b, c: mul(add(a, b), c) == add(mul(a, c), mul(b, c))}
    return ok(all(law(f, N) is None and law(f, W) is not None for f in r.values()), "a+b=b+a, ab=ba, (a+b)c=ac+bc hold for numerals 1 to 7 but fail for figures of x, y: unlike r12, r15, r17 they do not come from the definitions alone")
@claim("L37")
def reading_zeichen():         # both definitions give the same figure whether it is called sign or numeral
    return ok(all(num(add(a, b)) and num(mul(a, b)) for a in N for b in N), "both words give true definitions; 'zeichen' only keeps r06 and r11 from being empty")
@claim("L38")
def struck():                  # r07-r08 struck: of two different numerals one is the other + c
    f = lambda a, b: sum([a == b, any(a == add(b, c) for c in N), any(b == add(a, c) for c in N)]) == 1
    return ok(law(f, N) is None, "of two numerals up to 7 exactly one holds: equal, a=b+c, b=a+c")
# context: rows of page 58 inserted here by his mark
@claim("L39")
def ctx_less(): return ok(all(not (any(b == add(a, c) for c in N) and any(a == add(b, d) for d in N)) for a in N for b in N), "b=a+c excludes a=b+d (1 to 7)")
@claim("L40")
def ctx_div():
    big = ["1"*k for k in range(1, 40)]
    return ok(all((b in [mul(a, c) for c in N if len(c) <= len(b)]) == any(mul(a, c) == b for c in big) for a in N for b in N), "b occurs among a.1,...,a.b exactly when some c (searched to 39) has a.c=b")

if __name__ == "__main__":
    for k in C:
        try: r = C[k]()
        except Exception as e: r = ("ERROR", repr(e)[:150])
        print(k, *r, sep="\t")
