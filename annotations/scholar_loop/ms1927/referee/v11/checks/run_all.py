"""Referee's own checks; run: /project/rocm-venv/bin/python -I -B checks/run_all.py"""
import itertools, sys
from fractions import Fraction as Q
from math import isqrt
N = BAD = 0
def out(ok, msg):
    global N, BAD
    N += 1; BAD += not ok; print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {msg}")

# exact numbers a+b*sqrt(D): floor by integer square roots
def flo(x, D):                      # floor(a+b sqrt D), exact
    a, b = Q(x[0]), Q(x[1]); d = a.denominator * b.denominator
    A = int(a * d); B = int(b * d); s = B * B * D; r = isqrt(s)
    t = r if B >= 0 else (-r if r * r == s else -r - 1)      # floor(B sqrt D)
    return (A + t) // d
def sgn(x, D):
    if x == (0, 0): return 0
    return 1 if flo(x, D) >= 0 else -1
def sub(x, y): return (x[0] - y[0], x[1] - y[1])
def mul(k, x): return (k * x[0], k * x[1])
def quo(x, y, D):
    n = y[0] * y[0] - D * y[1] * y[1]
    return ((x[0] * y[0] - D * x[1] * y[1]) / n, (x[1] * y[0] - x[0] * y[1]) / n)

# chains 0<1<..<n-1, K a subset, a cut at position c: I={x<c}
def chains(top):
    for n in range(2, top + 1):
        for km in range(1 << n):
            yield n, [x for x in range(n) if km >> x & 1]
cnt = 0; ok = True; bites = 0
for n, K in chains(8):
    for c in range(1, n):
        A = [x for x in K if x < c]; B = [x for x in K if x >= c]
        for b in range(n):
            g = (b in A and b == max(A)) or (b in B and b == min(B)) or \
                (all(x < b for x in A) and all(b < x for x in B))
            if not g: continue
            cnt += 1
            if b == c - 1 or b == c: continue               # b generates the whole cut
            bites += 1
            ok &= any(not any(min(b, h) < k < max(b, h) for k in K) for h in range(n) if h != b and (h < c) == (b < c)
                      and (h > b if b < c else h < b))
out(ok and bites > 1000, f"B.3: in all chains up to 8, a b generating the cut of K but not the whole cut leaves a pair with no K between ({cnt} cases, {bites} such)")

ok = True; cnt = least = betw = 0
for n, K in chains(8):
    for i in range(1, len(K)):
        A, B = K[:i], K[i:]; c = max(A) + 1                 # I = all x <= some a in A
        ok &= [x for x in K if x < c] == A
        cnt += 1; ok &= (c - 1) == max(A)
        b = c; least += b in B; betw += b not in B
        ok &= (b == min(B)) if b in B else (max(A) < b < min(B))
out(ok and least and betw, f"D, 6**): the extended cut restricts to (A,B); greatest gives greatest, least gives least ({least}) or between ({betw}); chains up to 8")

for D in (3, 7):
    V = [(Q(a, d), Q(b, d)) for a in range(-4, 5) for b in range(-3, 4) for d in (1, 5) if sgn((a, b), D) > 0]
    V = list(dict.fromkeys(V)); units = [(Q(1), Q(0)), (Q(-1), Q(1)), (Q(2, 7), Q(1, 3))]; cnt = 0; ok = True
    for al in units:
        W = [quo(v, al, D) for v in V]
        for x in W:
            for y in W:
                if sgn(sub(y, x), D) <= 0: continue
                d = quo((Q(1), Q(0)), sub(y, x), D); m = flo(d, D) + 1; p = flo(mul(m, x), D) + 1
                cnt += 1; ok &= p >= 1 and sgn(sub((Q(p, m), 0), x), D) > 0 and sgn(sub(y, (Q(p, m), 0)), D) > 0
    out(ok, f"A: p,m found by exact floors, not by search, in Q(sqrt{D}): {cnt} pairs, 3 units")

# the statement: Q(sqrt2) has 1)-5), 6a), 6*); its cut at sqrt3 is ungenerated, so 6**) must fail there too
V = [(Q(a, d), Q(b, d)) for a in range(-9, 10) for b in range(-9, 10) for d in (1, 2, 3, 7) if sgn((a, b), 2) > 0]
V = list(dict.fromkeys(V)); ok = True
def below3(x): s = (x[0] ** 2 + 2 * x[1] ** 2 - 3, 2 * x[0] * x[1]); return sgn(s, 2) < 0
for x in V:
    lo = below3(x); m = 1
    while True:                                             # rational c strictly between x and sqrt3
        if lo: p = flo(mul(m, x), 2) + 1; hit = p * p < 3 * m * m
        else:
            p = isqrt(3 * m * m) + 1; hit = sgn(sub(x, (Q(p, m), 0)), 2) > 0
        if hit: break
        m += 1
        if m > 10 ** 5: ok = False; break
