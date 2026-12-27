from itertools import product, combinations

def report(k, ok, text):
    print(k, 'PASS' if ok else 'FAIL', text)

def subsets(xs):
    xs = list(xs)
    for r in range(len(xs) + 1):
        for c in combinations(xs, r):
            yield frozenset(c)

# ---- R233: the two axioms have a model (finite number domain 0,1,2 ; functions into 0,1)
F = list(product(range(2), repeat=3))          # 8 functions
def choose(ext):                               # ext: bit mask of a predicate on F
    return F[(ext & -ext).bit_length() - 1] if ext else F[0]
ok = True
for A in range(256):
    e = choose(A)
    for g in range(8):
        ok &= (not (A >> g) & 1) or bool((A >> F.index(e)) & 1)
    for B in range(256):
        if all(((A >> g) & 1) == ((B >> g) & 1) for g in range(8)):
            ok &= all(choose(A)[a] == choose(B)[a] for a in range(3))
report('K01', ok, 'R233: both axioms hold with a choice function on extensions, all 256 predicates')

# ---- R234
def code(n, M, R):
    f = {}
    for a in range(n):
        for b in range(n):
            if a not in M or b not in M: f[a, b] = 0
            elif a == b: f[a, b] = 1
            elif (a, b) in R: f[a, b] = 2
            else: f[a, b] = 3
    return f

def tournaments(n):
    """every subset M of 0..n-1 with every total asymmetric relation on it"""
    for M in subsets(range(n)):
        pairs = list(combinations(sorted(M), 2))
        for bits in product((0, 1), repeat=len(pairs)):
            yield M, {(a, b) if t else (b, a) for (a, b), t in zip(pairs, bits)}

def A_hf(n, h, f):                             # rows r15, r16, r17 as read
    U = range(n)
    return (all(h[a] != 1 or f[a, a] == 1 for a in U)
            and all(not (h[a] == 1 and f[a, b] == 3) or h[b] == 1 for a in U for b in U)
            and all(h[a] == 0 or h[a] == 1 for a in U))

def matrix(n, a, h, f):                        # rows r23, r24
    return all((h[b] == 0 and f[b, b] == 1) == (f[a, b] == 1 or f[a, b] == 2) for b in range(n))

def proper(n, h, f):                           # row r20
    return any(h[a] == 0 and f[a, a] == 1 for a in range(n))

def formula(n, f, with_proper=True):           # rows r19-r24
    for h in product((0, 1), repeat=n):
        if A_hf(n, h, f) and (proper(n, h, f) or not with_proper):
            if not any(matrix(n, a, h, f) for a in range(n)):
                return False
    return True

def transitive(S, R):
    return all((a, c) in R for a in S for b in S for c in S if (a, b) in R and (b, c) in R)

def down(S, M, R):
    return all(b in S for a in S for b in M if (b, a) in R)

def least(S, R):
    return [a for a in S if all(a == b or (a, b) in R for b in S)]

N = 5
k2 = k3 = k4 = k5 = k6 = True
count = 0
for n in range(N + 1):
    for M, R in tournaments(n):
        f = code(n, M, R); count += 1
        for a in range(n):
            for b in range(n):
                k2 &= (f[a, b] == 1) == (a == b and a in M)
                k2 &= (f[a, b] == 2) == (f[b, a] == 3)
        for h in product((0, 1, 2), repeat=n):
            S = frozenset(i for i in range(n) if h[i] == 1)
            k3 &= A_hf(n, h, f) == (all(x in (0, 1) for x in h) and S <= M and down(S, M, R))
        for S in subsets(M):
            if not down(S, M, R) or S == M: continue
            h = tuple(int(i in S) for i in range(n))
            for a in range(n):
                k4 &= matrix(n, a, h, f) == (a in least(M - S, R))
        wo = transitive(M, R) and all(least(T, R) for T in subsets(M) if T)
        k5 &= formula(n, f) == wo
        good = [S for S in subsets(M) if down(S, M, R) and transitive(S, R)
                and all(least(T, R) for T in subsets(S) if T)]
        k6 &= all(S <= T or T <= S for S in good for T in good)
        W = frozenset().union(*good)
        k6 &= W in good
        if W != M:
            for a in least(M - W, R):
                k6 &= (W | {a}) in good
report('K02', k2, 'R234: the code gives 1 exactly on the diagonal of M and 2/3 are converse (%d codes)' % count)
report('K03', k3, 'R234: A(h,f) iff h is the 0-1 function of a set of members closed downwards (h into 0,1,2)')
report('K04', k4, 'R234: for a proper segment the matrix holds for a iff a is first outside h (no transitivity assumed)')
report('K05', k5, 'R234: formula iff transitive with every non-empty subset having a first element, all total asymmetric relations on subsets of 0..4')
report('K06', k6, 'R234: steps of the proof: well-ordered segments form a chain, their union is one, it extends by the first element outside')

# transitivity is really tested: a cycle of three is rejected
M = frozenset({0, 1, 2}); R = {(0, 1), (1, 2), (2, 0)}
report('K07', not transitive(M, R) and not formula(3, code(3, M, R)), 'R234: a cycle of three elements is rejected by the formula')

# clause of r20: h = whole set, with every number a member
ok = True
for n in range(1, 6):
    f = code(n, frozenset(range(n)), {(a, b) for a in range(n) for b in range(n) if a < b})
    ok &= formula(n, f) and not formula(n, f, with_proper=False)
    g = code(n + 1, frozenset(range(n)), {(a, b) for a in range(n) for b in range(n) if a < b})
    ok &= formula(n + 1, g, with_proper=False)
report('K08', ok, 'R234: without r20 the formula fails when M is all numbers, not when a non-member exists')
