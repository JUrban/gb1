"""Referee's own checks; independent of proof/checks (standard library only)."""
import itertools
def K(i, ok, s): print(f"J{i:02d} {'PASS' if ok else 'FAIL'} {s}")

# ---- the statement on the propositional fragment: derivability computed as a closure, not assumed
# a formula in the letters p, q is its truth table (4 bits); identical formula = 15
def val(f, p, q): return f >> (2 * p + q) & 1
def mk(fun): return sum(fun(p, q) << (2 * p + q) for p in (0, 1) for q in (0, 1))
SUBS = {f: {mk(lambda p, q: val(f, val(g, p, q), val(h, p, q))) for g in range(16) for h in range(16)} for f in range(16)}
def derivable(prem):
    """everything derivable from identical formulas and prem by substitution and the Schlussschema"""
    S = {15, prem}
    while True:
        N = set(S)
        for f in S: N |= SUBS[f]
        for f in S:
            for g in range(16):
                if (15 & ~f | g) in S: N.add(g)
        if N == S: return S
        S = N
D = {f: derivable(f) for f in range(16)}
clos = lambda f: f == 15                       # (X)(Y)F is true exactly if F is identical
bad = [(a, b) for a in range(16) for b in range(16) if (b in D[a] and a in D[b]) != (clos(a) == clos(b))]
K(1, not bad, f"all 256 pairs of truth functions in two letters: deductively equal exactly when the closures are equivalent ({len(bad)} exceptions)")
bad = [(a, b) for a in range(16) for b in range(16) if (b in D[a]) != (not clos(a) or clos(b))]
K(2, not bad, "same 256 pairs, one direction: B derivable from A exactly when cl A -> cl B is true")
eqo = sum(1 for a in range(16) for b in range(16) if b in D[a] and a in D[b] and a != b)
K(3, eqo > 0, f"{eqo} ordered pairs are deductively equal but not transformable, so binding matters")

# ---- the cases of the lemma, on all domains of 1..3 things
# V, P1: predicates of the one thing a (tuples of bits); U, P0: propositions
imp = lambda x, y: (not x) or y
def models(n):
    for V in itertools.product((0, 1), repeat=n):
        for P in itertools.product((0, 1), repeat=n):
            for U in (0, 1): yield V, P, U
def rule_ok(kind, closed):
    """for every interpretation: the given line true for every a  =>  the new line true for every a"""
    for n in (1, 2, 3):
        for V, P, U in models(n):
            if closed and len(set(P)) != 1: continue
            d = range(n)
            if kind == "ex":
                if all(imp(P[a], imp(V[a], U)) for a in d) and not all(imp(P[a], imp(any(V), U)) for a in d): return False
            else:
                if all(imp(P[a], imp(U, V[a])) for a in d) and not all(imp(P[a], imp(U, all(V))) for a in d): return False
    return True
K(4, rule_ok("all", True), "case 5 with a premise not containing a: the step is sound on all models of 1..3 things")
K(5, rule_ok("ex", True), "case 6 with a premise not containing a: the step is sound on all models of 1..3 things")
K(6, not rule_ok("ex", False), "case 6 from its cited condition alone (a not in U, premise may hold a): the step fails, e.g. P = A(a), V = not A(a)")
K(7, not rule_ok("all", False), "case 5 with a premise holding a: the step fails")
# the concrete countermodel for case 6: two things, A true of the first only, B false
A, B = (1, 0), 0
given = all(imp(A[a], imp(not A[a], B)) for a in (0, 1))
new = all(imp(A[a], imp(any(not x for x in A), B)) for a in (0, 1))
K(8, given and not new, "countermodel: A(a) -> (not-A(a) -> B) holds everywhere, A(a) -> ((Ex)not-A(x) -> B) does not; a is not in B")

# ---- case 7: the converse rule needs no condition on the premise (formula variable A ranges over subsets)
ok = True
for n in (1, 2):
    subsets = list(itertools.product((0, 1), repeat=n))
    for F in itertools.product((0, 1), repeat=len(subsets)):       # any property of predicates
        for G in itertools.product((0, 1), repeat=len(subsets)):   # premise, may depend on the free A
            if all(imp(G[i], all(F)) for i in range(len(subsets))):
                ok &= all(imp(G[i], F[i]) for i in range(len(subsets)))
K(9, ok, "case 7: from G -> (X)F(X) to G -> F(A) is sound even if G holds A (1 and 2 things)")

# ---- the pair A(a), (x)A(x) of page 071: closures agree on every model, open formulas do not
ok = all(all(V[a] for a in range(n)) == all(all(V) for _ in range(n)) for n in (1, 2, 3, 4) for V in itertools.product((0, 1), repeat=n))
op = any(V[0] != all(V) for V in itertools.product((0, 1), repeat=2))
K(10, ok and op, "A(a) and (x)A(x): closures equivalent in 1..4 things, open formulas not equivalent")
