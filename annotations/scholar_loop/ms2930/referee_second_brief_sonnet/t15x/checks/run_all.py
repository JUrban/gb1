"""Referee's own checks. No code of the first reader. Relations on n points as rows of bit masks."""
import itertools as I, random

num = 0
def J(ok, text):
    global num
    num += 1
    print(f"J{num:02d} {'PASS' if ok else 'FAIL'} {text}")

def close(E, loops):
    "all pairs joined by a path of length >= 1 (Warshall); loops dropped if a->a is not a sentence"
    n = len(E); R = list(E)
    for k in range(n):
        for i in range(n):
            if R[i] >> k & 1: R[i] |= R[k]
    if not loops: R = [R[i] & ~(1 << i) for i in range(n)]
    return R
def pairs(R): return [(i, j) for i in range(len(R)) for j in range(len(R)) if R[i] >> j & 1]
def drop(R, p):
    S = list(R); S[p[0]] &= ~(1 << p[1]); return S
def essential(R, loops):
    E = [0] * len(R)
    for p in pairs(R):
        if close(drop(R, p), loops) != R: E[p[0]] |= 1 << p[1]
    return E
def several(R, loops):
    "more than one independent axiom system iff the sentences that every generating set needs do not generate R"
    return close(essential(R, loops), loops) != R
def cond(R):
    n = len(R); has = lambda a, b: R[a] >> b & 1
    for a, b in I.combinations(range(n), 2):
        if has(a, b) and has(b, a):
            for c in range(n):
                if c in (a, b): continue
                if (has(a, c) or has(c, a) or has(b, c) or has(c, b)): return True   # (i) or (ii)
    return False

def partitions(xs):
    if not xs: yield []; return
    for P in partitions(xs[1:]):
        yield [[xs[0]]] + P
        for k in range(len(P)): yield P[:k] + [[xs[0]] + P[k]] + P[k + 1:]
def posets(k):
    "strict partial orders on 0..k-1 as sets of pairs, built one element at a time"
    if k == 0: yield []; return
    for Q in posets(k - 1):
        new = k - 1; old = range(new)
        for D in range(1 << new):
            if any(D >> b & 1 and not D >> a & 1 for a, b in Q): continue
            for U in range(1 << new):
                if U & D or any(U >> a & 1 and not U >> b & 1 for a, b in Q): continue
                if any(D >> a & 1 and U >> b & 1 and (a, b) not in Q for a in old for b in old): continue
                yield Q + [(a, new) for a in old if D >> a & 1] + [(new, b) for b in old if U >> b & 1]
def closed(n):
    "every closed system on n points without a->a, plus the classes"
    POS = [list(posets(k)) for k in range(n + 1)]
    for P in partitions(list(range(n))):
        mask = [sum(1 << x for x in B) for B in P]
        for Q in POS[len(P)]:
            up = list(mask)
            for a, b in Q: up[a] |= mask[b]
            R = [0] * n
            for k, B in enumerate(P):
                for x in B: R[x] = up[k] & ~(1 << x)
            yield R, P

# 1: brute-force counting of minimal generating sets agrees with the essential-sentence test (n = 3, a->a counted)
ok = True; cnt = 0
cells = [(i, j) for i in range(3) for j in range(3)]
allS = []
for s in range(512):
    S = [0] * 3
    for t, (i, j) in enumerate(cells):
        if s >> t & 1: S[i] |= 1 << j
    allS.append((S, close(S, True)))
for S, R in allS:
    if S == R:
        cnt += 1
        m = sum(1 for T, C in allS if C == R and all(close(drop(T, p), True) != R for p in pairs(T)))
        ok &= (m > 1) == several(R, True) == cond(R)
J(ok, f"brute-force count of independent axiom systems, essential-sentence test and condition agree on {cnt} closed systems, 3 points")

# 2: theorem, all closed systems, both conventions on 5 points
ok = True; a = b = 0
for R, P in closed(5):
    v = several(R, False); ok &= v == cond(R); a += 1
    single = [B[0] for B in P if len(B) == 1]
    base = list(R)
    for B in P:
        if len(B) > 1:
            for x in B: base[x] |= 1 << x
    for r in range(len(single) + 1):
        for L in I.combinations(single, r):
            Rl = list(base)
            for x in L: Rl[x] |= 1 << x
            b += 1; ok &= close(Rl, True) == Rl and several(Rl, True) == cond(Rl)
