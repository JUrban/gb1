import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import derivation as d, herbrand as h
from presburger import *
n = [0]
def K(ok, text):
    n[0] += 1; print(f"K{n[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

# --- 1. derivations -----------------------------------------------------------------------------------------
log = dict(d.run()); bad = [k for k, v in log.items() if not v]
K(log["W"], "Umkeind and identity give W (only 'one x for each u' is used)")
main = [k for k in log if k[0] != "F" and k != "W"]
K(not [k for k in main if not log[k]], f"D2 without identity gives an irreflexive transitive relation without last thing: {len(main)} steps, bad {bad}")
K(all(log[k] for k in ("F0", "F1", "F2")), "D1 has no finite model: induction over finite sets, 3 steps")
K(not h.prove([d.S["dJ"], d.S["dQ"], d.S["Q2"], d.S["Q3"]], d.S["J4"]) and not h.prove([d.S["W"]], d.UMK[0])
  and not h.prove(["all x. ex y. R(x,y)"], "ex y. all x. R(x,y)"), "control: three false inferences are not shown (first: J4 without W)")

# --- 2. the same construction, carried out on every relation of small domains ---------------------------------
def rels(m):
    for b in range(1 << (m * m)): yield np.array([(b >> i) & 1 for i in range(m * m)], bool).reshape(m, m)
mm = lambda a, b: (a.astype(int) @ b.astype(int)) > 0
def Wok(Y):
    C = mm(Y, Y.T); sub_ = ~mm(Y.T, ~Y)            # sub_[x,y]: every predecessor of x is one of y
    return not (C & ~sub_).any()
def order(Y):
    m = len(Y); P = Y.T; Q = np.array([[(P[a] == P[b]).all() for b in range(m)] for a in range(m)])
    J = mm(Q, Y); C = J.copy()
    for _ in range(m): C = C | mm(C, J)
    E = ~Y.any(0); N = E | C[E].any(0) if E.any() else E
    return N, (N[:, None] & C) | (~N[:, None] & N[None, :])
def irr(L): return not L.diagonal().any()
def tra(L): return not (mm(L, L) & ~L).any()
good = seen = total = viol = 0; tcl = []
for m in (1, 2, 3, 4):
    c = 0
    for Y in rels(m):
        tot, non = Y.any(1).all(), not Y.any(0).all()
        if tot and non and tra(Y): c += 1
        if Wok(Y):
            N, L = order(Y); seen += 1; good += irr(L) and tra(L) and not (N[:, None] & Y & ~L).any()
            total += tot and non
        elif not viol and m == 3:
            N, L = order(Y); viol = not irr(L)
    tcl.append(c)
K(good == seen and total == 0, f"on all {seen} relations with W on 1-4 things the constructed relation is irreflexive, transitive, extends Y on N; none is total with a first thing")
K(tcl[1:] == [2, 33, 804] and viol, f"with transitivity in place of W finite models exist {tcl}; without W the construction can fail")

# --- 3. infinite structures given by rules on the natural numbers: decided completely ---------------------------
plus = lambda k: (lambda s, t: eq(t, add(s, T(k))))
par = lambda s, r: dv(2, add(s, T(-r)))
ev, od = (lambda s: par(s, 0)), (lambda s: par(s, 1))
pairs = lambda s, t: Or(And(ev(s), Or(plus(2)(s, t), plus(3)(s, t))), And(od(s), Or(plus(1)(s, t), plus(2)(s, t))))
mix = lambda s, t: Or(And(ev(s), plus(2)(s, t)), And(od(s), eq(s, t)))
chain = lambda s, t: Or(And(ev(s), ev(t), lt(s, t)), And(od(s), eq(s, t)))
mixL = lambda s, t: Or(And(ev(s), ev(t), lt(s, t)), And(od(s), ev(t)))
pairL = lambda s, t: Or(And(ev(s), lt(add(s, T(1)), t)), And(od(s), lt(s, t)))
def true(R):
    c = clauses(R); return {k for k in c if c[k] is True}
D1, D2, D2W = {"irr", "tra", "tot"}, {"umk", "ein", "tot", "non"}, {"W", "tot", "non"}
a = true(lt); K(D1 <= a and "W" not in a, "x<y: D1 holds, W does not (D1 and D2 take different relations)")
a, b = true(plus(1)), true(lambda s, t: eq(t, mul(s, 2)))
K(D2 <= a and D2 <= b and D2W <= a & b and not "tra" in a | b,"y=x+1 and y=2x: D2 and D2W hold, transitivity does not")
a = true(pairs); K(D2W <= a and not a & {"umk", "ein"}, "pairs, each member joined to both of the next pair: D2W holds, Umkeind fails")
K(D1 <= true(pairL), "pairs: the constructed order satisfies D1")
a, b, c = true(mix), true(chain), true(mixL)
K(D2 <= a and "irr" not in b and D1 <= c, "even x -> x+2, odd x fixed: D2 holds; the bare chain order is not irreflexive; with the outside things below it satisfies D1")

# --- 4. models without choice ------------------------------------------------------------------------------------
def orbit_relations(pts, typ):
    ts = sorted({typ(a, b) for a in pts for b in pts}); idx = np.array([[ts.index(typ(a, b)) for b in pts] for a in pts])
    for bits in range(1 << len(ts)): yield np.array([(bits >> i) & 1 for i in range(len(ts))], bool)[idx]
def eqtype(E):
    return lambda a, b: (a if a in E else -1, b if b in E else -1, a == b)
def ordtype(E):
    pos = lambda a: (sum(e < a for e in E), a in E)
    return lambda a, b: (pos(a), pos(b), (a > b) - (a < b))
# atoms with = only: a point outside E sees every kind of point, so totality is read off on the sample
c1 = tot_ = 0
for k in (0, 1, 2):
    for Y in orbit_relations(range(k + 4), eqtype(set(range(k)))):
        tot_ += 1; c1 += irr(Y) and tra(Y) and Y.any(1).all()
K(c1 == 0, f"atoms with equality only, up to 2 fixed atoms: none of the {tot_} symmetric relations satisfies D1")
c1 = cw = tot_ = 0
for k in (0, 1):
    pts = list(range(5 * (k + 1) + k)); E = {5} if k else set(); mid = [i for i in pts if i in E or i % 6 == 2]
    for Y in orbit_relations(pts, ordtype(E)):
        tot_ += 1; t = Y[mid].any(1).all(); non = (~Y[:, mid].any(0)).any()
        c1 += irr(Y) and t and tra(Y)      # five points of each stretch show every triple and quadruple of places
        cw += t and non and Wok(Y)
K(c1 > 0 and cw == 0, f"dense order of atoms, up to 1 fixed atom: {c1} of the {tot_} symmetric relations satisfy D1, none D2W")
okp = cnt = 0; sw = [(0, 1, 3, 2, 4, 5), (0, 1, 2, 3, 5, 4)]
for f in itertools.permutations(range(6)):
    if all(f[s[i]] == s[f[i]] for s in sw for i in range(6)):
        cnt += 1; okp += {f[2], f[3]} == {2, 3} and {f[4], f[5]} == {4, 5}
K(cnt > 0 and okp == cnt, f"pairs of atoms, one pair fixed: all {cnt} symmetric one-one maps on 3 pairs carry each unfixed pair onto itself")

# --- 5. added for the mend of section 6 ----------------------------------------------------------------------------
# the counterexamples written out in section 6, by plain arithmetic, and the decided value (False, not merely "not True")
less, succ, dbl = (lambda x, y: x < y), (lambda x, y: y == x + 1), (lambda x, y: y == 2 * x)
pair = lambda x, y: y // 2 == x // 2 + 1
notW = lambda r, x, y, u, v: r(x, u) and r(y, u) and r(v, x) and not r(v, y)
notT = lambda r, x, y, z: r(x, y) and r(y, z) and not r(x, z)
dec = [clauses(lt)["W"], clauses(plus(1))["tra"], clauses(lambda s, t: eq(t, mul(s, 2)))["tra"], clauses(pairs)["umk"]]
K(notW(less, 1, 0, 2, 0) and notT(succ, 0, 1, 2) and notT(dbl, 1, 2, 4) and pair(0, 2) and pair(1, 2) and all(x is False for x in dec),
  "section 6: the four counterexamples hold in plain arithmetic, and the procedure decides the four clauses as false")
# the orders tested in K10 and K11, compared with the construction of section 2 (numbers below 60, compared below 40;
# every relation used leads from a number to one not smaller, so nothing below 40 depends on the cut)
def constructed(r, M=60):
    R = range(M); P = [frozenset(x for x in R if r(x, u)) for u in R]
    J = [{u for w in R if P[w] == P[x] for u in R if r(w, u)} for x in R]; C = [set() for _ in R]
    for x in reversed(R):
        new = set(J[x])
        while new: C[x] |= new; new = {u for y in new for u in J[y]} - C[x]
    E = [x for x in R if not P[x]]; N = set(E).union(*[C[e] for e in E])
    return (lambda x, y: y in C[x]), (lambda x, y: y in C[x] if x in N else y in N)
same = lambda f, g: all(f(x, y) == g(x, y) for x in range(40) for y in range(40))
num = lambda R: (lambda x, y: R(T(x), T(y)) is True)
kp, lp = constructed(pair); km, lm = constructed(num(mix))
K(same(pair, num(pairs)) and same(lp, num(pairL)) and same(km, num(chain)) and same(lm, num(mixL)),
  "the rules used in K10 and K11 are the chain and the order constructed in section 2, on all pairs of numbers below 40")
