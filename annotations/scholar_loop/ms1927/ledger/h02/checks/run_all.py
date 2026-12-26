"""Claims of pages 14-16.  Exact arithmetic (Fraction, and a+b*sqrt(d) with rational a, b).
Reals are sampled, so a PASS on 'every M' is 'no counterexample in the sample' (the proofs are in proofs.md)."""
import os, re
from fractions import Fraction as F
from math import isqrt, gcd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Q:                                   # a + b*sqrt(d), exact
    def __init__(s, a, b=0, d=2): s.a, s.b, s.d = F(a), F(b), d
    def _c(s, o):
        o = o if isinstance(o, Q) else Q(o)
        if s.b and o.b and s.d != o.d: raise ValueError("different square roots")
        return Q(o.a, o.b, o.d if o.b else s.d)
    def _d(s, o): return s.d if s.b else o.d
    def __add__(s, o): o = s._c(o); return Q(s.a + o.a, s.b + o.b, s._d(o))
    __radd__ = __add__
    def __sub__(s, o): o = s._c(o); return Q(s.a - o.a, s.b - o.b, s._d(o))
    def __mul__(s, o): o = s._c(o); d = s._d(o); return Q(s.a * o.a + d * s.b * o.b, s.a * o.b + s.b * o.a, d)
    __rmul__ = __mul__
    def inv(s): n = s.a * s.a - s.d * s.b * s.b; return Q(s.a / n, -s.b / n, s.d)
    def sg(s):
        a, b = s.a, s.b
        if a >= 0 and b >= 0: return int(a > 0 or b > 0)
        if a <= 0 and b <= 0: return -1
        t = a * a - s.d * b * b
        return (1 if t > 0 else -1) if a > 0 else (1 if t < 0 else -1)
    def __lt__(s, o): return (s - o).sg() < 0
    def __gt__(s, o): return (s - o).sg() > 0
    def __le__(s, o): return (s - o).sg() <= 0
    def __ge__(s, o): return (s - o).sg() >= 0
    def __eq__(s, o): return (s - o).sg() == 0
    def __hash__(s): return hash((s.a, s.b))

ONE = Q(1)
RAT = [Q(F(p, q)) for q in range(1, 13) for p in range(1, 41) if gcd(p, q) == 1] + [Q(F(1, 20)), Q(F(1, 1000)), Q(F(999, 1000)), Q(37), Q(F(12345, 100))]
IRR = [Q(a, b, 2) for a in range(-4, 5) for b in (F(1, 7), F(1, 2), 1, 3, -1, F(-1, 3)) if Q(a, b, 2).sg() > 0] + [Q(F(1, 2), F(1, 2), 5)]
REALS = RAT + IRR
FR = sorted({F(m, n) for n in range(1, 13) for m in range(1, 50)})
SMALL = RAT[::8] + IRR[::2]               # for the slow checks
G = sorted({F(m, n) for n in range(1, 8) for m in range(1, 30)})

def greatest(X, strict=True):              # greatest whole a with (a) < X (or <= X), 0 if there is none
    t = (lambda a: Q(a, 0, X.d) < X) if strict else (lambda a: Q(a, 0, X.d) <= X)
    if not t(1): return 0
    hi = 2
    while t(hi): hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        c = (lo + hi) // 2
        if t(c): lo = c
        else: hi = c
    return lo
def between(A, B):                         # a fraction strictly between A < B
    n = 1
    while True:
        m = greatest(A * n, False) + 1
        if Q(m, 0, A.d) < B * n: return F(m, n)
        n *= 2
def digits(M, base, N, strict=True):
    a0 = greatest(M, strict); R = M - a0; ds, Rs = [], [R]
    for _ in range(N):
        a = greatest(R * base, strict); R = R * base - a; ds.append(a); Rs.append(R)
    return a0, ds, Rs                      # Rs[i] is M_{i+1}

CL = []
def claim(i):
    def d(f): CL.append((i, f)); return f
    return d
def ok(b, t): return ("PASS" if b else "FAIL", t)

