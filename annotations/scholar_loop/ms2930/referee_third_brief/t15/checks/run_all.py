"""Referee's own checks (no code of the first reader). a->a is a sentence unless said otherwise.
Relations are bit masks: pair (a,b) is bit n*a+b."""
import numpy as np, itertools as I, sys
no = bad = 0
def J(ok, t):
    global no, bad
    no += 1; bad += not ok; print(f"J{no:02d} {'PASS' if ok else 'FAIL'} {t}", flush=True)

def closure_all(n, loops=True):
    "Warshall on every relation at once"
    N = n * n; full = (1 << n) - 1
    X = np.arange(1 << N, dtype=np.int32)
    for k in range(n):
        for a in range(n):
            if a == k: continue
            row = (X >> (n * k)) & full
            row *= (X >> (n * a + k)) & 1
            X |= row << (n * a)
    return X
def table(n):
    X = closure_all(n); S = np.arange(1 << (n * n), dtype=np.int32)
    ind = np.ones(len(S), bool)
    for i in range(n * n):
        ind &= ((S >> i) & 1 == 0) | (X[S ^ (1 << i)] != X)
    return X, ind, np.bincount(X[ind], minlength=len(S)), np.nonzero(X == S)[0]
def pairs(s, n): return {(a, b) for a in range(n) for b in range(n) if s >> (n * a + b) & 1}
def cond(R, n):
    "word for word; a cycle of >=3 in a closed system gives three elements mutually joined in a ring"
    for a, b, c in I.permutations(range(n), 3):
        if (a, b) in R and (b, a) in R and ((a, c) in R or (c, a) in R or (b, c) in R or (c, b) in R): return True
    return False          # (i) for m>=3 implies this too: a ring a1..am in closed R gives a1<->a2 and a2->a3
def ring(R, n):
    return any(all((t[i], t[(i + 1) % k]) in R for i in range(k)) for k in range(3, n + 1) for t in I.permutations(range(n), k))

res = {}
for n, cnt in ((1, 2), (2, 13), (3, 171), (4, 3994)):
    X, ind, num, cl = table(n); res[n] = (X, ind, num, cl)
    ok = len(cl) == cnt and all((num[s] > 1) == cond(pairs(s, n), n) and num[s] >= 1 for s in cl)
    J(ok, f"theorem, all {len(cl)} closed systems on {n} elements, a->a counted, every independent axiom system listed")
X, ind, num, cl = table(5)
c5 = np.array([cond(pairs(int(s), 5), 5) for s in cl])
J(len(cl) == 154303 and ((num[cl] > 1) == c5).all() and (num[cl] >= 1).all(),
  f"theorem, all {len(cl)} closed systems on 5 elements, a->a counted (the first reader has 5 only without a->a)")
del X, ind, num

n = 4; X, ind, num, cl = res[4]
gens = {int(s): [] for s in cl}
for s in np.nonzero(ind)[0]: gens[int(X[s])].append(int(s))
allgen = {int(s): [] for s in cl}
for s in range(1 << 16): allgen[int(X[s])].append(s)
def cls(R, a): return frozenset({a} | {b for b in range(n) if (a, b) in R and (b, a) in R})
okP = okC = ok1 = ok2 = okeq = okM = okgen = okdesc = okalone = True; n1 = n2 = nd = 0
for s in map(int, cl):
    R = pairs(s, n); C = [cls(R, a) for a in range(n)]
    i3 = any(len(c) >= 3 for c in C); okeq &= i3 == ring(R, n) and (not i3 or cond(R, n))
    for x, y, z in I.product(range(n), repeat=3):
        if (x, y) in R and (y, z) in R and C[x] == C[z] and C[y] != C[x]: okP = False
    if i3:                                      # step 1(i), every thinning and every ring through the class
        for c in {c for c in C if len(c) >= 3}:
            inside = sum(1 << (n * a + b) for a in c for b in c)
            f, *r = sorted(c)
            for p in I.permutations(r):
                t = (f,) + p; m = len(t)
                H = sum(1 << (n * t[i] + t[(i + 1) % m]) for i in range(m)); big = s & ~inside | H
                T = [g for g in gens[s] if g & ~big == 0]
                ok1 &= int(X[big]) == s and bool(T) and all(g & inside == H for g in T); n1 += 1
    elif cond(R, n):                            # step 1(ii), every thinning, both directions
        for a in range(n):
            if len(C[a]) != 2: continue
            b, = C[a] - {a}
            for f in (lambda u, v: (u, v), lambda u, v: (v, u)):
                bit = lambda p: 1 << (n * p[0] + p[1])
                out = [d for d in range(n) if d not in C[a] and f(b, d) in R]
                if not out: continue
                big = s & ~sum(bit(f(b, d)) for d in out)
                T = [g for g in gens[s] if g & ~big == 0]
                ok2 &= int(X[big]) == s and bool(T) and all(any(g & bit(f(a, d)) for d in out) for g in T); n2 += 1
    else:                                       # part 2
        bet = lambda x, y: {z for z in range(n) if z not in (x, y) and (x, z) in R and (z, y) in R}
        M = 0
        for a, b in R:
            if len(C[a]) == 2: okalone &= b in C[a]; keep = a != b
            else: okalone &= len(C[b]) == 1; keep = a == b or not bet(a, b)
            if keep: M |= 1 << (n * a + b)
            if a != b and len(C[a]) == 1:
                for z in bet(a, b):
                    nd += 1; okdesc &= bet(a, z) < bet(a, b) and bet(z, b) < bet(a, b) and len(C[z]) == 1
        okM &= all(g & M == M for g in allgen[s]); okgen &= int(X[M]) == s and gens[s] == [M]
J(okP, "(P) a path in a closed system that leaves a class does not return (4 elements)")
J(okeq, "(i) = some class has at least 3 elements; (i) or (ii) word for word = my test (4 elements)")
J(ok1 and n1 > 0, f"1(i): for all {n1} rings, every thinning T has exactly the ring inside the class")
J(ok2 and n2 > 0, f"1(ii): for all {n2} cases, every thinning has a link at the kept element and none at the other")
J(okalone, "2: every sentence of R falls under a two-element class or joins elements alone in their classes")
J(okM, "2: M lies in every axiom system, independent or not (4 elements)")
J(okdesc and nd > 0, f"2, induction: z is alone and strictly fewer elements lie between x,z and z,y ({nd} cases)")
J(okgen, "2: M generates R and is the only independent axiom system (4 elements)")
enc = lambda P: sum(1 << (4 * a + b) for a, b in P)
g = lambda P: len(gens[int(X[enc(P)])])
J(g([(0, 1), (1, 0)]) == 1 and g([(0, 1), (1, 0), (0, 2)]) == 2, "page's own sentence: a<->b alone has one, a<->b with a->c has two")
print(f"{no - bad} of {no} pass")