out(ok, f"the item, contraposed: cut at sqrt3 in Q(sqrt2): none of {len(V)} magnitudes generates it on the rationals")

# 6a) dropped
L = [(Q(a, 2), Q(b, 3)) for a in range(0, 5) for b in range(-6, 7) if (a, b) > (0, 0)]
ok = all(((x[0], x[1] + 1) > x and (x[0], x[1] + 1)[0] == 0) if x[0] == 0 else (0, 0) < (x[0] / 2, x[1]) < x for x in L)
Ks = [(Q(p, m), Q(0)) for p in range(1, 40) for m in range(1, 40)]
ok &= not any((1, 0) < k < (1, 1) for k in Ks) and not any((0, 1) > k for k in Ks)
out(ok, "without 6a): lexicographic pairs: neither class of the cut 0/positive has an extreme element; lemma A fails, no K of unit (1,0) in ((1,0),(1,1))")
# 6*) dropped
P = [(a, b) for a in range(-15, 16) for b in range(-15, 16) if sgn((Q(a), Q(b)), 2) > 0]
def parts(x): return [(x[0] // m, x[1] // m) for m in range(1, 32) if x[0] % m == 0 and x[1] % m == 0]
ok = True
for x in P:
    ps = parts(x); w = min(ps, key=lambda v: abs(v[0]) + abs(v[1]))
    ok &= all(any(mul(k, w) == v for k in range(1, 32)) for v in ps)
    e = (Q(-1), Q(1))
    while sgn(sub(x, e), 2) <= 0: e = (-e[0] + 2 * e[1], e[0] - e[1])      # times sqrt2-1
    ok &= sgn(e, 2) > 0 and all(Q(t).denominator == 1 for t in e)          # 5): x = e + (x-e)
out(ok, f"without 6*): in Z+Z*sqrt2 5) holds and all parts of x are multiples of one ({len(P)} magnitudes)")
ok = True
for x in P:
    gap = sub(x, (Q(1, 2), Q(0))); s = sgn(gap, 2); e = (Q(-1), Q(1)); gap = mul(s, gap)
    while sgn(sub(gap, e), 2) <= 0: e = (-e[0] + 2 * e[1], e[0] - e[1])
    y = sub(x, mul(s, e)); ok &= sgn(sub(y, (Q(1, 2), 0)), 2) == s and sgn(sub(x, y), 2) == s
out(ok, "without 6*): every magnitude on either side of 1/2 has a better one on the same side, so 6) fails")

# D, 6*): strict or not
ok = True; eq = 0
for m in range(1, 12):
    for a in range(1, 20):
        for b in range(1, 20):
            al, be = Q(a, 5), Q(b, 7); de = m * be - al
            if de > 0:
                e = de / m; eq += m * (be - e) == al         # with m*e = de the smaller one is still in I
                h = de
                while m * h >= de: h /= 2
                ok &= 0 < h < be and m * (be - h) > al
out(ok and eq, "D, 6*): with m*e=d the smaller magnitude is not yet in II, with m*e<d (one more halving) it is")

# E, measure
ok = True; cnt = 0; o = (Q(1), Q(0))
W = [(Q(a, 3), Q(b, 3)) for a in range(-4, 6) for b in range(-3, 4) if sgn((Q(a), Q(b)), 2) > 0]
for x in W:
    for y in W:
        for n in (1, 7, 50):
            p, q = flo(mul(n, x), 2), flo(mul(n, y), 2); z = (x[0] + y[0], x[1] + y[1]); s = flo(mul(n, z), 2); cnt += 1
            ok &= p >= 0 and q >= 0 and p + q <= s < p + q + 2
out(ok, f"E: p+q <= the greatest multiple for the sum < p+q+2, exact in Q(sqrt2), {cnt} cases")
ok = all(sgn(sub(x, mul(Q(1, 2), x)), 2) > 0 for x in V)
out(ok, "empty first class: no magnitude is the least (its half is smaller), so 'non-empty' has to be read into 6)")
print(f"{N-BAD} of {N} pass"); sys.exit(BAD > 0)