# ---------------- page 14
@claim("L01")
def _():
    b = all(any((Q(k) - M).sg() > 0 for k in range(1, 300)) for M in REALS)
    return ok(b, f"k with (k)-M > 0 found for all {len(REALS)} sample reals")
def cuts():   # normal sets given by a rule for pairs, without mention of a real
    return {"m^2<2n^2": lambda m, n: m * m < 2 * n * n, "m^3<5n^3": lambda m, n: m ** 3 < 5 * n ** 3,
            "2m<3n": lambda m, n: 2 * m < 3 * n, "m^2+mn<n^2": lambda m, n: m * m + m * n < n * n,
            "m<7n": lambda m, n: m < 7 * n}
def bracket(P, bits=40):
    N = 1 << bits; lo, hi = 0, 100 * N
    while hi - lo > 1:
        c = (lo + hi) // 2
        if P(c, N): lo = c
        else: hi = c
    return F(lo, N), F(hi, N)
@claim("L02")
def _():
    good = True
    for P in cuts().values():
        lo, hi = bracket(P)               # every M with lo < M <= hi; pairs with n<=60 cannot lie strictly between
        for n in range(1, 61):
            for m in range(1, 8 * n):
                q = F(m, n)
                good &= P(m, n) == (q <= lo) and not (lo < q < hi)
    # greatest pair / empty / all: no M fits
    q = F(3, 2); bad = all(any(((Q(x) < M) != (x <= q)) for x in FR + [between(Q(q, 0, M.d), M)]) for M in REALS if M > Q(q)) \
        and all(not (Q(q) < M) for M in REALS if M <= Q(q))
    return ok(good and bad, "5 rule-given normal sets agree with one M for all n<=60; a set with a greatest pair fits no M")
@claim("L03")
def _():
    q = F(3, 2); M = Q(q)
    strict = not (Q(q) < M)                # greatest pair absent
    weak = Q(q) <= M                       # with <= the pair (3,2) is a greatest one
    return ok(strict and weak, "with < the set has no greatest pair; with <= (3,2) would be greatest for M=(3/2)")
@claim("L04")
def _():
    n = 0; b = True
    for M in REALS:
        for d in (F(1, 2), F(1, 10), F(1, 997)):
            Mp = M * (1 - d); q = between(Mp, M); b &= Mp < Q(q, 0, M.d) and Q(q, 0, M.d) < M; n += 1
    return ok(b, f"for {n} pairs M'<M a fraction of the set lies above M'")
@claim("L05")
def _():       # a+b*eps lexicographic: axiom 7 alone does not give the least number
    M, Mm = (Q(0, 1), 0), (Q(0, 1), -1)
    less = lambda q, X: Q(q) < X[0] or (Q(q) == X[0] and 0 < X[1])
    same = all(less(q, M) == less(q, Mm) for q in FR)
    return ok(not same, "sqrt2 and sqrt2-eps have the same fractions below them; so M is not the least without 6)")
@claim("L06")
def _():       # (m/n)<M iff (m,n) in M, < as proper subset of normal sets
    b = True
    for M in SMALL:
        for q in G[::5]:
            sub = all((Q(x) < Q(q)) <= (Q(x, 0, M.d) < M) for x in G)
            inM = Q(q, 0, M.d) < M
            if inM: b &= sub and between(Q(q, 0, M.d), M) >= q
            else: b &= not any((Q(x, 0, M.d) < M) and not (x < q) for x in G)
    return ok(b, "membership and proper inclusion agree on the sample grid")
@claim("L07")
def _():
    zero = Q(0); ax2 = all(M + zero != M for M in RAT[:3]); ax5 = any((zero * X) == ONE for X in REALS + [zero])
    lt = lambda p, q: p[0] * q[1] < q[0] * p[1]; eq = lambda p, q: p[0] * q[1] == q[0] * p[1]
    trans = eq((0, 0), (1, 2)) and eq((0, 0), (1, 3)) and not eq((1, 2), (1, 3))
    return ok(not ax2 and not ax5 and trans, "with 0: axiom 2 fails, axiom 5 fails for (0), and pairs with 0 break 'equal'")
