"""The claims of pages 21-24.  Every function returns (True/False, what was computed)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

K = "A->(B->A)"; W = "(A->(A->B))->(A->B)"; B = "(B->C)->((A->B)->(A->C))"; C = "(A->(B->C))->(B->(A->C))"
Bp = "(A->B)->((B->C)->(A->C))"; S = "(A->(B->C))->((A->B)->(A->C))"; P = "((A->B)->A)->A"; Pon = "A->((A->B)->B)"
I_ = "A->A"; cp = "(A->B)->(~B->~A)"; rd = "(A->~A)->~A"; dn = "~~A->A"; dni = "A->~~A"
efq = "~A->(A->B)"; cla = "(~A->A)->A"; cpi = "(~A->~B)->(B->A)"; cp3 = "(~A->B)->(~B->A)"; L2 = "A->(~A->B)"
S1 = dict(a="((A->B)->C)->(~A->C)", b="((A->B)->C)->(B->C)", c="(~A->C)->((B->C)->((A->B)->C))")
S2 = dict(a=Bp, b=L2, c=cla)
S3 = dict(a=K, b=S, c=cpi)
II = dict(k1="A&B->A", k2="A&B->B", k3="(A->B)->((A->C)->(A->(B&C)))")
III = dict(d1="A->(A|B)", d2="B->(A|B)", d3="(B->A)->((C->A)->((B|C)->A))")
IV_read = dict(e1="(A<->B)->(A->B)", e2="(A<->B)->(B->A)", e3="(A->B)->((B->A)->(A<->C))")   # r12 as transcribed
IV = dict(IV_read, e3="(A->B)->((B->A)->(A<->B))")                                          # r12 as the ink has it
GI = dict(K=K, W=W, C=C, B=B); V = dict(cp=cp, rd=rd, dn=dn)
def comp(p, q, b="B"): return ((b, q), p)                       # from X->Y and Y->Z: X->Z
def Sterm(b, w, c): return ((b, ((b, (b, w)), c)), (b, b))      # Frege's formula from B, W, C

# ---------- the third system for -> alone (page 21) and the unread formula r19
def p21_taut(d): bad = [k for k, f in d.items() if not taut(f)]; return not bad, "two-valued: %s" % ("all identical" if not bad else "not identical: %s" % bad)

def from_KBpX(X):
    """W, C, B, S, Peirce from K, Bp and X"""
    env = dict(K=K, Bp=Bp, X=X)
    f = prove(env, dict(W=W, P=P, C=C, B=B), 6, 24)
    return env, f

def r19_pool():
    pool = dict(Peirce=P, Lukasiewicz="((A->B)->B)->((B->A)->A)", T1="((A->B)->C)->((A->C)->C)", T2="(A->C)->(((A->B)->C)->C)",
                Frege=S, contraction=W, exchange=C, Pon=Pon)
    out = {}
    for k, x in pool.items():
        if any(separate([K, Bp, x], g, seconds=4) for g in (P, W)): out[k] = "refuted by a table"; continue
        env, f = from_KBpX(x)
        out[k] = "sufficient" if set(f) >= {"W", "P"} else "undecided"
    return out

# ---------- S I
def s1_terms():
    f = prove(S1, dict(K=K, I=I_, dni=dni), 12, 20)
    k, i, d = f["K"], f["I"], f["dni"]; a, b, c = "a", "b", "c"
    e = (a, i)                                   # ~A->(A->B)
    s = (c, e)                                   # (B->(A->C))->((A->B)->(A->C))
    m = (s, (b, k))                              # (Y->Z)->(Y->(X->Z))
    def co(p, q): return ((s, (m, q)), p)
    bb = co(m, s)
    def T(t): return ((c, (e, (d, t))), i)       # (T->Z)->Z for a derived T
    cl = co(co(c, T(i)), T(i))
    dne = co(e, cl)
    case = co(co(c, T(k)), T(i))                 # (~A->(B->A))->(B->A)
    ci = co((bb, e), case)
    ex = co(co((bb, (bb, k)), (c, co(e, k))), T(i))
    ww = f.get("W") or co((bb, i), co((c, e), T(i)))
    ss = Sterm(bb, ww, ex)
    return dict(I=i, K=k, B=bb, cla=cl, dn=dne, cpi=ci, C=ex, W=ww, S=ss)

def replay(terms, env, goals):
    bad = [k for k, g in goals.items() if not derived(terms[k], env, g)]
    return not bad, ("replayed proofs of " + ", ".join(goals)) if not bad else "proof does not go through: %s" % bad

# ---------- group V with K and B of group I alone
def kbv_terms():
    env = dict(K=K, B=B, **V)
    dni_ = (("B", (("B", "rd"), "cp")), "K")
    c3 = comp("cp", ("B", "dn"))                                  # (~A->B)->(~B->A)
    cl = comp(comp("cp", "rd"), "dn")                             # (~A->A)->A
    l2 = (("B", ("cp3", (("B", ("cp", "K")), ("cp", "cp3")))), "dni")
    def sub(t, d): return d[t] if t in d else (t if isinstance(t, str) else (sub(t[0], d), sub(t[1], d)))
    l2 = sub(l2, dict(cp3=c3, dni=dni_))
    # T a derived formula: ~T->X, so (T->X)->(~X->~T)->(~X->X)->X
    def T(t): return comp("cp", comp(("B", (l2, t)), cl))
    # ~A->(~~A->B), (~~A->B)->((A->~~A)->(A->B)), and A->~~A removed
    post = comp(l2, "B")                                          # ~A -> ((D->~~A)->(D->B))
    e = comp(post, T(dni_))
    w = comp("cp", comp(("B", e), cl))
    ex = comp(("B", ("B", "K")), comp("cp", comp(("B", comp(e, "K")), cl)))
    ci = comp(("B", e), comp(c3, comp(("B", "K"), cl)))
    i = (w, "K")
    s = Sterm("B", w, ex)
    return env, dict(dni=dni_, cp3=c3, cla=cl, L2=l2, efq=e, W=w, C=ex, cpi=ci, I=i, S=s)

def w_with_exchange():
    """the second formula from the other three of I and V, as the page says"""
    env, t = kbv_terms(); return derived(t["W"], env, W)

# ---------- three- and four-valued tables for the independence claims
def full_table_ok(I, N, des, drop):
    """the axioms of I and V except drop hold, drop fails, detachment sound, and &, or, ~ can be added so that II-IV hold"""
    n = len(I); R = range(n); ax = dict(GI, **V); des = set(des)
    h = {k: holds_fn(f)(I, N, None, None, None, R, des) for k, f in ax.items()}
    good = detach_closed(I, R, des) and all(v for k, v in h.items() if k not in drop) and not any(h[k] for k in drop)
    for H, s in ((II, "and"), (III, "or"), (IV, "iff")):
        good = good and all(cells_two_place(H.values(), s, I, n, des).values())
    return good

INDEP = {  # found by solve_tables (backtracking over all tables)
    "K": ([[0, 2, 2], [0, 2, 2], [0, 0, 0]], [2, 0, 0], [0]),
    "B": ([[0, 3, 2, 1], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 2, 0]], [1, 0, 0, 0], [0]),
    "cp": ([[0, 1, 2], [0, 0, 2], [0, 0, 0]], [2, 0, 0], [0]),
    "rd": ([[0, 1, 1], [0, 0, 0], [0, 0, 0]], [1, 1, 1], [0]),
    "dn": ([[0, 1, 1], [0, 0, 0], [0, 0, 0]], [0, 0, 0], [0])}

def two_valued_indep(group, slot):
    """with -> and ~ two-valued as usual, can & (or, ~) be chosen so that exactly one axiom of the group fails?"""
    R = (0, 1); I = [[0, 1], [0, 0]]; res = {}
    H = {k: holds_fn(f) for k, f in group.items()}
    for e in itertools.product(R, repeat=4):
        t = dict(K=None, D=None, E=None); t[slot] = [e[:2], e[2:]]
        h = {k: g(I, None, t["K"], t["D"], t["E"], R, {0}) for k, g in H.items()}
        f = [k for k in h if not h[k]]
        if len(f) == 1: res[f[0]] = e
    return res

def inside_I(X):
    """is every formula of {K, W, X, B} independent of the other three?  name -> True (a table) / False (derived) / None"""
    ax = dict(K=K, W=W, X=X, B=B); out = {}
    for d in ax:
        rest = {k: v for k, v in ax.items() if k != d}
        tab = separate(list(rest.values()), ax[d], seconds=4)
        if not tab:
            t4 = solve_tables(list(rest.values()), ax[d], 4, seconds=4, neg=False)
            tab = isinstance(t4, tuple)
        out[d] = True if tab else (False if prove(rest, {d: ax[d]}, 5, 18) else None)
    return out

# ---------- page 23
def right_words(vs, m):
    """premises of his form: variables and right-bracketed implications with at most m letters"""
    out = []
    for n in range(1, m + 1):
        for t in itertools.product(vs, repeat=n):
            f = ("var", t[-1])
            for x in reversed(t[:-1]): f = ("imp", ("var", x), f)
            out.append(f)
    return out

def closure(pre):
    have = set(pre); new = True
    while new:
        new = {f[2] for f in have if f[0] == "imp" and f[1] in have} - have; have |= new
    return have

BASIS_ENV = dict(GI, S=S);
def basis():
    i = ("W", "K"); return dict(K="K", B="B", C="C", I=i, S=Sterm("B", "W", "C"))

def imp_chain(pre, e):
    for p in reversed(pre): e = ("imp", p, e)
    return e

def proper_from_I(vs, m, k, general=False, cap=4000):
    """every end formula of every list of k premises: P1->(...->E) derived from I and the proof replayed"""
    b = basis(); n = 0
    prem = right_words(vs, m)
    if general: prem = [f for s in range(1, 8, 2) for f in words(vs, s)][:60]
    for pre in itertools.product(prem, repeat=k):
        for e in closure(pre):
            f = imp_chain(pre, e); t = iprove(f, b); n += 1
            if t is None or not match(result_m(t, GI), f, {}): return False, show(f)
            if n >= cap: return True, n
    return True, n

def words(vs, s):
    if s == 1: return [("var", v) for v in vs]
    out = []
    for l in range(1, s - 1, 2):
        for x in words(vs, l):
            for y in words(vs, s - 1 - l): out.append(("imp", x, y))
    return out

def projection(k, h, t=None):
    """P1->(P2->...->(P_t->P_h)): identical?  derived from I with replayed proof?"""
    t = t or k; f = imp_chain([("var", "P%d" % i) for i in range(1, t + 1)], ("var", "P%d" % h))
    if not taut(f): return False
    p = iprove(f, basis()); return p is not None and match(result_m(p, GI), f, {})

# ---------- page 24
w, f, u = 0, 1, 2; R3 = (0, 1, 2)
def imp_table():
    T = {}; clash = []
    def put(a, b, v):
        if T.setdefault((a, b), v) != v: clash.append((a, b))
    for A in R3: put(A, w, w); put(w, A, A); put(A, A, w); put(f, A, w)
    put(u, f, f)
    return T, clash
IMP = [[imp_table()[0][a, b] for b in R3] for a in R3]
def fill(slot, group):
    c = cells_two_place(group.values(), slot, IMP, 3, {0}); return c
AND = [[min(fill("and", II)[a, b]) for b in R3] for a in R3]
OR = [[min(fill("or", III)[a, b]) for b in R3] for a in R3]
EQ = [[min(fill("iff", IV)[a, b]) for b in R3] for a in R3]
def holds3(s): return holds_fn(s)(IMP, None, AND, OR, EQ, R3, {0})

def conservative(maxleaves=5, vs=("A", "B", "C")):
    """every implicational formula with at most maxleaves letters: derived from I, or refuted in a finite table in
    which I-IV hold (Heyting algebras of the up-sets of small orders)"""
    b = basis(); alg = heyting(); nd = nr = 0
    seen = set()
    for s in range(1, 2 * maxleaves, 2):
        for g in words(vs, s):
            g = rename(g, "v")
            if g in seen: continue
            seen.add(g)
            t = iprove(g, b)
            if t is not None:
                if not match(result_m(t, GI), g, {}): return False, "proof does not replay: " + show(g)
                nd += 1
            else:
                names = sorted(logic.atoms(g))
                def ev(x, v, I): return v[x[1]] if x[0] == "var" else I[ev(x[1], v, I)][ev(x[2], v, I)]
                if not any(ev(g, dict(zip(names, v)), I) != 0 for I, n in alg for v in itertools.product(range(n), repeat=len(names))):
                    return False, "neither derived nor refuted: " + show(g)
                nr += 1
    return True, "%d formulas with at most %d letters: %d derived from I, %d refuted in a table for I-IV" % (nd + nr, maxleaves, nd, nr)

def heyting():
    out = []
    for n, less in ((2, {(0, 1)}), (3, {(0, 1), (0, 2)}), (3, {(0, 1), (1, 2), (0, 2)}), (4, {(0, 1), (0, 2), (0, 3), (1, 3), (2, 3)})):
        ups = [frozenset(x for x in range(n) if m >> x & 1) for m in range(2 ** n)]
        ups = [U for U in ups if all(y in U for x, y in less if x in U)]
        ups.sort(key=lambda U: -len(U)); ix = {U: i for i, U in enumerate(ups)}
        above = {x: {x} | {y for a, y in less if a == x} for x in range(n)}
        I = [[ix[frozenset(x for x in range(n) if all(y not in X or y in Y for y in above[x]))] for Y in ups] for X in ups]
        out.append((I, len(ups)))
    return out
