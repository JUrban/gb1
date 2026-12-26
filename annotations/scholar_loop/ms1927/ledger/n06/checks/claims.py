"""One function a claim; each returns (bool, text). Finite sets are ranges; 'at most' is always a search for a
one-to-one map, as page 39 defines it."""
import os, sys
from itertools import product, permutations, combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import *

def subsets(X):
    X = list(X); return [frozenset(c) for k in range(len(X) + 1) for c in combinations(X, k)]
def at_most(X, Y):
    "X is equinumerous with a subset of Y (search for a one-to-one map)"
    X, Y = list(X), list(Y)
    def go(i, used):
        if i == len(X): return True
        return any(go(i + 1, used | {y}) for y in Y if y not in used)
    return len(X) <= 7 and go(0, frozenset()) if len(Y) <= 5 else (next(permutations(Y, len(X)), None) is not None)
def greater(A, B): return at_most(B, A) and not at_most(A, B)
def equinum(X, Y): return len(X) == len(Y) and at_most(X, Y)
R = range

# ---------- page 39
def L01():
    first = all(len(R(n)) > n for n in R(1, 20))                      # first version: numbers strictly before n
    second = all(len([m for m in R(50) if m <= n]) == n + 1 for n in R(20))   # page 37: 0..n, i.e. Phi(m,n)
    return second and not first, f"strictly before n: gives n, no increase ({first}); 0..n as on page 37: gives n+1 ({second})"
def L02():
    ok = all(greater(subsets(R(a)), R(a)) for a in R(0, 5)); return ok, "a = 0..4, greater in the sense of r18"
def L03():
    n = 0
    for a in R(0, 4):
        P = subsets(R(a))
        for f in product(P, repeat=a):
            n += 1
            if frozenset(x for x in R(a) if x not in f[x]) in f: return False, "diagonal set hit"
    g = contradiction("P <-> ~P")   # d in f(d) <-> d not in f(d), for f(d) = D
    return g, f"diagonal set missed by all {n} maps, a <= 3; ground step d in D <-> not d in D contradictory (any a)"
def L04():
    S = [R(k) for k in R(5)]; G = {(i, j): greater(S[i], S[j]) for i in R(5) for j in R(5)}
    ok = all(G[i, j] == (i > j) for i, j in G)
    # irreflexive, asymmetric for any sets: propositional; p: B<=A, q: A<=B, r: A<=A
    gen = taut("~((P & ~Q) & (Q & ~P))") and contradiction("X & ~X")
    trans = valid_upto("(all x. all y. all z. (L(x,y) & L(y,z) -> L(x,z))) -> ((L(b,a) & ~L(a,b)) & (L(c,b) & ~L(b,c)) -> (L(c,a) & ~L(a,c)))", 3) is None
    return ok and gen and trans, "agrees with > on sizes 0..4; irreflexive, asymmetric; transitive (no countermodel up to 3)"
def L05():
    S = {k: R(k) for k in R(5)}; good = []
    for w in product("AB", repeat=4):
        if all((at_most(*(S[{'A': i, 'B': j}[c]] for c in w[:2])) and not at_most(*(S[{'A': i, 'B': j}[c]] for c in w[2:]))) == (i > j)
               for i in R(5) for j in R(5)): good.append("".join(w))
    real = [g for g in good if g[0] != g[1]]
    return real == ["BAAB"], f"of 16 letterings {good} define >; without an empty first half only {real}"
def L06():
    ok = all((not equinum(R(i), R(j)) and any(equinum(s, R(j)) for s in subsets(R(i)))) == greater(R(i), R(j)) for i in R(5) for j in R(5))
    return ok, "struck first version = final version on sizes 0..4"
def L07():
    ok = all(greater(R(2 ** a), R(a)) for a in R(0, 5))
    g = valid_upto("(all a. G(p,a)) -> all a. ex b. G(b,a)", 3) is None
    return ok and g, "2^a is a greater number for a = 0..4; existence follows from Cantor for every a"
def fams():
    P = subsets(R(3)); return [F for k in R(1, 4) for F in combinations(P, k)]
