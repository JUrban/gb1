"""The referee's own checks; nothing of the first reader's code is used."""
from itertools import product, combinations
from math import isqrt
CNT = [0, 0]
def out(ok, txt):
    CNT[0] += 1; CNT[1] += bool(ok)
    print(f"J{CNT[0]:02d} {'PASS' if ok else 'FAIL'} {txt}")
lt = lambda x, y: y[1] * x[0] < y[0] * x[1]      # r16, r17
eq = lambda x, y: y[1] * x[0] == y[0] * x[1]     # r18
FR = lambda N: list(product(range(1, N + 1), repeat=2))
add = lambda x, y: (y[1] * x[0] + y[0] * x[1], x[1] * y[1])
mul = lambda x, y: (x[0] * y[0], x[1] * y[1])

# --- step 1: Z on real sets, by closing off under elements
W = [frozenset()]
for _ in range(40): W.append(frozenset([W[-1]]))
def Z(x):
    M, todo = set(), [x]
    while todo:
        y = todo.pop()
        if y not in M: M.add(y); todo += list(y)
    return M
ZZ = [Z(w) for w in W]
out(ZZ[0] == {W[0]} and all(ZZ[i + 1] == ZZ[i] | {W[i + 1]} and W[i + 1] not in ZZ[i] for i in range(40)),
    "Z(0)={0}, Z(Sb)=Z(b)+{Sb}, Sb not in Z(b), closure under elements, b<40")
out(all((W[i] in ZZ[j]) == (i <= j) for i in range(41) for j in range(41)), "a in Z(b) is the usual order, up to 40")

# --- fractions, computed
A = FR(5)
bad = {k: 0 for k in 'F3 F4 F5 F6 F13 F14 F15 F16'.split()}
for x, y, z in product(A, repeat=3):
    e1, l1, e2, l2 = eq(x, y), lt(x, y), eq(y, z), lt(y, z)
    bad['F3'] += e1 and e2 and not eq(x, z); bad['F4'] += l1 and l2 and not lt(x, z)
    bad['F5'] += e1 and l2 and not lt(x, z); bad['F6'] += l1 and e2 and not lt(x, z)
    bad['F13'] += e1 and not eq(add(x, z), add(y, z)); bad['F14'] += l1 and not lt(add(x, z), add(y, z))
    bad['F15'] += e1 and not eq(mul(x, z), mul(y, z)); bad['F16'] += l1 and not lt(mul(x, z), mul(y, z))
out(not any(bad.values()), f"F3-F6, F13-F16 on all triples of fractions with members 1..5 ({len(A)**3})")
B = FR(12)
out(all(eq(x, x) and eq(x, y) == eq(y, x) and lt(x, y) + eq(x, y) + lt(y, x) == 1 for x in B for y in B), "F1, F2, F7, members 1..12")
med = lambda x, y: (x[0] + y[0], x[1] + y[1])
out(all(not lt(x, y) or lt(x, med(x, y)) and lt(med(x, y), y) for x in B for y in B), "F8, members 1..12")
out(all(lt(x, (2 * x[0], x[1])) and lt((x[0], 2 * x[1]), x) and lt(x, (x[0] + 1, 1)) for x in FR(40)), "F9-F11, members 1..40")
out(all(lt((m, 1), (p, 1)) == (m < p) and eq((m, 1), (p, 1)) == (m == p) for m in range(1, 60) for p in range(1, 60)), "F12, below 60")
out(eq((1, 1), (0, 0)) and eq((0, 0), (2, 1)) and not eq((1, 1), (2, 1)), "F17: with 0 admitted ~ is not transitive")

# --- the transitive laws for ALL numbers: with p.n = q.m + d and r.q = s.p + e the identity
#     q(rn) - q(sm) = n.e + s.d.  Exact polynomial arithmetic (monomials -> coefficients), no sampling
def V(v): return {(v,): 1}
def pa(a, b, k=1):
    r = dict(a)
    for m, c in b.items():
        r[m] = r.get(m, 0) + k * c
        if not r[m]: del r[m]
    return r
def pm(a, b):
    r = {}
    for m, c in a.items():
        for n, d in b.items(): r = pa(r, {tuple(sorted(m + n)): c * d})
    return r
m_, n_, p_, q_, r_, s_ = map(V, 'mnpqrs')
d_ = pa(pm(p_, n_), pm(q_, m_), -1); e_ = pa(pm(r_, q_), pm(s_, p_), -1)
lhs = pm(q_, pa(pm(r_, n_), pm(s_, m_), -1))
out(pa(lhs, pa(pm(n_, e_), pm(s_, d_)), -1) == {}, "F3-F6 for all numbers: q(rn-sm) = n(rq-sp) + s(pn-qm), an identity; n,s,q > 0 gives all four")
g1 = pa(pm(pa(m_, p_), n_), pm(pa(n_, q_), m_), -1); g2 = pa(pm(p_, pa(n_, q_)), pm(q_, pa(m_, p_)), -1)
out(g1 == d_ and g2 == d_, "F8 for all numbers: both differences are pn-qm")
# x=(m,n), z=(r,s), y=(p,q); D = rn - sm
D = pa(pm(r_, n_), pm(s_, m_), -1)
sumx, nx = pa(pm(q_, m_), pm(p_, n_)), pm(n_, q_); sumz, nz = pa(pm(q_, r_), pm(p_, s_)), pm(s_, q_)
c1 = pa(pm(sumz, nx), pm(nz, sumx), -1); c2 = pa(pm(pm(r_, p_), nx), pm(nz, pm(m_, p_)), -1)
out(c1 == pm(pm(q_, q_), D) and c2 == pm(pm(p_, q_), D), "F13-F16 for all numbers: the differences are q.q.D and p.q.D")

