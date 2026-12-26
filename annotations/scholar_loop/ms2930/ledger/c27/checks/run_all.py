"""Ledger checks for pages 110, 111, 112, 114.  Run: python -I -B checks/run_all.py
Hereditarily finite sets are frozensets; a pair as a thing of its own kind is the tuple ('p', x, y)."""
import os, sys
from itertools import product, combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import valid_upto, instance_of, parse, holds, _structures, _signature

O = frozenset()
def pw(s):
    s = list(s); return [frozenset(c) for k in range(len(s) + 1) for c in combinations(s, k)]
V3 = pw(pw(pw([])));  V4 = pw(V3);  V5 = pw(V4)          # 4, 16, 65536 sets
V3 = [x for x in V4 if x <= frozenset([O, frozenset([O])])]
assert (len(V3), len(V4), len(V5)) == (4, 16, 65536)
S = lambda *x: frozenset(x)
D2 = (0, 1)
P2 = list(product(D2, D2));  T3 = [((x, y), z) for x in D2 for y in D2 for z in D2]
VV = list(D2) + P2                                       # individuals and their pairs
dom = lambda R: frozenset(p[0] for p in R)
rng = lambda R: frozenset(p[1] for p in R)
conv = lambda R: frozenset((p[1], p[0]) for p in R)
alpha = lambda R: frozenset((x, (y, z)) for (x, y), z in R)
rot = lambda R: conv(alpha(R))                           # ((x,y),z) -> ((y,z),x)
times = lambda m, n: frozenset(product(m, n))
ok = lambda b, w: ("PASS" if b else "FAIL", w)

CH = {}
def claim(f): CH[f.__name__] = f; return f

# ---------------- page 110
@claim
def L01():
    E = [(x, y) for x in V4 for y in V5 if len(y) <= 2 and x in y]
    return ok(dom(E) == frozenset(V4), "domain of {(x,y): x e y} contains every one of 16 sets x, by y = {x}")
@claim
def L02(): return "not checkable", "demands of existence; with pairs of pairs only infinite universes satisfy the groups together"
@claim
def L03():
    bad = 0; diff = [0, 0]
    for R in pw(T3):
        xy = frozenset((x, y) for (x, y), z in R); xz = frozenset((x, z) for (x, y), z in R); yz = frozenset((y, z) for (x, y), z in R)
        bad += dom(R) != xy; diff[0] += dom(R) != xz; diff[1] += dom(R) != yz
    return ok(bad == 0 and min(diff) > 0, f"256 classes of triples: domain is always the class of (x,y), differs from the (x,z) class in {diff[0]}, from the (y,z) class in {diff[1]}")
@claim
def L04():
    nz = [x for x in V4 if x]
    C = [(x, min(x, key=V4.index)) for x in nz]
    good = all(y in x for x, y in C) and dom(C) == frozenset(nz) and len(C) == len(nz)
    return ok(good and not any(y in O for y in V5), "15 non-empty sets: such a class exists; for 0 no y with y e 0, so the restriction is needed")
@claim
def L05(): return "not checkable", "struck words, repeated at the head of the next row; no claim depends on them"

# ---------------- page 111
IV1 = "(ex x. (A(x) & all y. (M(y) -> E(y,x)))) -> ex x. (A(x) & all y. (M(y) <-> E(y,x)))"
@claim
def L06():
    sets = set(V4); n = 0
    for m in V5:                                         # every class m of members of V4; sets are the members of V4
        if any(m <= x for x in V4):
            n += 1
            if m not in sets: return ok(False, "class without set")
    indep = valid_upto(IV1, 2) is not None
    whole = frozenset(V4); prem = whole not in sets
    return ok(indep and prem, f"true for all 65536 classes of 16 sets ({n} lie in a set); not a theorem of logic; premise needed (class of all 16 is no set)")
@claim
def L07():
    words = "(ex x. (A(x) & all y. (M(y) -> E(y,x)))) -> ex a. (A(a) & all x. (M(x) <-> E(x,a)))"
    return ok(valid_upto(f"({words}) <-> ({IV1})", 3) is None, "words with r05 and formula r09-r10 equivalent, no countermodel up to 3")
@claim
def L08():
    ty = "(all x. all y. (E(x,y) -> A(x) & A(y)))"
    no = IV1[::-1].replace("A(x) & "[::-1], ""[::-1], 1)[::-1]
    c = valid_upto(f"{ty} & ({no}) -> ({IV1})", 3)
    assert no != IV1 and no.count("A(x)") == 1
    return ok(c is not None, f"without the inserted A(x) &: implication back to the formula {'fails' if c else 'has no countermodel up to 3'} under the typing axiom of p.108")
@claim
def L09(): return "not checkable", "a struck beginning, no complete formula"