def L08():
    ok = all(all(M <= frozenset(x for x in R(3) if any(x in N for N in F)) for M in F) for F in fams())
    return ok, f"{len(fams())} families of subsets of a 3-element set"
def L09():
    r = {}
    for nm, c in (("at least one", lambda k, n: k >= 1), ("exactly one", lambda k, n: k == 1), ("every", lambda k, n: k == n)):
        r[nm] = all(all(M <= frozenset(x for x in R(3) if c(sum(x in N for N in F), len(F))) for M in F) for F in fams())
    return r == {"at least one": True, "exactly one": False, "every": False}, f"V contains every representing set: {r}"
# ---------- page 40
def L10():
    ok = all(at_most(M, frozenset().union(*F)) for F in fams() for M in F)
    return ok, "identity maps M into V; checked for all families on 3 elements"
def L11():
    # AB: a<=b, BA: b<=a, BV: b<=v, AV: a<=v, VA: v<=a
    prem = ["AB & ~BA", "AV", "BV", "BV & VA -> BA"]
    return follows(prem, "AV & ~VA"), "ground instances (b > a, a<=v, b<=v, one transitivity) give v > a: a proof"
def L12():
    a = contradiction("(VV & ~VV)")  # v > v
    b = satisfiable_upto("(all x. all y. all z. (L(x,y) & L(y,z) -> L(x,z))) & (all x. ex y. (L(x,y) & ~L(y,x))) & ex v. all x. L(x,v)", 3) is None
    return a and b, "v > v contradictory; no model up to 3 of: transitive, no greatest, v above all"
def L13():
    # von Neumann ordinals inside the hereditarily finite sets of rank < 4
    V = [frozenset()]
    for _ in R(3): V = subsets(V)
    tr = lambda s: all(x <= s for x in s)
    O = frozenset(s for s in V if tr(s) and all(tr(x) for x in s))
    ok = tr(O) and all(tr(x) for x in O) and O not in O and contradiction("P & ~P")
    return ok, f"the {len(O)} ordinals among {len(V)} sets of rank < 4 form an ordinal not among them; all ordinals together: O in O, refuted"
def L16():
    # C(x,s): x a subset of S; O: object of thought = element of S
    return valid_upto("(all x. (O(x) <-> S(x))) & (all x. (C(x) -> O(x))) & (all x. (T(x) <-> C(x))) -> all x. (T(x) -> S(x))", 3) is None, "no countermodel up to 3 (monadic with 4 predicates; ground instance checked: " + str(follows(["O <-> S", "C -> O", "T <-> C"], "T -> S")) + ")"
def L17():
    a = all(greater(subsets(R(k)), R(k)) and not any(equinum(subsets(R(k)), U) for U in subsets(R(k))) for k in R(0, 4))
    return a and follows(["P & ~Q"], "~Q"), "second half of the definition of p39 r18; and |S| = 0..3 by search"
def L18():
    a = follows(["TsubS", "TsubS -> ~TeqT"], "~TeqT") and contradiction("TeqT & ~TeqT")
    return a, "subset U := T; with T equinumerous with itself (identity) contradictory"
def L19():
    base = {"S": lambda k: R(k), "T": lambda k: subsets(R(k))}
    r17 = [x + y for x, y in product("ST", repeat=2) if all(greater(base[x](k), base[y](k)) for k in R(4))]
    pr = {"S": "S", "T": "T"}
    r16 = [x + y + z for x, y, z in product("ST", repeat=3) if x != y and
           taut(f"(({'C' if z == 'S' else 'D'}) -> S) & (T <-> C) -> ({x} -> {y})")]
    r18 = [x for x in "ST" if x == "T"]  # not equinumerous with a subset of S: only what is greater than S
    r18 = [x for x in "ST" if all(not at_most(base[x](k), R(k)) for k in R(4))]
    return r16 == ["TSS"] and r17 == ["TS"] and r18 == ["T"], f"r16 valid only as {r16}, r17 only as {r17}, r18.4 only {r18}"
# ---------- page 41
def rels(n):
    D = list(product(R(n), repeat=2))
    for b in product((0, 1), repeat=len(D)): yield {d for d, x in zip(D, b) if x}
