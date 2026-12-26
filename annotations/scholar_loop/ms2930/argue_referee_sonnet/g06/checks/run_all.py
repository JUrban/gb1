"""Referee's own checks for g06 (pages 38-40). Written without the reader's code.
A sentence is (frozenset K, b). All finite truncations; none proves a statement about infinite systems."""
import itertools, random
from fractions import Fraction as F

def S(K, b): return (frozenset(K), b)
def closure(K, A):
    M = set(K)
    while True:
        new = {c for p, c in A if p <= M} - M
        if not new: return M
        M |= new
def derives(A, s): return s[1] in closure(s[0], A)
def subsets(E):
    E = list(E)
    return [frozenset(c) for r in range(1, len(E)+1) for c in itertools.combinations(E, r)]
def closed_system(A, E): return {S(K, b) for K in subsets(E) for b in E if derives(A, S(K, b))}
def independent(A): return all(not derives([t for t in A if t != s], s) for s in A)
def out(n, ok, text): print(n, 'PASS' if ok else 'FAIL', text)
rnd = random.Random(7)

# J01: closure semantics against the page's own rules (trivial sentences, adding a premise, syllogism)
def rule_closure(A, E):
    D = set(A) | {S(K, b) for K in subsets(E) for b in K}
    while True:
        new = {S(K | {e}, b) for K, b in D for e in E} - D
        for K in subsets(E):
            have = {b for L, b in D if L == K}
            new |= {S(K, c) for p, c in D if p <= have} - D
        if not new: return D
        D |= new
E = list(range(4)); ok = True
for _ in range(300):
    A = [S(rnd.sample(E, rnd.randint(1, 3)), rnd.choice(E)) for _ in range(rnd.randint(1, 5))]
    ok &= rule_closure(A, E) == closed_system(A, E)
out('J01', ok, 'least-set derivability = trivial sentences + adding premises + Hertz syllogism (300 random systems, 4 elements)')

# page 38 truncated at N
def gen38(N): return [S([0], k) for k in range(1, N+1)] + [S([k+1], k) for k in range(1, N)]
N = 4; E = range(N+1); C = closed_system(gen38(N), E)
described = {S([0], k) for k in range(1, N+1)} | {S([j], k) for j in E for k in E if j > k >= 1}
described |= {S(K, b) for K in subsets(E) for b in K}
described |= {S(K, b) for K in subsets(E) for p, b in list(described) if p <= K}
out('J02', C == described, 'p38 r06-r10: closed system = a0->ak, a_{k+n}->ak, trivial, and these with premises added (indices <= 4)')
inab = [(K, b) for K, b in C if b not in K and not any((K - {x}, b) in C for x in K)]
out('J03', all(len(K) == 1 for K, b in inab), 'S5: every non-trivial sentence without a one-premise-smaller parent has one premise')

# J04: S8 with random generating inabundant systems
ok = True; tried = 0
for _ in range(3000):
    A = [s for s in inab if rnd.random() < .7]
    if closed_system(A, E) != C: continue
    tried += 1
    ok &= all(S([k+1], k) in A for k in range(1, N))
    for s in A:
        if s[0] == {0} and any(t[0] == {0} and t[1] > s[1] for t in A):
            ok &= derives([t for t in A if t != s], s)
out('J04', ok and tried > 50, f'S6,S8: {tried} random inabundant generating sets contain every a_(k+1)->a_k; a0->am superfluous beside a later a0->aM')

# J05: S9 and S10, larger indices, independence by the separating sets
M = 40
sysB = [S(range(k), k) for k in range(1, M+1)] + [S([k+1], k) for k in range(1, M)]
ok = all(derives(sysB, s) for s in gen38(M)) and all(derives(gen38(M), s) for s in sysB)
for s in sysB:
    V = set(range(max(s[0])+1)) if s[1] == max(s[0])+1 else set(s[0])
    false = [t for t in sysB if t[0] <= V and t[1] not in V]
    ok &= false == [s]
out('J05', ok, 'S9,S10: abundant system equivalent to the p38 one; each axiom violated alone by one set (indices <= 40)')

