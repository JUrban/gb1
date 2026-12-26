"""Referee's own checks for page 31 r13-r16 (sharp cycle theorem).  Shares no code with proof/checks."""
import itertools as I
import numpy as np

no = bad = 0
def J(ok, text):
    global no, bad
    no += 1; bad += not ok
    print(f"J{no:02d} {'PASS' if ok else 'FAIL'} {text}")

def warshall(X, n):
    "closure under a->b, b->c / a->c; X an array of codes, bit a*n+b is a->b"
    X = X.copy(); row = (1 << n) - 1
    for k in range(n):
        rk = (X >> (k * n)) & row
        for a in range(n):
            X |= (((X >> (a * n + k)) & 1) * rk) << (a * n)
    return X
def has(R, n, a, b): return R >> (a * n + b) & 1
def crit(R, n):
    "word for word: a cycle through k>=3 different elements, or a<->b and a sentence joining a or b to a third element"
    for k in range(3, n + 1):
        for t in I.permutations(range(n), k):
            if all(has(R, n, t[i], t[(i + 1) % k]) for i in range(k)): return True
    return any(has(R, n, a, b) and has(R, n, b, a) and
               (has(R, n, a, c) or has(R, n, c, a) or has(R, n, b, c) or has(R, n, c, b))
               for a, b, c in I.permutations(range(n), 3))
def enc(n, pairs): return sum(1 << (a * n + b) for a, b in set(pairs))
def one(R, n): return int(warshall(np.array([R], dtype=np.int64), n)[0])

# 1. the theorem by complete listing of all sentence sets, a->a counted, 1 to 4 elements
ok = True; tot = 0; gens = {}
for n in range(1, 5):
    S = np.arange(1 << n * n, dtype=np.int64); C = warshall(S, n)
    ind = np.ones(len(S), bool)
    for i in range(n * n): ind &= ((S >> i & 1) == 0) | ((C[S & ~(1 << i)] >> i & 1) == 0)
    cnt = np.bincount(C[ind], minlength=len(S))
    for R in np.nonzero(C == S)[0]:
        tot += 1; ok &= cnt[R] >= 1 and (cnt[R] > 1) == crit(int(R), n)
    if n == 4: S4, C4, ind4, cnt4 = S, C, ind, cnt
J(bool(ok), f"theorem, all sentence sets on 1 to 4 elements listed, a->a counted: {tot} closed systems")

# 2. five elements, a->a counted.  One independent axiom system iff the indispensable sentences generate R
#    (if they do not, thin R minus a dispensable member of an independent system: a second one).
n = 5; diag = [i * 6 for i in range(5)]; off = [i for i in range(25) if i not in diag]
S = np.zeros(1 << 20, dtype=np.int64)
for j, i in enumerate(off): S |= (np.arange(1 << 20, dtype=np.int64) >> j & 1) << i
D = sum(1 << i for i in diag); C = warshall(S, n)
base = S[(C & ~D) == S]; Cb = warshall(base, n)
full = []
for b, c in zip(base.tolist(), Cb.tolist()):
    free = [i for i in diag if not c >> i & 1]
    for m in range(1 << len(free)): full.append(c | sum(1 << i for j, i in enumerate(free) if m >> j & 1))
F = np.array(full, dtype=np.int64)
E = np.zeros_like(F)
for i in range(25):
    h = (F >> i & 1) == 1
    E[h] |= ((warshall(F[h] & ~(1 << i), n) >> i & 1) ^ 1) << i
unique = warshall(E, n) == F
memo = {b: crit(b, n) for b in base.tolist()}
J(len(F) == 154303 and len(set(full)) == len(full) and (warshall(F, n) == F).all()
  and all(bool(u) != memo[f & ~D] for u, f in zip(unique, full)),
  f"theorem, all {len(F)} closed systems on 5 elements, a->a counted (indispensable sentences generate iff condition fails)")