def ivtwo(things, isA, pairsec):
    """all single-valued R with domain a set a; is there an A-thing b whose elements are exactly the second members?"""
    A = [t for t in things if isA(t)]; bad = []; n = 0
    for k in range(3):
        for a in combinations(A, k):
            for vals in product(things if pairsec else A, repeat=k):
                n += 1
                if not all(isA(v) for v in vals): bad.append(dict(zip(a, vals)))   # x e b requires A(x)
    return n, bad
@claim
def L10():
    p = ("p", O, O); n, bad = ivtwo([O, S(O), p], lambda t: isinstance(t, frozenset), True)
    clause = ivtwo([O, S(O), p], lambda t: isinstance(t, frozenset), False)[1]
    return ok(not bad, f"with second members restricted to A-things {len(clause)} fail; without, {len(bad)} of {n} single-valued classes fail, e.g. the class with the one pair (0,(0,0)): (0,0) e b would need A((0,0)), but it is a B-thing")
@claim
def L11():
    n, bad = ivtwo([O, S(O), S(S(O), S(O, S(O)))], lambda t: isinstance(t, frozenset), True)
    # 'jedes nur in einem Paare': with "set" read as "at most 2 members" multi-valued classes break the axiom, single-valued ones never do
    U = range(4); single = multi = 0
    for a in combinations(U, 2):
        for R in pw([(x, y) for x in a for y in U]):
            if len(dom(R)) == 2 and len(rng(R)) > 2:
                if len(R) == 2: single += 1
                else: multi += 1
    return ok(not bad and single == 0 and multi > 0, f"pairs coded as sets: 0 of {n} fail; single-valued condition needed ({multi} many-valued classes enlarge, {single} single-valued)")
pair = lambda x, y: S(S(x), S(O, S(y)))
@claim
def L12():
    seen = {}
    for x, y in product(V4, V4): seen.setdefault(pair(x, y), []).append((x, y))
    return ok(len(seen) == 256, "256 pairs of 16 sets give 256 different sets (general proof in proofs.md)")
I = lambda a, b: f"(A({a}) & A({b}) & all q. (E(q,{a}) <-> E(q,{b})))"
DEM = f"(all u. all v. all w. ({I('u','v')} & E(u,w) -> E(v,w)))"
DEMH = f"(all u. all v. ({I('u','v')} & M(u) -> M(v)))"            # M = membership in one fixed class c
TY = "(all x. all y. (E(x,y) -> A(x) & A(y)))"
@claim
def L13():
    r = [valid_upto(s, 3) is None for s in (
        f"A(a) -> {I('a','a')}", f"{I('a','b')} -> {I('b','a')}", f"{I('a','b')} & {I('a','c')} -> {I('b','c')}",
        f"{I('a','b')} & E(c,a) -> E(c,b)", f"{I('a','b')} & A(a) -> A(b)")]
    pairs = valid_upto(I('a', 'a'), 1) is not None
    return ok(all(r) and pairs, "reflexive on sets, symmetric, transitive, replacement right of e and in A(): no countermodel up to 3; a = a fails for things that are not sets")

# ---------------- page 112
@claim
def L14():
    c = valid_upto(f"{I('a','b')} & E(a,c) -> E(b,c)", 3)
    return ok(c is not None and valid_upto(f"{DEM} & {I('a','b')} & E(a,c) -> E(b,c)", 2) is None,
              f"not derivable from the definition: countermodel with {c[0] if c else '-'} things, so it has to be demanded")
@claim
def L15():
    c = valid_upto(f"{TY} & {DEM} & {I('a','b')} & M(a) -> M(b)", 3)
    return ok(c is not None, f"not derivable from definition, typing and r04: countermodel with {c[0] if c else '-'} things")
@claim
def L16():
    sg = f"(all x. (A(x) -> ex y. (A(y) & all z. (E(z,y) <-> {I('z','x')}))))"
    goal = f"(A(a) & A(b) -> ({I('a','b')} <-> all x. (E(a,x) <-> E(b,x))))"
    f_p = parse(f"{TY} & {DEM} & {sg}"); f_g = parse(goal); n = 0
    whole = parse(f"({TY} & {DEM} & {sg}) & {goal}")
    for k in (1, 2, 3):
        for d, it, env in _structures(whole, k, 10**6):
            if it["A"] and holds(f_p, d, it, env):
                n += 1
                if not holds(f_g, d, it, env): return ok(False, f"countermodel {it}")
    without = valid_upto(f"{TY} & {sg} -> {goal}", 2)
    return ok(n > 0, f"second identity axiom of p.108 follows in all {n} models up to 3 things with sets; without r04 {'it fails' if without else 'no countermodel up to 2'}")