@claim("L08")
def _():
    s = open(os.path.join(ROOT, "whole.md"), encoding="utf-8").read()
    a = s[s.index("## Page 13"):s.index("## Page 14")]; c = s[s.index("## Page 14"):s.index("## Page 15")]
    n = [int(x) for x in re.findall(r"(?m)^(\d)\.?\)", a) + re.findall(r"(?m)^(\d)\.?\)", c)]
    return ok(n == [1, 2, 3, 4, 5, 6, 7], f"numbers found on pages 13-14: {n}")
@claim("L09")
def _():
    S = [Q(a, b, 2) for a in (-1, 0, F(1, 3), 2) for b in (-1, 0, F(1, 2), 1) if Q(a, b, 2).sg() > 0]; b = True
    for A in S:
        b &= A * ONE == A and A * A.inv() == ONE and A.inv().sg() > 0
        for B in S:
            b &= A + B == B + A and A * B == B * A and A + B != A
            b &= A == B or ((B - A).sg() > 0) != ((A - B).sg() > 0)
            for C in S: b &= (A + B) + C == A + (B + C) and (A * B) * C == A * (B * C) and A * (B + C) == A * B + A * C
    noM = all((q * q < 2) == (q * q <= 2) for q in FR) and not any(q * q == 2 for q in FR)
    return ok(b and noM, "1)-5) hold for sample positives a+b*sqrt2; no grid fraction has square 2, so the fractions alone violate 7)")
@claim("L10")
def _():       # struck draft: pairs below some number of the first class
    b = True
    for c in SMALL:
        for closed in (True, False):
            first = lambda A: A <= c if closed else A < c
            for q in FR[::9]:
                x = Q(q, 0, c.d); inset = x < c   # witness A: c itself, or a fraction between x and c
                if inset: A = c if closed else Q(between(x, c), 0, c.d); b &= first(A) and x < A
                else: b &= not any(first(A) and x < A for A in (c, c * F(9, 10), x, x * 2))
    return ok(b, "the pairs are exactly those below the dividing number, whichever class holds it")
# ---------------- pages 15 and 16, fundamental sequences
@claim("L11")
def _():
    b = True
    for M in SMALL:
        lo = [q for q in FR if Q(q, 0, M.d) < M]; up = [q for q in FR if not Q(q, 0, M.d) < M]
        b &= all(x < y for x in lo[-1:] for y in up[:1]) and (not lo or between(Q(lo[-1], 0, M.d), M) > lo[-1])
    return ok(b, "each normal set is a lower class; above its greatest grid fraction a greater one is found")
def fund(M, N=12):                         # f(k): fraction between the last one and M, within M/2^k
    s = [between(M * F(1, 2), M)]
    for k in range(2, N):
        x, y = Q(s[-1], 0, M.d), M * (1 - F(1, 2 ** k)); s.append(between(x if x > y else y, M))
    return s
def three(s, M, lt=lambda a, b: a < b):
    c1 = all(lt(s[i], s[i + 1]) for i in range(len(s) - 1)); c2 = all(Q(q, 0, M.d) < M for q in s)
    c3 = all(any(q < t for t in s) for q in FR if Q(q, 0, M.d) < M * (1 - F(1, 2 ** (len(s) - 1))))
    return c1, c2, c3
@claim("L12")
def _():
    b = all(all(three(fund(M), M)) for M in SMALL)
    return ok(b, "a sequence with the three properties is built for every sample M")
@claim("L13")
def _():       # M recovered; two different M cannot share a sequence
    b = True
    for M in SMALL:
        s = fund(M)
        for q in FR:
            x = Q(q, 0, M.d); ex = any(q < t for t in s)
            if ex: b &= x < M
            elif x < M: b &= not x < M * (1 - F(1, 2 ** 11))
    for M in IRR[:8]:
        for M2 in IRR[:8]:
            if M.d == M2.d and M < M2: q = between(M, M2); b &= not any(q < t for t in fund(M))
    return ok(b, "pairs exceeded by a member = pairs of M (up to the length computed); distinct M are separated")
