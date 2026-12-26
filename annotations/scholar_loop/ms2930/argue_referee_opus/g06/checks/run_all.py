"""Referee's own checks for g06. Sets are bit masks; a sentence is (mask, bit number). No code of the first reader."""
import random
from fractions import Fraction as F
def lfp(m, A):
    while True:
        n = m
        for p, c in A:
            if p & ~n == 0: n |= 1 << c
        if n == m: return m
        m = n
def d(s, A): return lfp(s[0], A) >> s[1] & 1 == 1
def holds(s, M): return s[0] & ~M != 0 or M >> s[1] & 1 == 1
def rest(A, s): return [t for t in A if t != s]
def system(n, G): return [(m, b) for m in range(1, 1 << n) for b in range(n) if not m >> b & 1 and d((m, b), G)]
def inab(C):
    S = set(C)
    return [s for s in C if not any(s[0] >> i & 1 and (s[0] ^ 1 << i, s[1]) in S for i in range(20))]
k = 0
def J(ok, t):
    global k; k += 1; print(f"J{k:02d} {'PASS' if ok else 'FAIL'} {t}")
def base38(N): return [(1, j) for j in range(1, N+1)] + [(1 << j+1, j) for j in range(1, N)]
one = lambda s: bin(s[0]).count('1') == 1

C = system(7, base38(6)); I = inab(C)
J(all(map(one, I)) and set(I) == {(1, j) for j in range(1, 7)} | {(1 << j, i) for j in range(2, 7) for i in range(1, j)},
  f"S1,S5: closed system of p38 on 7 elements ({len(C)} sentences): the inabundant ones are exactly a_0->a_k, a_{{k+n}}->a_k")
J(all([s for s in I if not holds(s, sum(1 << i for i in [*range(1, q), q+1]))] == [(1 << q+1, q)] for q in range(1, 6)),
  "S6: {1..k-1,k+1} violates a_{k+1}->a_k alone among the inabundant sentences")
q = 3; M = sum(1 << i for i in [1, 2, 4]); J(sum(not holds(s, M) for s in C) > 1,
  "S6 control: among ALL sentences the same set violates several, so S5 is needed for S6")
m = 3; M = 0b1111; bad = [s for s in C if not holds(s, M)]
J(any(not one(s) for s in bad) and all(s[0] == 1 and s[1] > m for s in bad if one(s)),
  "S7 control: {0..3} is violated by abundant sentences too, so S5 is needed for S7 as well")
# simulated infinity: A may use a_0->a_m for m in a window; whatever the choice, two of them make the lower one superfluous
suc = [(1 << j+1, j) for j in range(1, 12)]
J(all(d((1, a), suc + [(1, b)]) for a in range(1, 13) for b in range(a+1, 13)) and not any(d((1, b), suc + [(1, a)]) for a in range(1, 13) for b in range(a+1, 13)),
  "S8: with the a_{k+1}->a_k a later a_0->a_M gives every earlier one, never the reverse (indices <= 12)")
A = [((1 << j) - 1, j) for j in range(1, 13)] + suc
J(all(d(s, A) for s in base38(12)) and all(d(s, base38(12)) for s in A) and
  all(not holds(A[j-1], (1 << j) - 1) and all(holds(s, (1 << j) - 1) for s in rest(A, A[j-1])) for j in range(1, 13)) and
  all(not holds(s, s[0]) and all(holds(t, s[0]) for t in rest(A, s)) for s in suc),
  "S9,S10: p38 system equivalent; {0..k-1} refutes a_0..a_{k-1}->a_k only, {k+1} refutes a_{k+1}->a_k only (indices <= 12)")
# dyadic example, level 5
L = 5; n = 2**L; ax = [(1, n)]; mod = {(1, n): 1}
up = lambda r: sum(1 << i for i in range(r, n+1))
for lev in range(1, L+1):
    w = n >> lev
    for mm in range(w, n, 2*w):
        s = (1 << mm-w | 1 << mm+w, mm); t = (1 << mm, mm+w); ax += [s, t]
        mod[s] = 1 << mm-w | up(mm+w); mod[t] = 1 << mm
order = [(1 << i, j) for i in range(n+1) for j in range(i+1, n+1)]
J(all(d(s, ax) for s in order) and all(d(s, order) for s in ax), f"S13 completeness: p40 system down to 32nds ({len(ax)} axioms) gives all a_x->a_y, x<y, and nothing more")
J(all(not holds(s, mod[s]) and all(holds(t, mod[s]) for t in ax if t != s) for s in ax),
  "S13 independence: {l} with all points >= r refutes a_l a_r->a_m only; {m} refutes a_m->a_r only")
o9 = [(1 << i, j) for i in range(9) for j in range(i+1, 9)]
J(all(d(s, rest(o9, s)) == (s[1] - s[0].bit_length() + 1 > 1) for s in o9) and set(inab(system(7, [(1 << i, i+1) for i in range(6)]))) == {(1 << i, j) for i in range(7) for j in range(i+1, 7)},
  "S11,S12: in a chain x->y is superfluous exactly when a point lies between; inabundant = one premise there too")
# T: x_0..x_{N-1}, z=N, y=N+1
def T(N): return [(1 << i, i+1) for i in range(N-1)] + [(1 << i | 1 << N, N+1) for i in range(N)]
N = 4; C = system(N+2, T(N)); cr = [s for s in C if s[1] == N+1]; xs = [s for s in C if s[1] < N]
low = lambda s: (s[0] & -s[0]).bit_length() - 1
J(len(cr) + len(xs) == len(C) and all(s[0] >> N & 1 and s[0] & ((1 << N)-1) for s in cr) and all(low(s) < s[1] for s in xs),
  f"S17: non-trivial sentences of T cut at 4 x: {len(xs)} with an x behind (smaller x in front), {len(cr)} with y behind (z and an x in front)")
r = random.Random(7); ok18 = ok19 = ok20 = True; cnt = 0; prem = 0
while cnt < 300:
    A = r.sample(C, r.randint(5, 40))
    if not all(d(s, A) for s in T(N)): continue
    cnt += 1; X = [s for s in A if s[1] < N and s[0] < 1 << N]
    prem += any(not one(s) for s in X)
    ok18 &= all(d((1 << i, j), X) for i in range(N) for j in range(i+1, N))
    c = [s for s in A if s[1] == N+1]
    ok19 &= all(any(low(s) >= i for s in c) for i in range(N))
    ok20 &= all(d(p, X + [q]) for p in c for q in c if low(q) > low(p))
J(ok18, f"S18: in {cnt} random generating sets of T (abundant sentences included, {prem} with several x in front) the axioms with only x's give all x_n->x_m")
J(ok19, "S19: each of them has, for every N, a sentence with y behind and all indices >= N")
J(ok20, "S20: in each, P->y follows from the x-only axioms and any Q->y with larger least index")
lack = [s for s in C if not (s[1] == N+1 and low(s) == N-1)]
J(not d((1 << N-1 | 1 << N, N+1), lack), "S20 control: the last crossing sentence is never superfluous in the cut system, so the infinite tail is essential")