# --- cuts: sets given by a rule; clauses tested on a finite window of members, (4) with a witness from a larger one
Wn, Big = FR(9), FR(60)
def clauses(C):
    IN, bigin = [x for x in Wn if C(x)], [y for y in Big if C(y)]
    return (bool(IN), any(not C(x) for x in Wn), all(C(x) for y in IN for x in Wn if lt(x, y)),
            all(any(lt(x, y) for y in bigin) for x in IN))
resp = lambda C: all(C(x) == C(y) for x in Wn for y in Wn if eq(x, y))
G = lambda x: lt(x, (1, 1)) or x == (1, 1)
out(clauses(G) == (True, True, True, False) and G((1, 1)) and eq((2, 2), (1, 1)) and not G((2, 2)),
    "C1 does not follow from F5 and (3): {x<1}+{(1,1)} has (1),(2),(3), holds (1,1) and not (2,2); only (4) fails")
H = lambda x: lt(x, (1, 1)) or x == (2, 2)
out(clauses(H)[:3] == (True,) * 3 and not all(H(x) for x in Wn if G(x)) and not all(G(x) for x in Wn if H(x)),
    "C2 also needs (4): that set and {x<1}+{(2,2)} have (1)-(3) and neither contains the other")
cuts = [(lambda x, u=u: lt(x, u)) for u in FR(5)] + [(lambda x, k=k: x[0] ** 2 < k * x[1] ** 2) for k in (2, 3, 5, 7)]
out(all(clauses(C) == (True,) * 4 and resp(C) for C in cuts), f"C1, C3 on {len(cuts)} cuts, four of them irrational")
sets = [frozenset(x for x in Wn if C(x)) for C in cuts]
out(all(a <= b or b <= a for a in sets for b in sets), "C2 on these cuts, window 1..9")
out(all((lt(u, v) or eq(u, v)) == all(lt(x, v) for x in FR(26) if lt(x, u)) for u in FR(5) for v in FR(5)), "C4, u and v with members 1..5")
# C5: the cuts below the convergents-from-below of root 2 have the cut of root 2 as union
low = [(isqrt(2 * n * n), n) for n in range(1, 400)]
out(all(any(lt(x, u) for u in low) == (x[0] ** 2 < 2 * x[1] ** 2) for x in FR(15)), "C5: a union of rational cuts is the cut of root 2, window 1..15")
out(clauses(lambda x: False) == (False, True, True, True) and clauses(lambda x: True) == (True, False, True, True)
    and clauses(lambda x: lt((1, 1), x) and lt(x, (2, 1))) == (True, True, False, True)
    and clauses(lambda x: not lt((1, 1), x)) == (True, True, True, False), "C6: each of the four sets fails exactly its own clause")
# abstract test of the repaired C1 and of C2: every chain of classes with up to 5 things, every pair of sets
def abstract():
    good = True; needed = False
    for n in range(1, 6):
        for steps in product((0, 1), repeat=n - 1):
            rk = [0]
            for t in steps: rk.append(rk[-1] + t)
            S_ = [set(M) for k in range(n + 1) for M in combinations(range(n), k)]
            down = [M for M in S_ if all(x in M for y in M for x in range(n) if rk[x] < rk[y])]
            cl = [M for M in down if all(x in M for y in M for x in range(n) if rk[x] == rk[y])]
            good &= all(a <= b or b <= a for a in cl for b in cl)
            needed |= any(not (a <= b or b <= a) for a in down for b in down)
    return good and needed
out(abstract(), "C2 in all ordered chains of classes up to 5 things: holds with C1, fails with (3) alone")
# C3 cites F4, F8, F10 only: a relation '<' true of every pair has these three, and nothing is outside the set below u
T = lambda x, y: True
f4 = all(not (T(x, y) and T(y, z)) or T(x, z) for x, y, z in product(A, repeat=3))
f8 = all(not T(x, y) or T(x, med(x, y)) and T(med(x, y), y) for x in A for y in A)
f10 = all(T((x[0], 2 * x[1]), x) for x in A)
out(f4 and f8 and f10 and all(T(x, (1, 1)) for x in A) and not any(lt(x, x) for x in B),
    "C3, clause (2): F4, F8, F10 hold also of the relation true of every pair, which leaves nothing outside; u not below u (F7) is needed")
print(f"-- {CNT[1]} of {CNT[0]} pass")