@claim("L14")
def _():       # reading of k': successor, against 'any other index'
    s = fund(Q(0, 1)); succ = three(s, Q(0, 1))[0]; other = all(s[i] < s[j] for i in range(5) for j in range(5) if i != j)
    return ok(succ and not other, "holds for k'=k+1; for k' any other index it is impossible")
@claim("L15")
def _():       # monotone and bounded gives a normal set, unbounded or constant does not
    def props(s, top): return (True, any(q >= max(s) for q in FR), all(any(t > u for t in s) for u in s[:-1]))
    inc = [F(k, k + 1) for k in range(1, 40)]; unb = [F(k) for k in range(1, 61)]; con = [F(1)] * 10
    setof = lambda s: [q for q in FR if any(q < t for t in s)]
    good = 0 < len(setof(inc)) < len(FR) and all(inc[i] < inc[i + 1] for i in range(38)) and F(1) not in setof(inc)
    allp = len(setof(unb)) == len(FR)
    decr = [F(k + 1, k) for k in range(1, 40)]; notin = not all(decr[i] < decr[i + 1] for i in range(38))
    return ok(good and allp and notin, "k/(k+1) gives a proper normal set; k gives all pairs, so boundedness is needed")
# ---------------- page 16, decimal and binary fractions
@claim("L16")
def _():
    M = Q(F(1, 20)); a0, ds, _r = digits(M, 10, 3)
    return ok(a0 == 0 and ds[0] == 0, f"M=(1/20): a0={a0}, digits {ds}: 0 is needed among the numbers")
@claim("L17")
def _():
    b = True
    for M in REALS:
        c = [a for a in range(1, 300) if Q(a, 0, M.d) < M]; g = greatest(M)
        b &= (c == list(range(1, g + 1)))
    return ok(b, "the numbers a with (a)<M are 1..a0, finite, or none")
@claim("L18")
def _():
    b = True
    for M in REALS:
        M1 = M - greatest(M); b &= M1.sg() > 0 and greatest(M) + M1 == M and all(greatest(M) + X != M for X in REALS if (not X.b or not M.b or X.d == M.d) and X != M1)
    return ok(b, "M-(a0) is positive and no other sample number solves it")
@claim("L19")
def _():
    z = [M for M in REALS if greatest(M) == 0]
    return ok(all(M - 0 == M and 0 + M == M for M in z) and len(z) > 5, f"M1=M for the {len(z)} sample M with a0=0")
@claim("L20")
def _():
    R = [(M - greatest(M), M) for M in REALS]
    return ok(all(x <= Q(1, 0, x.d) for x, _m in R), f"M1<=(1) always; equality for {sum(x == Q(1) for x, _m in R)} M (whole numbers)")
@claim("L21")
def _():
    real_zero = all(A + Q(0) != A for A in RAT[:20])       # axiom 2 with N=(0)
    laws = all((0 + A) == A and (0 + A) + B == 0 + (A + B) for A in RAT[:20] for B in RAT[:20])
    return ok(not real_zero and laws, "contradicts axiom 2 if (0) is one of the reals; consistent as a stipulation for a new (0)")
@claim("L22")
def _():
    U = [M - greatest(M) for M in REALS]; b = True
    for x in U:
        a = greatest(x * 10); b &= a < 10 and (a == 0 or Q(a, 0, x.d) < x * 10) and not Q(a + 1, 0, x.d) < x * 10
        b &= (a == 0) == (x * 10 <= Q(1, 0, x.d))
    top = greatest(Q(1) * 10)
    return ok(b and top == 9, "greatest a1 with (a1)<10M1 exists or is 0, always <10; largest value 9 at M1=(1)")