# 3. part 1 case (i): the reason printed there, and the reason that is needed
def two_step(H, p): return any((p[0], z) in H - {p} and (z, p[1]) in H - {p} for z in {x for q in H for x in q})
n = 5; K = {(0, 1), (1, 2), (2, 3), (0, 3)}
J(not two_step(K, (0, 3)) and has(one(enc(n, K - {(0, 3)}), n), n, 0, 3) == 1,
  "0->1->2->3 with 0->3: 0->3 does not come from TWO other sentences and is yet derivable, so the printed reason does not give indispensability")
ok = True
for n in range(3, 8):
    H = {(i, (i + 1) % n) for i in range(n)}
    for G in (H, {(b, a) for a, b in H}):
        for p in G:
            ok &= not has(one(enc(n, G - {p}), n), n, *p) and not any(q[0] == p[0] for q in G - {p})
J(ok, "repair: in a cycle of 3 to 7 elements, without c->c' no sentence starts at c and c->c' is not derivable")

# 4. case (i) claim itself: EVERY independent system inside (R outside C) + H contains all of H
ok = True; k = 0; n = 4
for R in np.nonzero(C4 == S4)[0].tolist():
    cl = {frozenset([a] + [b for b in range(n) if has(R, n, a, b) and has(R, n, b, a)]) for a in range(n)}
    for c in cl:
        if len(c) < 3: continue
        t = sorted(c); inside = enc(n, I.product(t, t))
        for perm in I.permutations(t[1:]):
            q = [t[0], *perm]; H = enc(n, [(q[i], q[(i + 1) % len(q)]) for i in range(len(q))])
            Q = (R & ~inside) | H
            g = S4[ind4 & (C4 == R) & ((S4 & ~Q) == 0)]
            ok &= C4[Q] == R and len(g) > 0 and bool(((g & H) == H).all()); k += 1
J(bool(ok), f"case (i): every thinning of (R outside C)+H keeps all of H, {k} pairs (system, cycle) on 4 elements")

# 5. case (ii): every thinning after dropping b->d keeps some a->d (and the mirror image)
ok = True; k = 0
for R in np.nonzero(C4 == S4)[0].tolist():
    for a, b in I.permutations(range(n), 2):
        c = [z for z in range(n) if has(R, n, a, z) and has(R, n, z, a)]
        if set(c) != {a, b}: continue
        rest = [z for z in range(n) if z not in (a, b)]
        for out in (True, False):
            A = enc(n, [(a, z) if out else (z, a) for z in rest]); B = enc(n, [(b, z) if out else (z, b) for z in rest])
            if not R & (A | B): continue
            Q = R & ~B; g = S4[ind4 & (C4 == R) & ((S4 & ~Q) == 0)]
            ok &= C4[Q] == R and len(g) > 0 and bool(((g & A) != 0).all()); k += 1
J(bool(ok), f"case (ii): dropped sentences are recovered and every thinning keeps a link at a, {k} cases on 4 elements")

# 6. part 2, the induction: strictly fewer elements between x and z, and between z and y
ok = True; k = 0; n = 5
for R in base.tolist():
    if memo[R]: continue
    bt = lambda x, y: {w for w in range(n) if w not in (x, y) and has(R, n, x, w) and has(R, n, w, y)}
    for x, y in I.permutations(range(n), 2):
        if has(R, n, x, y) and not has(R, n, y, x):
            B = bt(x, y)
            for z in B: k += 1; ok &= bt(x, z) < B and bt(z, y) < B
J(ok, f"part 2 (gamma): the induction measure falls, {k} triples in the 5-element systems without the condition")

# 7. the sentence of the page
n = 4
J(cnt4[C4[enc(n, [(0, 1), (1, 0)])]] == 1, "page, sufficient half with n=2: a<->b alone has one independent axiom system")
R = int(C4[enc(n, [(0, 1), (1, 0), (0, 2)])])
J(cnt4[R] == 2, "page, necessary half with n>=3: a<->b, a->c has two independent axiom systems and no cycle of three")
print(f"{no - bad} of {no} pass")