J(ok and a == 6942 and b == 154303, f"theorem on all closed systems of 5 points: {a} without a->a, {b} with a->a")

# 3: theorem, all closed systems on 6 points without a->a
ok = True; a = 0
for R, P in closed(6):
    ok &= several(R, False) == cond(R); a += 1
J(ok and a == 209527, f"theorem on all {a} closed systems of 6 points, a->a not counted")

# 4: step 1(i): in H plus everything outside the class, no sentence of H follows from the rest (any length of chain)
ok = True; a = 0
for n in (3, 4, 5):
    for R, P in closed(n):
        for C in P:
            if len(C) < 3: continue
            for order in (C, C[::-1]):
                M = [R[x] for x in range(n)]
                for x in C: M[x] &= ~sum(1 << y for y in C)
                for k, x in enumerate(order): M[x] |= 1 << order[(k + 1) % len(order)]
                for k, x in enumerate(order):
                    y = order[(k + 1) % len(order)]; a += 1
                    ok &= close(M, False) == R and not close(drop(M, (x, y)), False)[x] >> y & 1
J(ok, f"cycle sentences of step 1(i) are underivable from the other sentences, {a} cases up to 5 points")

# 5: the reason given in 1(i) is too weak in general
S = [2, 4, 8, 1 << 4, 0]; S[0] |= 1 << 3      # 0->1->2->3 and 0->3
p = (0, 3); T = drop(S, p)
one = any(T[0] >> z & 1 and T[z] >> 3 & 1 for z in range(5))
J(not one and close(T, False)[0] >> 3 & 1 == 1, "a sentence that follows from no two others can still be derivable (chain of three)")

# 6: step 1(ii) construction, every class {a,b} with a link, up to 5 points, random thinning orders
rnd = random.Random(7); ok = True; a = 0
for n in (3, 4, 5):
    for R, P in closed(n):
        for C in P:
            if len(C) != 2: continue
            out = [x for x in range(n) if x not in C]
            for rev in (False, True):
                Q = R if not rev else [sum(1 << j for j in range(n) if R[j] >> i & 1) for i in range(n)]
                om = sum(1 << x for x in out)
                if not Q[C[0]] & om: continue
                res = []
                for keep, gone in (C, C[::-1]):
                    T = list(Q); T[gone] &= ~om
                    ok &= close(T, False) == Q
                    order = pairs(T); rnd.shuffle(order)
                    for p in order:
                        if close(drop(T, p), False) == Q: T = drop(T, p)
                    ok &= bool(T[keep] & om) and not T[gone] & om
                    res.append(T)
                a += 1; ok &= res[0] != res[1]
J(ok and a > 0, f"two systems of step 1(ii) exist and differ, {a} classes, links in either direction")

# 7: part 2: M as defined equals the essential sentences and generates; the induction measure really falls
ok = True; a = f = 0
for n in (2, 3, 4, 5, 6):
    for R, P in closed(n):
        if cond(R): continue
        a += 1
        big = {x for B in P if len(B) == 2 for x in B}
        betw = lambda x, y: {z for z in range(n) if z not in (x, y) and R[x] >> z & 1 and R[z] >> y & 1}
        M = [0] * n
        for x, y in pairs(R):
            if x in big or not betw(x, y): M[x] |= 1 << y
        ok &= M == essential(R, False) and close(M, False) == R
        for x, y in pairs(R):
            if x in big: continue
            for z in betw(x, y):
                f += 1
                ok &= z not in big and betw(x, z) < betw(x, y) and betw(z, y) < betw(x, y)
J(ok, f"M generates and equals the essential sentences on {a} systems up to 6 points; measure falls in {f} induction steps")

# 8: page's sentence in both readings of n
def R_of(n, E, loops):
    S = [0] * n
    for i, j in E: S[i] |= 1 << j
    return close(S, loops)
x = [not several(R_of(2, [(0, 1), (1, 0)], l), l) for l in (True, False)]
y = [several(R_of(3, [(0, 1), (1, 0), (0, 2)], l), l) for l in (True, False)]
J(all(x) and all(y), "a<->b alone has one system; a<->b, a->c has several with no cycle of three (both conventions)")