def L20():
    ok = True; c = 0
    for n in (1, 2, 3):
        for E in rels(n):
            ext = [frozenset(x for x in R(n) if (x, y) in E) for y in R(n)]; c += 1
            diag = frozenset(x for x in R(n) if x not in ext[x])      # Cantor's set for the map x -> x
            ok &= diag == frozenset(x for x in R(n) if (x, x) not in E) and diag not in ext
    return ok, f"in all {c} membership structures up to 3: Cantor's set for the identity is Russell's and is no element"
def L21():
    a = satisfiable_upto("ex r. all x. (E(x,r) <-> ~E(x,x))", 3) is None and contradiction("P <-> ~P")
    b = satisfiable_upto("ex r. all x. (E(x,r) <-> E(x,x))", 3) is not None
    return a and b, "with 'nicht' refuted (ground instance x := r), without 'nicht' a model exists"
def L22():
    a = satisfiable_upto("ex r. (T(r) & all x. (E(x,r) <-> (T(x) & ~E(x,x))))", 3) is None
    b = contradiction("T & (P <-> (T & ~P))")
    return a and b, "R of (3) as a thing (1) is refuted by the instance x := R: a proof; no model up to 3"
def L23():
    no1 = True
    for n in (1, 2):
        for E in rels(n):
            for t in subsets(R(n)):
                RR = frozenset(x for x in t if (x, x) not in E)
                no1 &= not any(y in t and RR == frozenset(x for x in R(n) if (x, y) in E) for y in R(n))
    no3 = satisfiable_upto("(ex r. T(r)) & ~ex r. (T(r) & all x. (E(x,r) <-> (T(x) & ~E(x,x))))", 2) is not None
    # (2) dropped: three values, is-a-totality may be undetermined (1/2)
    sol = [(t, e) for t in (0, .5, 1) for e in (0, .5, 1) if e == min(t, 1 - e)]
    no2 = [s for s in sol if .5 in s] != [] and (1, 0) not in sol and (1, 1) not in sol
    return no1 and no3 and no2, f"without (1) or (3) consistent; without (2) Kleene's third value solves it: (T,E) in {sol}"
def cantor_word(rel):
    return all(rel(subsets(R(k)), R(k)) for k in R(0, 4))
def L24(): return False, "as read there is no term of comparison: the clause has no truth value"
def L25():
    r = {"greater": cantor_word(greater), "equal": cantor_word(equinum), "smaller": cantor_word(lambda a, b: greater(b, a))}
    return r == {"greater": True, "equal": False, "smaller": False}, f"{r} for sets of 0..3"
def injective_laws(n, empty=True):
    P = [s for s in subsets(R(n)) if s or empty]
    return P, sum(1 for h in permutations(R(n), len(P)))if len(P) <= n else 0
def L26():
    c = [injective_laws(n)[1] for n in R(0, 5)]; d = [injective_laws(n, False)[1] for n in R(1, 5)]
    return c == [0] * 5, f"laws for 0..4 persons: {c}; if the empty totality is no club, 1..4 persons: {d}"
def L27():
    P = subsets(R(2)); n = sum(1 for h in product(R(2), repeat=len(P)))
    return n > 0, f"without the ban on shared honorary members {n} laws exist for 2 persons: the clause is needed"
def L28():
    c = 0
    for n in (1, 2, 3):
        P = subsets(R(n))
        for h in product(R(n), repeat=len(P)):
            h = dict(zip(P, h)); D = frozenset(h[V] for V in P if h[V] not in V); c += 1
            if h[D] not in D: return False, "counterexample"
    # Q: h(D) in D; instance V := D of the definition: ~Q -> Q
    return True, f"h(D) not in D -> h(D) in D for all {c} choices, 1..3 persons (the ban on sharing not needed)"