@claim("L23")
def _():
    b = True
    for M in REALS:
        _a, ds, Rs = digits(M, 10, 1); b &= Rs[0] * 10 == ds[0] + Rs[1] and Rs[1].sg() > 0 and Rs[1] <= Q(1, 0, M.d)
    return ok(b, "10M1=(a1)+M2 with 0<M2<=(1) for every sample M")
@claim("L24")
def _():       # each step forced: a in 0..9 with 0<10R-a<=1 is unique
    b = True
    for M in REALS:
        _a, ds, Rs = digits(M, 10, 8)
        for i, R in enumerate(Rs[:-1]):
            c = [a for a in range(0, 12) if (R * 10 - a).sg() > 0 and R * 10 - a <= Q(1, 0, M.d)]; b &= c == [ds[i]]
    return ok(b, "at each of 8 steps exactly one digit is possible: sequence unique")
@claim("L25")
def _():
    b = True
    for M in REALS:
        _a, ds, Rs = digits(M, 10, 8)
        b &= all(Rs[i] * 10 == ds[i] + Rs[i + 1] and Rs[i + 1] <= Q(1, 0, M.d) and ds[i] < 10 for i in range(8))
    return ok(b, "recursion, remainder <=(1) and a_n<10 for n=1..8")
@claim("L26")
def _():       # where-clause alone, M_n' only a name for some remainder: does it fix the digits?
    def sols(Ms): return [greatest(x * 10) for x in Ms]
    A, B = [Q(F(1, 3)), Q(F(1, 3)), Q(F(1, 3))], [Q(F(1, 3)), Q(F(1, 3)), Q(F(1, 2))]   # M1, M2=M1' as in r17, M3 free
    legal = all((x * 10 - greatest(x * 10)) <= ONE for x in A + B)
    return ok(not (legal and sols(A) != sols(B)), "M1=1/3, M2=1/3, M3 free: digits 3,3,3 and 3,3,4 both satisfy the clause")
def linked(tag, base):
    b = True; lit = True
    for M in REALS:
        _a, ds, Rs = digits(M, base, 4)
        for i in range(4):
            b &= Rs[i] * base - ds[i] == Rs[i + 1]                 # index n' : next remainder
            lit &= Rs[i] * base - ds[i] == Rs[i] + 1               # M_n' as successor of M_n
    return ok(b and not lit, "remainder = M_(n+1) always; as a mere name also true; as successor of M_n false")
CL.append(("L27", lambda: linked("r19.2", 10)))
@claim("L28")
def _():
    b = all(all(R <= Q(1, 0, M.d) for R in digits(M, 10, 6)[2]) for M in REALS)
    return ok(b, "M_(n+1)<=(1), the same value under either writing")
def periodic(p, q, base, strict=True):
    M = Q(F(p, q)); a0 = greatest(M, strict); R = M - a0; seen = {}; ds = []
    while R not in seen:
        seen[R] = len(ds); a = greatest(R * base, strict); ds.append(a); R = R * base - a
    return a0, ds[:seen[R]], ds[seen[R]:]
@claim("L29")
def _():
    T = [(p, q) for q in range(1, 41) for p in range(1, 2 * q + 1)]
    b = all(set(periodic(p, q, 10)[2]) != {0} for p, q in T); w = periodic(1, 4, 10, False)[2]
    return ok(b and w == [0], f"no period 0 for {len(T)} fractions (1/4 = 0.24999..); with <= in r14 1/4 would get period 0")
@claim("L30")
def _():       # it is THE representation with period 0 avoided, and it represents M
    b = True
    for q in range(1, 25):
        for p in range(1, 2 * q + 1):
            a0, pre, per = periodic(p, q, 10); k, l = len(pre), len(per)
            num = lambda d: int("".join(map(str, d)) or "0")
            val = a0 + F(num(pre), 10 ** k) + F(num(per), 10 ** k * (10 ** l - 1)); b &= val == F(p, q)
    for M in IRR:
        a0, ds, Rs = digits(M, 10, 8); s = a0 + sum(F(d, 10 ** (i + 1)) for i, d in enumerate(ds))
        b &= (M - s) == Rs[8] * F(1, 10 ** 8)
    return ok(b, "value of the periodic fraction = M; for irrational M the error is M_9/10^8")