@claim
def L17():
    s = f"(all c. ({I('a','b')} & E(a,c) -> E(b,c))) <-> ({I('a','b')} -> all x. (E(a,x) -> E(b,x)))"
    return ok(valid_upto(s, 3) is None, "struck r02 equivalent to r04, no countermodel up to 3")
@claim
def L18():
    V = frozenset(VV[:4]); good = all(m | n == V - ((V - m) & (V - n)) for m in pw(V) for n in pw(V))
    m, n = S(1, 2), S(2, 3); cl = {m, n}
    while True:
        new = {x & y for x in cl for y in cl} | {x - y for x in cl for y in cl}
        if new <= cl: break
        cl |= new
    return ok(good and (m | n) not in cl, f"identity holds for all 256 pairs of classes, with V = domain of 3); from m, n alone the two operations reach {len(cl)} classes, the union not among them")
@claim
def L19():
    return ok(all(rng(R) == dom(conv(R)) for R in pw(product(range(3), repeat=2))), "range = domain of the converse, 512 relations on 3 things")
@claim
def L20():
    bad = 0; n = 0
    for R in pw(T3):
        bad += dom(rot(R)) != frozenset((y, z) for (x, y), z in R)
        bad += conv(dom(rot(rot(R)))) != frozenset((x, z) for (x, y), z in R)
        for m in pw(P2):
            n += 1
            bad += R & rot(rot(times(m, VV_))) != frozenset(t for t in R if (t[0][1], t[1]) in m)
            bad += R & rot(times(conv(m), VV_)) != frozenset(t for t in R if (t[0][0], t[1]) in m)
    return ok(bad == 0, f"7) for 256 classes of triples, 8) for {n} pairs (R, m): both parts from converse, domain, product, intersection and the re-bracketing")
VV_ = VV
@claim
def L21():
    good = all(any(not (y & a) for y in a) for a in V5 if a)
    return ok(good, "true for all 65535 non-empty sets of V5; the set with itself as only element would refute it, so it is a real addition")

trans = lambda a: all(c <= a for c in a)
def nat(n):
    s = O
    for _ in range(n): s = s | S(s)
    return s
N = [nat(i) for i in range(5)]
def def1(a, proper=True):
    return a == frozenset(b for b in pw(a) if trans(b) and (b != a or not proper))
@claim
def L22():
    got = [a for a in V5 if trans(a) and def1(a)]
    # a set satisfying the definition has only subsets as elements, so it is transitive: the filter loses nothing
    noproper = [a for a in V5 if trans(a) and def1(a, False)]
    return ok(set(got) == set(N) and not noproper, f"among 65536 sets exactly {len(got)}: 0,1,2,3,4; without 'echte' there is none")
def graphs(n):
    """extensional digraphs on n points: ext[i] = frozenset of the elements of i"""
    for t in product(pw(range(n)), repeat=n):
        if len(set(t)) == n: yield t
def order_type_ok(e, ext):
    """e is transitive and strictly linearly ordered by membership (finite: well-ordered)"""
    return (all(ext[c] <= e for c in e) and all(c not in ext[c] for c in e) and
            all(c == d or (c in ext[d]) != (d in ext[c]) for c in e for d in e) and
            all(b in ext[d] for d in e for c in ext[d] for b in ext[c]))
@claim
def L23():
    n = o1 = o2bad = 0; tr = lambda T, ext: all(ext[c] <= T for c in T)
    for k in range(1, 5):
        for ext in graphs(k):
            for i in range(k):
                n += 1; e = ext[i]
                one = {ext[b] for b in e} == {T for T in pw(e) if T != e and tr(T, ext)}
                two = tr(e, ext) and all(tr(ext[c], ext) for c in e)
                if one != order_type_ok(e, ext): return ok(False, f"first definition wrong in {ext} at {i}")
                o1 += one; o2bad += two and not order_type_ok(e, ext)
    return ok(o1 > 0, f"without foundation: {n} points of all extensional membership relations on 1 to 4 things, first definition = transitive and well-ordered in each; the second admits {o2bad} false ones")
@claim
def L24():
    got = [a for a in V5 if trans(a) and all(trans(c) for c in a)]
    onlyself = sum(trans(a) for a in V5); onlyel = sum(all(trans(c) for c in a) for a in V5)
    return ok(set(got) == set(N), f"with foundation: among 65536 sets exactly 0..4; 'itself' alone admits {onlyself}, 'each element' alone {onlyel}")
@claim
def L25(): return "not checkable", "choice of a word in the definition of 'vollzaehlig'; only 'has the elements of c as elements' gives a condition to compute (used in L22-L24)"

# ---------------- page 114
@claim
def L26():
    try: parse("x)A(x) -> A(a)"); return ok(False, "?")
    except ValueError: return "FAIL", "as typed no formula: a closing bracket without an opening one"
