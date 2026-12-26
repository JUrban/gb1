"""Referee's own checks (independent of proof/checks)."""
import itertools as it, random
random.seed(5)
def rep(k, ok, t): print(k, "PASS" if ok else "FAIL", t)

# J01 S11 exhaustively: matrix  R(x,u) & (u != x or R(v,y)) | R(v,v)&~R(z,u)  (with identity), all R on 3 things
def A(R, x, y, z, u, v): return (R[x, u] and (u != x or R[v, y])) or (R[v, v] and not R[z, u])
D = range(3); P = list(it.product(D, D)); ok = True; n = 0
for b in it.product((0, 1), repeat=9):
    R = dict(zip(P, b))
    W = {t: [p for p in P if A(R, *t, *p)] for t in it.product(D, repeat=3)}
    for r in (1, 2):
        for C in it.combinations(D, r):
            # closed for SOME correlation = every triple of C has a witness inside C
            if all(any(set(p) <= set(C) for p in W[t]) for t in it.product(C, repeat=3)):
                n += 1
                ok &= all(any(A(R, *t, *p) for p in it.product(C, C)) for t in it.product(C, repeat=3))
rep("J01", ok and n > 0, f"closed parts satisfy the matrix, identity included: {n} closed parts over all 512 R")

# J02 S6/S19: max-then-first-difference order for m-tuples: the tuples up to k come first, first with max k is 1..1k
ok = True
for m in (1, 2, 3, 4):
    L = sorted(it.product(range(1, 7), repeat=m), key=lambda t: (max(t),) + t)
    for k in range(1, 7):
        ok &= set(L[:k ** m]) == set(it.product(range(1, k + 1), repeat=m))
        if k > 1: ok &= L[(k - 1) ** m] == (1,) * (m - 1) + (k,)
rep("J02", ok, "order of m-tuples, m<=4, k<=6: initial segments are finite cubes (order type omega)")

# J03 S15 on an infinite model where the first pair brings ONE new thing only (page assumes two):
# domain naturals, A: u > max(x,y,z) and v = u
thing = [0]; sizes = [1]
for stage in range(3):
    k = len(thing)
    for t in sorted(it.product(range(k), repeat=3), key=lambda t: (max(t),) + t):
        u = max(thing[i] for i in t) + 1
        if u not in thing: thing.append(u)
    sizes.append(len(thing))
rep("J03", sizes[1] == 2 and all(a < b for a, b in zip(sizes, sizes[1:])), f"numbers used per stage {sizes}: 1..3 is not reached at stage 1, the general induction still grows")

# J04 S2 with a two-letter being-tuple u=(u1,u2), domain 2, random B(x,u1,u2,v)
D = range(2); ok = True; pos = 0
keys = list(it.product(D, repeat=3))
As = [dict(zip(keys, b)) for b in it.product((0, 1), repeat=8)]
for _ in range(300):
    B = {t: random.random() < .7 for t in it.product(D, repeat=4)}
    l = all(any(all(B[x, a, b, v] for v in D) for a in D for b in D) for x in D)
    r = any(all(any(S[x, w1, w2] and (not S[x, a, b] or B[x, a, b, v]) for w1 in D for w2 in D)
                for x in D for a in D for b in D for v in D) for S in As)
    ok &= l == r; pos += l
rep("J04", ok and 0 < pos < 300, f"Skolem step for tuples keeps the domain ({pos} of 300 true)")

# J05 S2 with no leading all-sign: (Eu)(v)B <-> some A: (u)(v)(Ew)[A(w) & (A(u)->B(u,v))], domains 1..3 exhaustive
ok = True; c = 0
for n in (1, 2, 3):
    D = range(n); K = list(it.product(D, D))
    for b in it.product((0, 1), repeat=n * n):
        B = dict(zip(K, b)); c += 1
        l = any(all(B[u, v] for v in D) for u in D)
        r = any(all(any(a[w] and (not a[u] or B[u, v]) for w in D) for u in D for v in D) for a in it.product((0, 1), repeat=n))
        ok &= l == r
rep("J05", ok, f"Skolem step with empty all-block: {c} B")

# J06 S20's restriction is needed: (x)(y) x=y holds for 1 thing, not 2
f = lambda n: all(x == y for x in range(n) for y in range(n))
rep("J06", f(1) and not f(2), "with identity a finite model does not pass to larger domains")

# J07 S12/S13: a closed set gives satisfiability on k things, not identity: (x)(Eu) R(x,u), k=1..3
ok = True
for k in (1, 2, 3):
    K = list(it.product(range(k), repeat=2))
    vals = [all(any(b[x * k + u] for u in range(k)) for x in range(k)) for b in it.product((0, 1), repeat=k * k)]
    ok &= any(vals) and not all(vals)
rep("J07", ok, "satisfiable but not identical for k=1..3: 99 r21 'identisch' does not give the step")

