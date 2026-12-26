"""Checks for item g06 (pages 38, 40). Sentences K->b; derivable = b in the least set containing K and respecting the axioms."""
import itertools, random
def close(K, A):
    M = set(K); ch = True
    while ch:
        ch = False
        for p, c in A:
            if c not in M and p <= M: M.add(c); ch = True
    return M
def der(s, A): return s[1] in close(s[0], A)
def gen(A, B): return all(der(s, A) for s in B)
def true(s, M): return not s[0] <= M or s[1] in M
def S(K, b): return (frozenset(K), b)
def subs(E):
    E = list(E); return [frozenset(c) for r in range(len(E)+1) for c in itertools.combinations(E, r)]
def indep(A): return all(not der(s, [t for t in A if t != s]) for s in A)
def out(n, ok, t): print(n, 'PASS' if ok else 'FAIL', t)

# --- page 38, closed system on a_0..a_N, sentences with one premise
def lin1(N): return [S([0], k) for k in range(1, N+1)] + [S([j], k) for j in range(2, N+1) for k in range(1, j)]
N = 4; L = lin1(N); full = subs(range(N+1))
two = [S(K, b) for K in full if len(K) > 1 for b in range(N+1) if b not in K and der(S(K, b), L)]
out('K01', all(any(der(S([a], b), L) for a in K) for K, b in two),
    f'p38: every non-trivial derivable sentence with several premises is abundant in the closed system ({len(two)} sentences, indices <= {N})')
gens = [A for r in range(len(L)+1) for A in itertools.combinations(L, r) if gen(A, L)]
ind = [A for A in gens if indep(A)]
ok = all(der(s, [t for t in A if t != s]) for A in gens for s in A if s[0] == {0} and any(t[0] == {0} and t[1] > s[1] for t in A))
ok &= all([s for s in A if s[0] == {0}] == [S([0], N)] for A in ind) and all(S([k+1], k) in A for A in gens for k in range(1, N))
out('K02', ok, f'p38: in all {len(gens)} generating sets of one-premise sentences up to index {N}: a_{{k+1}}->a_k all present, a_0->a_m superfluous beside a later a_0->a_M; independent only with the last one a_0->a_{N}')
big = lin1(30)
out('K03', all(all(true(s, set(range(m+1))) for s in big if not (s[0] == {0} and s[1] > m)) and not true(S([0], m+1), set(range(m+1))) for m in range(1, 29)),
    'p38: {0..m} violates only the a_0->a_k with k > m, so infinitely many a_0->a_k are needed (indices <= 30)')
ok = all([s for s in big if not true(s, set(range(1, k)) | {k+1})] == [S([k+1], k)] for k in range(1, 29))
out('K04', ok, 'p38 r14: {1..k-1,k+1} violates a_{k+1}->a_k alone among the one-premise sentences (indices <= 30)')
# --- page 39, dense example
P = range(5); O = [S([x], y) for x in P for y in P if x < y]
g = [A for r in range(len(O)+1) for A in itertools.combinations(O, r) if gen(A, O)]
out('K05', all(der(s, [t for t in A if t != s]) for A in g for s in A if s[1] - min(s[0]) > 1),
    f'p39: in every one of {len(g)} generating sets of one-premise sentences of a 5-chain, x->y is superfluous as soon as a point lies between')
# --- the lecture's independent systems
A1 = [S(range(k), k) for k in range(1, 13)] + [S([k+1], k) for k in range(1, 12)]
B1 = [S([0], k) for k in range(1, 13)] + [S([k+1], k) for k in range(1, 12)]
out('K06', gen(A1, B1) and gen(B1, A1) and indep(A1), 'p38 r19-r22: the system with abundant sentences is equivalent and independent (indices <= 12)')
# --- counterexample T: x_n->x_{n+1}, x_n z->y ;  elements 0..N-1, 'z','y'
def T(N): return [S([n], n+1) for n in range(N-1)] + [S([n, 'z'], 'y') for n in range(N)]
def closed(N):
    t = T(N); E = list(range(N)) + ['z', 'y']
    return [S(K, b) for K in subs(E) for b in E if b not in K and der(S(K, b), t)]
def cross(s): return s[1] == 'y'
def mn(s): return min(e for e in s[0] if isinstance(e, int))
N = 5; C = closed(N)
desc = all((b == 'y' and 'z' in K and any(isinstance(e, int) for e in K)) or (isinstance(b, int) and any(isinstance(e, int) and e < b for e in K)) for K, b in C)
out('K07', desc, f'T: its non-trivial sentences are K->x_m with an earlier x in K, and K->y with z and some x in K ({len(C)} sentences, {N} x-elements)')
X = [s for s in C if not cross(s) and all(isinstance(e, int) for e in s[0])]
ok = True
for n in range(N):
    M = set(range(n, N)) | {'z'}
    ok &= all(cross(s) and mn(s) >= n for s in C if not true(s, M))
    U = set(range(n, N)); ok &= all(true(s, U) for s in C)
out('K08', ok, 'T: {x_n,x_{n+1},..} respects T; the same set with z is violated only by crossing sentences whose x-indices are all >= n')
cr = [s for s in C if cross(s)]
out('K09', all(der(i, X + [j]) for i in cr for j in cr if mn(j) >= mn(i)), f'T: a crossing sentence follows from any crossing sentence with least index not smaller and the x-sentences ({len(cr)}^2 pairs)')
ok = True
for n in range(N-1):
    M = set(range(n+1, N)) | {'z'}
    U = [s for s in C if true(s, M)]
    ok &= S([n, 'z'], 'y') in U and not der(S([n+1, 'z'], 'y'), U)
out('K10', ok, 'T: all sentences true in {x_{n+1},..,z}, x_n z->y included, do not give x_{n+1} z->y; so what completes x_n z->y to x_{n+1} z->y must contain a crossing sentence with indices > n')
rnd = random.Random(1); N = 4; C = closed(N); seen = set()
for _ in range(400):
    A = C[:]; rnd.shuffle(A)
    for s in A[:]:
        B = [t for t in A if t != s]
        if der(s, B): A = B
    assert gen(A, C) and indep(A); seen.add(frozenset(A))
ok = all([s for s in A if cross(s)] == [S([N-1, 'z'], 'y')] for A in seen)
out('K11', ok, f'T cut at {N} x-elements: {len(seen)} different independent systems found by 400 random strikings, each with the LAST crossing sentence only; without a last one none can stay')