@claim
def L27(): return ok(valid_upto("(all x. A(x)) -> A(a)", 4) is None, "with the bracket: no countermodel up to 4; the formula of p.63")
@claim
def L28(): return "not checkable", "remark on which expressions are admitted as formulas"

# A schematic rule premise => conclusion, tested by meaning: X runs over all k values of a formula variable
# (k = 2: no argument, or one argument and 1 thing; k = 4: one argument and 2 things); p is any other variable.
def sound(prem, concl, k, fa_dep=False):
    """fA: values of the letter without the shown place (depends on p, and on A too if fa_dep); fB[A][p]"""
    Xs = range(k); ps = (0, 1); n = 0
    fAs = list(product((0, 1), repeat=2 * k)) if fa_dep else [t * k for t in product((0, 1), repeat=2)]
    for g in fAs:
        G = lambda A, p: g[2 * A + p]
        for b in product((0, 1), repeat=2 * k):
            B = lambda A, p: b[2 * A + p]
            if all(prem(G, B, A, p, Xs) for A in Xs for p in ps):
                n += 1
                if not all(concl(G, B, A, p, Xs) for A in Xs for p in ps): return False, n
    return True, n
P_ab = lambda G, B, A, p, Xs: not G(A, p) or B(A, p)
P_all = lambda G, B, A, p, Xs: not G(A, p) or all(B(X, p) for X in Xs)
P_ba = lambda G, B, A, p, Xs: not B(A, p) or G(A, p)
P_ex = lambda G, B, A, p, Xs: not any(B(X, p) for X in Xs) or G(A, p)
NONE = lambda *a: True
@claim
def L29():
    r = sound(NONE, P_all, 2)
    return ok(r[0], "rule as transcribed has no premise; then every A -> (X)B(X) could be set up, refuted by A true, B false")
@claim
def L30():
    a, b = sound(P_ab, P_all, 2), sound(P_ab, P_all, 4); v = sound(P_ab, P_all, 2, True)
    w = sound(P_ba, P_all, 2)
    return ok(a[0] and b[0] and not v[0] and not w[0], f"premise A -> B(A): sound in all {a[1]}+{b[1]} cases; unsound if A also stands in the first formula, unsound with premise B(A) -> A")
@claim
def L31():
    a, b = sound(P_all, P_ab, 2), sound(P_all, P_ab, 4); v = sound(P_all, P_ab, 2, True)
    return ok(a[0] and b[0] and v[0], f"converse sound in all {a[1]}+{b[1]} cases, even without the condition on A")
@claim
def L32():
    r = [sound(P_ba, P_ex, k)[0] for k in (2, 4)] + [sound(P_ex, P_ba, k)[0] for k in (2, 4)]
    return ok(all(r) and not sound(P_ba, P_ex, 2, True)[0], "rule for (EX): B(A) -> A to (EX)B(X) -> A and back sound in all cases; forward needs the condition on A")
# derivations as terms: ('imp',F,G), ('all',body), ('ex',body), body with 'X' free, ('F',arg) = the formula 𝔄 at arg
F = lambda t: ("F", t)
def put(b, t): return t if b == "X" else tuple(put(x, t) for x in b) if isinstance(b, tuple) else b
def conv_all(f): assert f[0] == "imp" and f[2][0] == "all"; return ("imp", f[1], put(f[2][1], "A"))
def conv_ex(f): assert f[0] == "imp" and f[1][0] == "ex"; return ("imp", put(f[1][1], "A"), f[2])
ALL, EX = ("all", F("X")), ("ex", F("X"))
@claim
def L33(): return ok(instance_of("Q -> Q", "A -> A") is not None and instance_of("Q -> Q", "A -> A") is not False, "r13 is A -> A with (X)F(X) for A")
@claim
def L34(): return ok(conv_all(("imp", ALL, ALL)) == ("imp", ALL, F("A")), "converse rule applied to r13 gives r14 letter by letter")
@claim
def L35(): return ok(conv_ex(("imp", EX, EX)) == ("imp", F("A"), EX), "r15 is A -> A with (EX)F(X); converse rule for (EX) gives r16 letter by letter")
@claim
def L36():
    good = True
    for k in (2, 4, 16):
        for f in (product((0, 1), repeat=k) if k < 16 else [tuple(i >> j & 1 for j in range(16)) for i in range(65536)]):
            good &= (not all(f) or min(f) == 1) and all((not all(f) or v) and (not v or any(f)) for v in f)
    return ok(good, "r14 and r16 true for every F(X), X with one argument over 1, 2 and 4 things")

if __name__ == "__main__":
    for k, f in CH.items():
        r, w = f(); print(k, r, w, sep="\t", flush=True)
