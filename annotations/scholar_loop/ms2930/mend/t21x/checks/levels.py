"""Section 5, second model: the levels L0 = E, L(n+1) = the J-successors of Ln are pairwise disjoint and not empty.
steps():      each step of the induction, by herbrand.prove, from the premises the text names.
relations():  all relations with W on 1-5 things.      window(): n -> n+1, n+2 on the numbers (the referee's example)."""
import itertools
from herbrand import prove

dQ = "all x. all y. (Q(x,y) <-> (all v. (Y(v,x) <-> Y(v,y))))"
dJ = "all x. all u. (J(x,u) <-> (ex w. (Q(w,x) & Y(w,u))))"
dE = "all x. (E(x) <-> (all y. ~Y(y,x)))"
INV = "all x. all u. all v. ((J(x,u) & Q(u,v)) -> J(x,v))"        # section 2, 2
UNI = "all x. all y. all u. ((J(x,u) & J(y,u)) -> Q(x,y))"        # section 2, 2 (from W)
J1 = "all x. all u. (Y(x,u) -> J(x,u))"                           # section 2, 2
W = "all x. all y. all u. all v. ((Y(x,u) & Y(y,u) & Y(v,x)) -> Y(v,y))"
def succ(a, b): return f"all u. ({b}(u) <-> (ex w. ({a}(w) & J(w,u))))"
def clo(a): return f"all x. all y. (({a}(x) & Q(x,y)) -> {a}(y))"
def disj(a, b): return f"all x. ~({a}(x) & {b}(x))"

def steps():
    """A = Lm, B = L(m+1), C = L(n-1), D = Ln, with n > m+1."""
    return [
        ("E closed under same predecessors", prove([dQ, dE], clo("E"))),
        ("a later level closed", prove([succ("A", "B"), INV], clo("B"))),
        ("E meets no later level", prove([succ("C", "D"), dJ, dE], disj("E", "D"), depth=2)),
        ("Lm, L(n-1) disjoint -> L(m+1), Ln disjoint",
         prove([succ("A", "B"), succ("C", "D"), UNI, clo("A"), disj("A", "C")], disj("B", "D"))),
        ("E not empty", prove(["ex x. all y. ~Y(y,x)", dE], "ex x. E(x)")),
        ("the next level not empty", prove([succ("A", "B"), J1, "all x. ex y. Y(x,y)", "ex x. A(x)"], "ex x. B(x)")),
    ]
def control():
    """without the uniqueness of 2, 2 the induction step is not shown"""
    return prove([succ("A", "B"), succ("C", "D"), clo("A"), disj("A", "C")], disj("B", "D"))

# a relation is the list P: P[u] = set of the predecessors of u
def has_W(P): return all(P[x] <= P[y] for p in P for x in p for y in p)
def data(P):
    n = len(P); Q = lambda a, b: P[a] == P[b]
    PJ = [{x for x in range(n) if any(Q(w, x) for w in P[u])} for u in range(n)]
    return Q, PJ, {u for u in range(n) if not P[u]}
def unique(P):
    Q, PJ, _ = data(P); return all(Q(x, y) for p in PJ for x in p for y in p)
def levels(P, k):
    _, PJ, E = data(P); out = [E]
    for _ in range(k): out.append({u for u in range(len(P)) if PJ[u] & out[-1]})
    return out
def disjoint(ls): return all(not a & b for a, b in itertools.combinations(ls, 2))
def with_W(n):
    subs = [frozenset(i for i in range(n) if b >> i & 1) for b in range(1 << n)]
    def go(P):
        if len(P) == n: yield P; return
        for p in subs:
            R = P + [p]; k = len(R)
            if all(len({R[x] for x in q if x < k}) <= 1 for q in R): yield from go(R)
    return go([])
def relations():
    seen = good = 0
    for n in (1, 2, 3, 4, 5):
        for P in with_W(n):
            seen += 1; good += has_W(P) and unique(P) and disjoint(levels(P, n + 1))
    return seen, good
def all_small():
    """every relation on 1-3 things: (meeting levels, of these with uniqueness)"""
    meet = u = 0
    for n in (1, 2, 3):
        subs = [frozenset(c) for k in range(n + 1) for c in itertools.combinations(range(n), k)]
        for P in itertools.product(subs, repeat=n):
            if not disjoint(levels(P, n + 1)): meet += 1; u += unique(P)
    return meet, u
def window(M=30):
    """arrows only go up, so what is asked about the numbers below M is exact"""
    P = [frozenset(x for x in (u - 1, u - 2) if x >= 0) for u in range(M)]
    Q, PJ, E = data(P); ls = levels(P, 2)
    up = all(all(x < u for x in PJ[u]) for u in range(M))          # J only goes up: no chain returns
    return up, ls, {0, 1} <= PJ[2] and not Q(0, 1), has_W(P)