# J06: S13, the dyadic system of p40, which the reader did not check
def dyadic(n):
    A = [S([F(0)], F(1))]
    for lev in range(1, n+1):
        for i in range(2**(lev-1)):
            l, r = F(i, 2**(lev-1)), F(i+1, 2**(lev-1)); m = (l+r)/2
            A += [S([l, r], m), S([m], r)]
    return A
n = 6; A = dyadic(n); pts = sorted({F(i, 2**n) for i in range(2**n+1)})
up = all(all(b > max(p) or len(p) == 2 and min(p) < b < max(p) for p, b in A) for _ in [0])
complete = all(closure({x}, A) == {y for y in pts if y >= x} for x in pts)
out('J06', complete and up and independent(A), f'S13: the p40 system of depth 6 gives x->y exactly for x<y and is independent ({len(A)} axioms)')

# J07: S12, one-premise dyadic systems: derivation stays on the side of the intermediate point
P = range(6); full = [S([x], y) for x in P for y in P if x < y]; CP = closed_system(full, P)
ok = True; cnt = 0
for r in range(len(full)+1):
    for A in itertools.combinations(full, r):
        if not all(S([x], x+1) in A for x in range(5)): continue
        cnt += 1
        ok &= all(derives([t for t in A if t != s], s) for s in A if max(s[0]) + 1 < s[1])
out('J07', ok, f'S12: in {cnt} generating sets of a 6-chain, x->y with a point between is superfluous')

# counterexample T on x0..x(N-1), z, y
def Tax(N): return [S([n], n+1) for n in range(N-1)] + [S([n, 'z'], 'y') for n in range(N)]
N = 5; E = list(range(N)) + ['z', 'y']; CT = closed_system(Tax(N), E)
nontriv = [s for s in CT if s[1] not in s[0]]
cross = [s for s in nontriv if s[1] == 'y']
def low(s): return min(e for e in s[0] if isinstance(e, int))
ok = all('z' in s[0] and any(isinstance(e, int) for e in s[0]) and 'y' not in s[0] for s in cross)
ok &= all(s[1] != 'z' for s in nontriv)
out('J08', ok, f'S17: every non-trivial sentence of T with conclusion y has z and some x in front ({len(cross)} of {len(nontriv)})')

# J09: S18 and S20 for random generating systems A inside T, not only the x-sentences of T
ok = True; tried = 0; pairs = 0
while tried < 200:
    A = list(nontriv); rnd.shuffle(A)
    A = A[:rnd.randint(20, len(A))]
    if not set(Tax(N)) <= {S(K, b) for K, b in Tax(N) if derives(A, S(K, b))}: continue
    tried += 1
    nc = [t for t in A if t[1] != 'y']
    ok &= all(derives(nc, S([i], j)) for i in range(N) for j in range(i+1, N))
    cr = [t for t in A if t[1] == 'y']
    for s in cr:
        if any(low(q) > low(s) for q in cr):
            pairs += 1; ok &= derives([t for t in A if t != s], s)
out('J09', ok and pairs > 100, f'S18,S20: {tried} random generating sets; {pairs} crossing axioms with a later one in A were all superfluous')

# J10: S19 as a set argument on every N0: the set {z, x_N0, ...} violates of T only crossing sentences above N0
ok = True
for N0 in range(N):
    V = set(range(N0, N)) | {'z'}
    bad = [s for s in nontriv if s[0] <= V and s[1] not in V]
    ok &= bool(bad) and all(s[1] == 'y' and low(s) >= N0 for s in bad)
out('J10', ok, 'S19: {z, x_N0, x_N0+1, ...} violates only crossing sentences with all indices >= N0')

# J11: S15's reason "striking out ends": striking from the whole closed system need not give an inabundant system
found = False
C3 = [s for s in closed_system(gen38(3), range(4)) if s[1] not in s[0]]
for _ in range(400):
    A = C3[:]; rnd.shuffle(A)
    for s in A[:]:
        B = [t for t in A if t != s]
        if derives(B, s): A = B
    if any(len(K) > 1 for K, b in A): found = True; break
out('J11', found, 'S15: in a finite system striking out from the whole closed system can end with abundant sentences; one must start from the inabundant ones')