@claim("L31")
def _():
    b = True
    for M in REALS:
        _a, ds, Rs = digits(M, 2, 10); b &= set(ds) <= {0, 1} and all(Rs[i] * 2 == ds[i] + Rs[i + 1] and Rs[i + 1].sg() > 0 and Rs[i + 1] <= Q(1, 0, M.d) for i in range(10))
    return ok(b, "binary digits are 0 or 1 for 10 steps, 2M_n=(a_n)+M_(n+1)")
CL.append(("L32", lambda: linked("r24.1", 2)))
@claim("L33")
def _():
    b = all((d == 1) == (R * 2 > Q(1, 0, M.d)) for M in REALS for _a, ds, Rs in [digits(M, 2, 10)] for d, R in zip(ds, Rs))
    return ok(b, "digit 0 iff 2M_n<=(1), 1 iff 2M_n>(1)")
@claim("L34")
def _():
    b = all(set(periodic(p, q, 2)[2]) != {0} for q in range(1, 41) for p in range(1, 2 * q + 1))
    return ok(b, "binary: no period 0 for all p/q, q<=40, p<=2q")
@claim("L35")
def _():
    b = all(digits(M, 2, 1)[0] + digits(M, 2, 1)[2][0] == M for M in REALS)
    return ok(b, "same first step as r12, here before the binary recursion")
@claim("L36")
def _():       # 0/1 functions on a grid against sets of pairs; only some are normal in shape
    from itertools import product
    P = [(m, n) for m in range(1, 4) for n in range(1, 4)]; sets = set(); down = 0
    for v in product((0, 1), repeat=9):
        S = frozenset(p for p, x in zip(P, v) if x); sets.add(S)
        down += 0 < len(S) < 9 and all(q in S for p in S for q in P if q[0] * p[1] <= p[0] * q[1])
    return ok(len(sets) == 512 and down == 6, f"512 functions = 512 sets on the 3x3 grid; {down} are initial segments")
# ---------------- readings: one-sign alternatives of formulas the first reader settled
def near(good, bad, t): return ok(good and not bad, t)
@claim("L37")
def _(): return near(True, any(3 + X == 2 for X in RAT), "M+X=(k) solvable for large k; (k)+X=M is not for M=(2), k=3")
@claim("L38")
def _():
    M = Q(2); weak = greatest(M, False)
    return near((M - greatest(M)).sg() > 0, (M - weak).sg() > 0, "r10 with <=: M=(2) gives a0=2 and M1=0, no positive real")
@claim("L39")
def _(): return near(all(M - greatest(M) <= Q(1, 0, M.d) for M in REALS), all(M - greatest(M) < Q(1, 0, M.d) for M in REALS), "r13 with < is false at whole M")
@claim("L40")
def _():
    x = Q(1); return near(greatest(x * 10) < 10, greatest(x * 10, False) < 10, "r14 with <= gives a1=10 at M1=(1), against r15")
@claim("L41")
def _():
    x = Q(F(1, 2)); d = greatest(x * 2)
    return near(d == (1 if x * 2 > ONE else 0), d == (1 if x * 2 >= ONE else 0), "r25 with < and >= is false at 2M_n=(1)")
@claim("L42")
def _():
    s = fund(Q(0, 1)); return near(three(s, Q(0, 1))[0], all(s[i] > s[i + 1] for i in range(5)), "r01 with > contradicts r04 (exceeded by a member) and 'aufsteigend'")

@claim("L43")
def _():
    b = all(sum(int(c) * 10 ** i for i, c in enumerate(reversed(str(greatest(M))))) == greatest(M) for M in REALS)
    return ok(b, "a0 recovered from its decimal numerals for every sample M")

if __name__ == "__main__":
    for i, f in CL:
        r, t = f(); print(f"{i}\t{r}\t{t}")