def L29():
    # h(D) in D gives V with h(V)=h(D), h(V) not in V; one-to-one: V = D, so h(D) not in D
    a = follows(["Q -> SAME & ~QV", "SAME -> EQ", "EQ -> (QV <-> Q)"], "Q -> ~Q")
    b = not follows(["Q -> SAME & ~QV", "EQ -> (QV <-> Q)"], "Q -> ~Q")
    fam = tot = 0
    for n in (1, 2, 3):
        P = subsets(R(n))
        for k in R(1, n + 1):
            for C in combinations(P, k):
                for h in permutations(R(n), k):
                    tot += 1; D = frozenset(x for V, x in zip(C, h) if x not in V); fam += D in C
    return a and b and fam == 0, f"ground proof, uses the ban on sharing (fails without it); in {tot} one-to-one laws on part of the clubs D never has a member"
def L30():
    # honorary members who DO belong: can such a law include D'?
    hit = 0
    for n in (1, 2, 3):
        P = subsets(R(n))
        for k in R(1, n + 1):
            for C in combinations(P, k):
                for h in permutations(R(n), k):
                    hit += frozenset(x for V, x in zip(C, h) if x in V) in C
    return hit > 0, f"without 'nicht' the club can have an honorary member ({hit} laws): no contradiction"
def L31():
    good = []
    for a, b, c in product((1, 0), repeat=3):   # 1 = 'nicht' stands: r27.8, r27.14, and the (absent) one before r27.21
        f = f"(({'~' if a else ''}P) -> P) & (({'~' if c else ''}P) -> {'~' if b else ''}P)"
        if contradiction(f): good.append((a, b, c))
    return good == [(1, 1, 0)], f"negations at r27.8, r27.14, r27.21 contradictory only as {good}"
def L32(): return False, "as read the first main clause has no finite verb: no obligation is stated"
def L33():
    # obligation on the first half with the second half: contradictory; permission only (may belong) is not
    a = contradiction("(~P -> P) & (P -> ~P)"); b = not contradiction("(P -> ~P)")
    return a and b, "with a verb of obligation contradictory; without the first half satisfiable"
# ---------- page 42
def L36():
    return follows(["M <-> E"], "M <-> E") and valid_upto("(all x. (M(x) <-> E(x))) -> (M(a) <-> E(a))", 3) is None, "instance x := a of the definition"
def L37():
    s = "(all x. (M(x) <-> E(x))) -> ((all x. (M(x) -> F(x))) <-> (all x. (E(x) -> F(x))))"
    # monadic, 3 predicates: 2^3 = 8 elements decide it (finite model property): domains = sets of types
    f = parse(s); types = list(product((0, 1), repeat=3)); n = 0
    for k in R(1, 9):
        for D in combinations(types, k):
            I = {p: {(t,) for t in D if t[i]} for i, p in enumerate("MEF")}; n += 1
            if not holds(f, list(D), I, {}): return False, "countermodel"
    return True, f"valid: monadic, decided by all {n} sets of types"
def L38():
    good = []
    for w in product("EF", repeat=4):   # r13.12, r14.8, r14.15, r15.6; F stands for E_1; M defined by E (r12.9)
        ok = valid_upto(f"(all x. (M(x) <-> E(x))) -> ((M(a) <-> {w[0]}(a)) & ((all x. (M(x) -> {w[1]}(x))) <-> (all x. ({w[2]}(x) -> {w[3]}(x)))))", 2) is None
        if ok: good.append("".join(w))
    return "EFEF" in good and all(g[0] == "E" for g in good), f"valid letterings (F = E_1): {good}; all but EFEF state a triviality"
def L39():
    return valid_upto("(all x. (M(x) <-> R(x))) -> (M(r) <-> R(r))", 3) is None, "instance of L36 with E := red"
def L40():
    d = "(all x. (M(x) <-> E(x))) & (all x. (N(x) <-> F(x))) -> "
    t = ["((ex x. M(x)) <-> (ex x. E(x)))", "((ex x. (M(x) & N(x))) <-> (ex x. (E(x) & F(x))))",
         "((all x. (M(x) <-> N(x))) <-> (all x. (E(x) <-> F(x))))"]
    return all(valid_upto(d + x, 2) is None for x in t), "three further forms (non-empty, common element, same elements): no countermodel up to 2; the general claim is not decided"
